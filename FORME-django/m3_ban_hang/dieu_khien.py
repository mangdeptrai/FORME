"""UC04–UC06, Bảng 2.9–2.11: phối hợp thực thể, kiểm BR và transaction."""
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import quote

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction, IntegrityError
from django.db.models import Q
from django.templatetags.static import static
from django.utils import timezone

from apigateway.quyen import vai_tro_cua
from m1_tai_khoan.models import KhachHang
from m2_san_pham_gia_si.models import SanPham, BienThe, DanhMuc
from m4_kho_giao_hang.models import TonKho
from .models import GioHang, DongGioHang, DonHang
from .du_lieu import DuLieuTimSanPham


class LoiBanHang(Exception):
    def __init__(self, loi=None, dong=None):
        super().__init__('Dữ liệu giỏ hàng chưa hợp lệ.')
        self.loi = loi or {}
        self.dong = dong or {}


class SanPhamKhongConBan(Exception):
    pass


class BanHangCtrl:
    def __init__(self, nguoi_dung):
        self.nguoi_dung = nguoi_dung

    def _khach(self):
        if vai_tro_cua(self.nguoi_dung) != 'KHACH_HANG':
            raise PermissionDenied
        return KhachHang.objects.select_related('hang_khach_hang').get(pk=self.nguoi_dung.pk)

    def layBoLoc(self):
        self._khach()
        variants = BienThe.objects.filter(trang_thai='DANG_BAN', san_pham__trang_thai='DANG_BAN')
        return {'danh_muc': [(str(pk),name) for pk,name in DanhMuc.objects.order_by('pk').values_list('pk','ten_danh_muc')],
            'mau': list(variants.order_by('mau_sac').values_list('mau_sac',flat=True).distinct()),
            'kich_thuoc': list(variants.order_by('kich_thuoc').values_list('kich_thuoc',flat=True).distinct())}

    @staticmethod
    def _anh(sp):
        root = Path(settings.MEDIA_ROOT).resolve()
        folder = (root / (sp.duong_dan_anh or '')).resolve()
        if sp.duong_dan_anh and folder.is_relative_to(root) and folder.is_dir():
            photos = [
                settings.MEDIA_URL.rstrip('/') + '/' + quote(p.relative_to(root).as_posix())
                for p in sorted(folder.iterdir())
                if p.is_file() and p.resolve().is_relative_to(root)
                and p.suffix.lower() in {'.jpg', '.jpeg', '.png', '.webp'}
            ]
            if photos:
                return photos

        anh_mau = {
            'AO-A': 'img/san-pham/ao-thun-a.webp',
            'QUAN-K': 'img/san-pham/quan-kaki-k.webp',
            # Ảnh minh họa cho sản phẩm của lệnh nap_san_pham_mau; QTV tải ảnh thật lên (UC25) sẽ thay thế.
            'AO-POLO': 'img/san-pham/ao-polo.webp',
            'AO-SOMI-OXF': 'img/san-pham/ao-so-mi-oxford.webp',
            'AO-THUN-TIM': 'img/san-pham/ao-thun-co-tim.webp',
            'QUAN-JEAN': 'img/san-pham/quan-jean-ong-suong.webp',
            'QUAN-SHORT': 'img/san-pham/quan-short-kaki.webp',
            'QUAN-JOGGER': 'img/san-pham/quan-jogger-ni.webp',
            'AO-HOODIE': 'img/san-pham/ao-hoodie-ni.webp',
            'KHOAC-GIO': 'img/san-pham/ao-khoac-gio.webp',
            'KHOAC-JEAN': 'img/san-pham/ao-khoac-jean.webp',
            'VAY-HOA': 'img/san-pham/dam-hoa-nhi.webp',
            'VAY-CHU-A': 'img/san-pham/chan-vay-chu-a.webp',
            'VAY-SOMI': 'img/san-pham/dam-so-mi.webp',
            'AO-THUN-BASIC': 'img/san-pham/ao-thun-basic.webp',
            'AO-CROPTOP': 'img/san-pham/ao-croptop.webp',
            'AO-SOMI-SOC': 'img/san-pham/ao-so-mi-ke-soc.webp',
            'AO-LEN': 'img/san-pham/ao-len-mong.webp',
            'AO-TANKTOP': 'img/san-pham/ao-tank-top.webp',
            'AO-BABYTEE': 'img/san-pham/ao-baby-tee.webp',
            'QUAN-TAY': 'img/san-pham/quan-tay-au.webp',
            'QUAN-CULOTTES': 'img/san-pham/quan-culottes.webp',
            'QUAN-SKINNY': 'img/san-pham/quan-jean-skinny.webp',
            'QUAN-ONG-RONG': 'img/san-pham/quan-ong-rong.webp',
            'QUAN-DUI-TT': 'img/san-pham/quan-dui-the-thao.webp',
            'KHOAC-BLAZER': 'img/san-pham/ao-blazer.webp',
            'KHOAC-CARDIGAN': 'img/san-pham/ao-cardigan.webp',
            'KHOAC-BOMBER': 'img/san-pham/ao-khoac-bomber.webp',
            'KHOAC-PHAO': 'img/san-pham/ao-phao-nhe.webp',
            'KHOAC-KAKI': 'img/san-pham/ao-khoac-kaki.webp',
            'VAY-CONG-SO': 'img/san-pham/dam-cong-so.webp',
            'VAY-MIDI-XL': 'img/san-pham/vay-midi-xep-ly.webp',
            'VAY-MAXI': 'img/san-pham/dam-maxi.webp',
            'VAY-JEAN': 'img/san-pham/chan-vay-jean.webp',
        }.get(sp.ma_san_pham)
        return [static(anh_mau)] if anh_mau else []

    @staticmethod
    def _nhanTon(kha_dung, moq):
        # UC05 b3, BR07, Q7: không trả con số tồn ra lớp biên.
        threshold = settings.BANSI['NGUONG_SAP_HET']
        threshold = moq if threshold is None else threshold
        if kha_dung <= 0:
            return {'nhan': 'Hết hàng', 'mau': 'bad'}
        if kha_dung < threshold:
            return {'nhan': 'Sắp hết', 'mau': 'warn'}
        return {'nhan': 'Còn hàng', 'mau': 'ok'}

    def timSanPham(self, du_lieu):
        # UC04 b1–4/A1; BR01/BR02: một biến thể phải khớp cả màu và kích thước.
        self._khach()
        form = DuLieuTimSanPham(du_lieu, bo_loc=self.layBoLoc())
        if not form.is_valid():
            raise LoiBanHang(dict(form.errors))
        values = form.cleaned_data
        variants = BienThe.objects.filter(trang_thai='DANG_BAN')
        if values['mau']:
            variants = variants.filter(mau_sac=values['mau'])
        if values['kich_thuoc']:
            variants = variants.filter(kich_thuoc=values['kich_thuoc'])
        products = SanPham.objects.filter(trang_thai='DANG_BAN', pk__in=variants.values('san_pham_id'))
        if values['tu_khoa']:
            products = products.filter(Q(ten_san_pham__icontains=values['tu_khoa'])|Q(ma_san_pham__icontains=values['tu_khoa']))
        if values['danh_muc']:
            products = products.filter(danh_muc_id=values['danh_muc'])
        cards = []
        for sp in products.order_by('-pk'):
            bands = sp.layBacGiaHieuLuc()
            if not bands:
                continue
            price, moq = min(b.don_gia for b in bands), bands[0].so_luong_tu
            if values['gia_tu'] is not None and price < values['gia_tu']:
                continue
            if values['gia_den'] is not None and price > values['gia_den']:
                continue
            available = list(BienThe.objects.filter(san_pham=sp,trang_thai='DANG_BAN').values_list('pk',flat=True))
            stocks = list(TonKho.objects.filter(bien_the_id__in=available))
            # Tình trạng thẻ tóm tắt từ các biến thể, không lộ số tồn.
            levels = [self._nhanTon(t.ton_thuc_te-t.ton_da_giu,moq) for t in stocks]
            label = next((v for v in levels if v['mau']=='ok'), next((v for v in levels if v['mau']=='warn'),self._nhanTon(0,moq)))
            photos = self._anh(sp)
            cards.append({'id':sp.pk,'ten':sp.ten_san_pham,'moq':moq,'gia':price,
                'anh':photos[0] if photos else None, **label})
        # Hình 6.2: chỉ Mới nhất; id là thứ tự tạo của bảng không có created_at.
        page = Paginator(cards,8).get_page(values['trang'] or 1)
        return {'trang':page}

    def xemChiTiet(self, san_pham_id):
        # UC05 b1–3/A1, BR02/BR03/BR07; toàn bộ context là dữ liệu hiển thị, không số tồn.
        khach = self._khach()
        sp = SanPham.objects.select_related('danh_muc').get(pk=san_pham_id)
        bands = sp.layBacGiaHieuLuc()
        if sp.trang_thai != 'DANG_BAN' or not bands:
            raise SanPhamKhongConBan
        policy = khach.hang_khach_hang.chinhSachHieuLuc(timezone.localdate())
        if policy is None:
            raise LoiBanHang({'__all__':['Hạng khách hàng chưa có chính sách hiệu lực.']})
        discount = policy.ty_le_chiet_khau
        prices = [{'tu':b.so_luong_tu,'den':b.so_luong_den,'gia':b.don_gia,
            'sau_ck':b.don_gia-(b.don_gia*discount/Decimal('100')).quantize(Decimal('1'),rounding=ROUND_HALF_UP)} for b in bands]
        variants = list(BienThe.objects.filter(san_pham=sp).order_by('pk'))
        stocks = {t.bien_the_id:t for t in TonKho.objects.filter(bien_the__san_pham=sp)}
        moq = bands[0].so_luong_tu
        cells = []
        for bt in variants:
            t = stocks.get(bt.pk)
            label = self._nhanTon(t.ton_thuc_te-t.ton_da_giu if t else 0,moq)
            cells.append({'id':bt.pk,'sku':bt.sku,'mau_sac':bt.mau_sac,'kich_thuoc':bt.kich_thuoc,
                'chon_duoc':bt.trang_thai=='DANG_BAN', **label})
        colors = list(dict.fromkeys(c['mau_sac'] for c in cells))
        sizes = list(dict.fromkeys(c['kich_thuoc'] for c in cells))
        grid = [{'mau_sac':color,'cac_o':[next((c for c in cells if c['mau_sac']==color and c['kich_thuoc']==size),None) for size in sizes]} for color in colors]
        return {'san_pham':{'id':sp.pk,'ma':sp.ma_san_pham,'ten':sp.ten_san_pham,'mo_ta':sp.mo_ta,
                    'danh_muc':sp.danh_muc.ten_danh_muc}, 'moq':moq,'cac_anh':self._anh(sp),
                'cac_bac':prices,'chiet_khau':discount,'ten_hang_ap_dung':khach.hang_khach_hang.ten_hang,
                'cac_o':cells,'kich_thuoc':sizes,'luoi':grid}

    def layGioHang(self):
        # UC06 b3/A2/A3, BR02: tổng riêng mỗi sản phẩm; GET không tạo giỏ.
        khach = self._khach()
        cart = GioHang.objects.filter(khach_hang=khach).first()
        groups = {}
        if cart:
            for row in cart.layDong():
                bt, sp = row.bien_the, row.bien_the.san_pham
                group = groups.setdefault(sp.pk,{'id':sp.pk,'ten':sp.ten_san_pham,'cac_dong':[], 'tong_so_luong':0,'ngung_ban':False})
                stopped = sp.trang_thai!='DANG_BAN' or bt.trang_thai!='DANG_BAN'
                group['ngung_ban'] |= stopped
                group['cac_dong'].append({'id':row.pk,'mau_sac':bt.mau_sac,'kich_thuoc':bt.kich_thuoc,'so_luong':row.so_luong,'ngung_ban':stopped})
                group['tong_so_luong'] += row.so_luong
        total, incomplete = Decimal(0), False
        for group in groups.values():
            sp = SanPham.objects.get(pk=group['id'])
            bands = sp.layBacGiaHieuLuc()
            moq = bands[0].so_luong_tu if bands else None
            group.update(moq=moq, thieu=max(0,moq-group['tong_so_luong']) if moq else None, don_gia=None, thanh_tien=None)
            if moq and group['thieu']==0 and not group['ngung_ban']:
                band = next((b for b in bands if b.so_luong_tu<=group['tong_so_luong'] and (b.so_luong_den is None or group['tong_so_luong']<=b.so_luong_den)),None)
                if band:
                    group['don_gia'] = band.don_gia
                    group['thanh_tien'] = band.don_gia*group['tong_so_luong']
                    total += group['thanh_tien']
            incomplete |= group['thanh_tien'] is None
        return {'cac_nhom':list(groups.values()),'tam_tinh':total,'chua_tinh_du':incomplete}

    @staticmethod
    def _soLuong(value):
        if isinstance(value,bool) or not re.fullmatch(r'[0-9]+',str(value)) or not 1<=int(value)<=2147483647:
            raise ValueError('Số lượng phải là số nguyên dương.')
        return int(value)

    def themGioHang(self, san_pham_id, cac_dong):
        # UC06 b1–2/A1, BR07: chỉ sửa giỏ; không khóa/ghi TonKho hay GiuHang.
        khach = self._khach()
        errors, prepared = {}, []
        for bt_id, qty in cac_dong.items():
            try:
                prepared.append((int(bt_id),self._soLuong(qty)))
            except (ValueError,TypeError):
                errors[f'sl_{bt_id}'] = ['Số lượng phải là số nguyên dương.']
        if errors:
            raise LoiBanHang(errors)
        if not prepared:
            raise LoiBanHang({'__all__':['Chọn ít nhất một biến thể với số lượng nguyên dương.']})
        try:
            with transaction.atomic():
                KhachHang.objects.select_for_update().get(pk=khach.pk)
                sp = SanPham.objects.select_for_update().get(pk=san_pham_id)
                if sp.trang_thai!='DANG_BAN' or not sp.layBacGiaHieuLuc():
                    raise SanPhamKhongConBan
                variants = {bt.pk:bt for bt in BienThe.objects.select_for_update().filter(san_pham=sp,pk__in=[i for i,_ in prepared]).order_by('pk')}
                for bt_id,_ in prepared:
                    if bt_id not in variants or variants[bt_id].trang_thai!='DANG_BAN':
                        raise LoiBanHang({f'sl_{bt_id}':['Biến thể không còn bán, vui lòng bỏ lựa chọn này.']})
                cart, _ = GioHang.objects.get_or_create(khach_hang=khach)
                for bt_id,qty in prepared:
                    old = DongGioHang.objects.filter(gio_hang=cart,bien_the_id=bt_id).first()
                    if (old.so_luong if old else 0)+qty>2147483647:
                        raise LoiBanHang({f'sl_{bt_id}':['Số lượng vượt phạm vi kiểu số nguyên của cột CSDL.']})
                    cart.themDong(variants[bt_id],qty)
        except IntegrityError:
            raise LoiBanHang({'__all__':['Không lưu được giỏ; toàn bộ thay đổi đã hoàn tác.']}) from None

    def suaDongGioHang(self, dong_id, so_luong):
        if so_luong is None:
            raise LoiBanHang(dong={dong_id:['Số lượng phải là số nguyên dương.']})
        return self._thayDoiDong(dong_id,so_luong)

    def xoaDongGioHang(self, dong_id):
        return self._thayDoiDong(dong_id,None)

    def _thayDoiDong(self, dong_id, so_luong):
        # UC06 b4/A1: khóa hồ sơ khách/giỏ; kiểm sở hữu, lỗi thì không ghi dòng nào.
        khach = self._khach()
        if so_luong is not None:
            try:
                so_luong = self._soLuong(so_luong)
            except ValueError:
                raise LoiBanHang(dong={dong_id:['Số lượng phải là số nguyên dương.']}) from None
        with transaction.atomic():
            KhachHang.objects.select_for_update().get(pk=khach.pk)
            row = DongGioHang.objects.select_for_update().filter(pk=dong_id,gio_hang__khach_hang=khach).first()
            if row is None:
                raise PermissionDenied
            cart = row.gio_hang
            if so_luong is None:
                cart.xoaDong(row.bien_the)
            else:
                row.so_luong = so_luong
                row.save(update_fields=['so_luong'])
                cart.save(update_fields=['updated_at'])


    @staticmethod
    def _thongTinThanhToan(order):
        # UC09, Bảng4.17/4.36: trạng thái thanh toán đơn chỉ dành cho trả trước.
        from m5_tai_chinh_cong_no.models import KhoanPhaiThu
        if order.hinh_thuc_tt == 'TRA_TRUOC':
            return {'nhan':order.get_trang_thai_tt_display(), 'ma':order.trang_thai_tt, 'so_du':None}
        receivable = KhoanPhaiThu.objects.filter(don_hang=order).first()
        if receivable:
            return {'nhan':receivable.get_trang_thai_display(), 'ma':receivable.trang_thai, 'so_du':receivable.so_du}
        return {'nhan':'—', 'ma':'', 'so_du':None}

    def layDonCuaKhach(self, trang_thai=''):
        # UC09 b1: chỉ chính khách; một bộ lọc trạng thái, mới nhất trước.
        from .du_lieu import DuLieuLocDonHang
        khach = self._khach()
        form = DuLieuLocDonHang({'trang_thai':trang_thai})
        if not form.is_valid():
            raise LoiBanHang(dict(form.errors))
        orders = DonHang.objects.filter(khach_hang=khach).order_by('-created_at','-pk')
        if form.cleaned_data['trang_thai']:
            orders = orders.filter(trang_thai=form.cleaned_data['trang_thai'])
        orders = list(orders)
        for order in orders:
            order.thanh_toan = self._thongTinThanhToan(order)
        return orders

    def xemChiTietDon(self, maDon):
        # UC09 b2–3/A1, TC27: kiểm chủ trước mọi truy vấn chi tiết, không có phép ghi.
        import logging
        from datetime import timedelta
        from math import ceil
        from django.db.models import Sum
        from .models import ChiTietDonHang, LichSuTrangThaiDon
        from m4_kho_giao_hang.models import VanDon
        from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
        from m6_hau_ban_hang.models import YeuCauHuyTra
        khach = self._khach()
        order = DonHang.objects.get(ma_don=maDon)
        if order.khach_hang_id != khach.pk:
            logging.getLogger('forme').info('UC09 truy_cap_bi_tu_choi nguoi_dung_id=%s ma_don=%s',khach.pk,order.ma_don)
            raise PermissionDenied
        van_don = VanDon.objects.filter(don_hang=order).first()  # BR12: tối đa một vận đơn chính.
        thu = GiaoDichThanhToan.objects.filter(don_hang=order,loai='THU',trang_thai='THANH_CONG').aggregate(t=Sum('so_tien'))['t'] or Decimal(0)
        con_thu = max(Decimal(0),order.tong_thanh_toan-thu)  # BR13, Bảng5.14 cho trả trước.
        now = timezone.now()
        # UC08 tiên quyết: hết hạn giữ vẫn được trả, UC08 A5 xử lý; không tự khôi phục giữ ở UC09.
        thanh_toan = (order.hinh_thuc_tt=='TRA_TRUOC' and con_thu>0 and (
            order.trang_thai=='CHO_THANH_TOAN' or
            (order.trang_thai=='CHO_XU_LY_NGOAI_LE' and order.ly_do_ngoai_le=='QUA_HAN_GIU')))
        # UC10 b1/BR15: hủy trước bàn giao; trạng thái đã giao/hủy/hoàn thành không được hủy (một điều kiện dùng chung
        # với HauBanHangCtrl.guiYeuCau, duyetYeuCau).
        from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
        huy = HauBanHangCtrl.chuaBanGiao(order)
        # UC10 b1/BR16: trả/đổi trong7ngày kể từ giao thành công, chưa thực hiện gửi yêu cầu.
        tra_doi = (order.trang_thai=='HOAN_THANH' and order.ngay_giao_thanh_cong is not None
                   and order.ngay_giao_thanh_cong<=now<=order.ngay_giao_thanh_cong+timedelta(days=7))
        return {'don':order, 'thanh_toan':self._thongTinThanhToan(order),
            'cac_dong':list(ChiTietDonHang.objects.filter(don_hang=order).select_related('bien_the__san_pham').order_by('pk')),
            'van_don':van_don,
            'lich_su':list(LichSuTrangThaiDon.objects.filter(don_hang=order).order_by('thoi_diem','pk')),
            'cac_yeu_cau':list(YeuCauHuyTra.objects.filter(don_hang=order).order_by('-created_at','-pk')),
            'cac_giao_dich':list(GiaoDichThanhToan.objects.filter(Q(don_hang=order)|Q(khoan_phai_thu__don_hang=order)|Q(de_nghi_hoan_tien__don_hang=order)).order_by('-thoi_diem','-pk')),
            'da_thu':thu,'con_phai_thu':con_thu,
            'gio_giu_con_lai':max(0,ceil((order.han_giu_hang-now).total_seconds()/3600)) if order.han_giu_hang else None,
            'hien_thanh_toan':thanh_toan,'hien_yeu_cau':huy or tra_doi,
            'loai_yeu_cau_hien':['Hủy'] if huy else ['Trả','Đổi'] if tra_doi else []}


class LoiDatHang(Exception):
    """UC07 A1/A4: thoát atomic trước khi view hiển thị lỗi."""


class DonNhapThayDoi(LoiDatHang):
    def __init__(self, don_moi):
        super().__init__('Thông tin hoặc tổng tiền đã thay đổi. Vui lòng kiểm tra và xác nhận lại.')
        self.don_moi = don_moi


class KhongDuHanMuc(LoiDatHang):
    def __init__(self, ly_do, con_lai):
        super().__init__(ly_do)
        self.con_lai = con_lai


class ThieuTonKho(LoiDatHang):
    def __init__(self, cac_sku):
        super().__init__('Không đủ hàng cho toàn bộ đơn.')
        self.cac_sku = cac_sku


class DatHangCtrl:
    """UC07/Hình 3.3; không giữ request/session, không gọi view hoặc ghi đơn nháp vào CSDL."""
    def __init__(self, nguoi_dung):
        self.nguoi_dung = nguoi_dung

    def _khach(self, khachId=None):
        if vai_tro_cua(self.nguoi_dung)!='KHACH_HANG':
            raise PermissionDenied
        if khachId is not None and str(khachId)!=str(self.nguoi_dung.pk):
            raise PermissionDenied
        return KhachHang.objects.select_related('hang_khach_hang').get(pk=self.nguoi_dung.pk)

    @staticmethod
    def _tinhTong(tien_hang, policy):
        # BR03, Hình 3.3 tt 19: ROUND_HALF_UP trên CK tổng đơn, không làm tròn từng dòng.
        tien_hang = Decimal(tien_hang)
        ck = (tien_hang*policy.ty_le_chiet_khau/Decimal(100)).quantize(Decimal('1'),rounding=ROUND_HALF_UP)
        phi = Decimal(str(settings.BANSI['PHI_VAN_CHUYEN']))
        return {key:str(value) for key,value in {'tien_hang':tien_hang,'tien_chiet_khau':ck,
            'phi_van_chuyen':phi,'tong_thanh_toan':tien_hang-ck+phi}.items()}

    def moFormDatHang(self, khachId, donNhap=None):
        # UC07 b1, Hình 3.3 tt 2–6: mặc định nhận hàng, hạn mức dẫn xuất.
        khach = self._khach(khachId)
        hang, policy = khach.layHangVaChinhSach()
        if policy is None:
            raise LoiDatHang('Hạng khách hàng chưa có chính sách hiệu lực.')
        gio = BanHangCtrl(self.nguoi_dung).layGioHang()
        if donNhap is not None:
            self._khach(donNhap['khach_id'])  # Bảng xác nhận độc lập với giỏ đã được giao dịch khác xóa.
        if not gio['cac_nhom'] and donNhap is None:
            raise LoiDatHang('Giỏ hàng trống. Vui lòng chọn sản phẩm.')
        preview = self._tinhTong(gio['tam_tinh'],policy) if not gio['chua_tinh_du'] else None
        return {'thong_tin_nhan':khach.layThongTinNhanHang(), 'cho_mua_chiu':policy.han_muc>0,
            'so_ngay_no':policy.so_ngay_no,'ma_hang':hang.ma_hang,'ten_hang':hang.ten_hang,
            'ty_le_chiet_khau':str(policy.ty_le_chiet_khau),'han_muc':policy.han_muc,
            'du_no':khach.tinhDuNo(),'cam_ket':khach.tinhCamKet(),'con_kha_dung':khach.hanMucConLai(),
            'gio':gio,'bang_tien':preview}

    def lapDonNhap(self, khachId, thongTinNhan, hinhThucTT):
        # UC07 b2, Hình 3.3 tt 8: DTO JSON thuần; view lưu session, chưa ghi don_hang.
        khach = self._khach(khachId)
        return self._lap(khach,thongTinNhan,hinhThucTT)

    def _lap(self, khach, thongTinNhan, hinhThucTT, kiem_lai=False, cac_dong_nhap=None):
        from .du_lieu import DuLieuDatHang
        from django.core.exceptions import ValidationError
        # Bước 8 chỉ kiểm đầu vào; hạn mức đã được form b1 dùng ẩn Mua chịu.
        # Đọc chính sách để chụp đơn ở đúng tt 17 sau vòng MOQ/giá 9–16.
        form = DuLieuDatHang({**thongTinNhan,'hinh_thuc_tt':hinhThucTT},cho_mua_chiu=True)
        if not form.is_valid():
            raise LoiDatHang(' '.join(str(e) for errors in form.errors.values() for e in errors))
        if cac_dong_nhap is None:
            cart = GioHang.objects.filter(khach_hang=khach).first()
            rows = list(cart.layDong()) if cart else []  # Hình3.3 tt9–10, chỉ khi lập nháp.
        else:
            # B6 kiểm lại các dòng đã chụp ở b2, không đọc giỏ có thể đã bị giao dịch thắng xóa.
            # Chỉ lấy id/số lượng từ nháp server; tên/trạng thái/giá đều đọc lại từ CSDL.
            from types import SimpleNamespace
            try:
                ids = [int(r['bien_the_id']) for r in cac_dong_nhap]
                if len(ids)!=len(set(ids)):
                    raise ValueError
                variants = {bt.pk:bt for bt in BienThe.objects.filter(pk__in=ids).select_related('san_pham__danh_muc')}
                rows = [SimpleNamespace(bien_the=variants[i],bien_the_id=i,
                    so_luong=BanHangCtrl._soLuong(r['so_luong'])) for i,r in zip(ids,cac_dong_nhap)]
            except (TypeError,ValueError,KeyError):
                raise LoiDatHang('Dòng đơn nháp không còn hợp lệ. Vui lòng lập lại từ giỏ.') from None
        if not rows:
            raise LoiDatHang('Giỏ hàng trống. Vui lòng chọn sản phẩm.')
        groups, lines, errors = {}, [], []
        for row in rows:
            sp = row.bien_the.san_pham
            group = groups.setdefault(sp.pk,{'sp':sp,'so_luong':0,'rows':[]})
            group['so_luong'] += row.so_luong
            group['rows'].append(row)
        today = timezone.localdate()
        for group in groups.values():
            sp, qty = group['sp'],group['so_luong']
            bands = sp.layBacGiaHieuLuc(today)
            moq = bands[0].so_luong_tu if bands else None
            # UC07 b3, BR01/BR02, tt 11–14; b6 recheck tt 23a–23b.
            try:
                if kiem_lai:
                    check = sp.kiemTraLai(qty,today)
                    ok, price = check['dat_moq'],check['don_gia']
                else:
                    ok = sp.trang_thai=='DANG_BAN' and sp.datMOQ(qty,today)
                    price = sp.layDonGia(qty,today) if ok else None
            except ValidationError:
                ok, price = False,None
            stopped = any(r.bien_the.trang_thai!='DANG_BAN' for r in group['rows'])
            if sp.trang_thai!='DANG_BAN' or stopped:
                errors.append(f'{sp.ten_san_pham}: sản phẩm hoặc biến thể đã ngừng bán.')
            elif moq is None:
                errors.append(f'{sp.ten_san_pham}: chưa có bảng giá hiệu lực.')
            elif qty<moq:
                errors.append(f'{sp.ten_san_pham} còn thiếu {moq-qty} chiếc để đạt MOQ.')
            elif not ok or price is None:
                errors.append(f'{sp.ten_san_pham}: không có bậc giá phù hợp.')
            else:
                for row in group['rows']:
                    lines.append({'bien_the_id':row.bien_the_id,'san_pham_id':sp.pk,'sku':row.bien_the.sku,
                        'ten_san_pham':sp.ten_san_pham,'mau_sac':row.bien_the.mau_sac,
                        'kich_thuoc':row.bien_the.kich_thuoc,'so_luong':row.so_luong,'moq':moq,'don_gia':str(price),
                        'thanh_tien':str(price*row.so_luong)})
        if errors:
            # UC07 A1, break tt 15–16: báo tất cả sản phẩm thiếu MOQ, không cộng chéo.
            raise LoiDatHang(' '.join(errors))
        hang, policy = khach.layHangVaChinhSach()  # Hình 3.3 tt 17–18, sau break A1.
        if policy is None:
            raise LoiDatHang('Hạng khách hàng chưa có chính sách hiệu lực.')
        if not kiem_lai and hinhThucTT=='MUA_CHIU' and policy.han_muc<=0:
            raise LoiDatHang('Hạng khách hàng không có hạn mức mua chịu.')
        display = {}
        for row in lines:
            group = display.setdefault(row['san_pham_id'],{'ten':row['ten_san_pham'],'moq':row['moq'],
                'tong_so_luong':0,'don_gia':row['don_gia'],'thanh_tien':Decimal(0),'cac_dong':[]})
            group['cac_dong'].append(dict(row))
            group['tong_so_luong'] += row['so_luong']
            group['thanh_tien'] += Decimal(row['thanh_tien'])
        for group in display.values():
            group['thanh_tien'] = str(group['thanh_tien'])
        nhan = {key:form.cleaned_data[key] for key in ('ten_nguoi_nhan','sdt_nhan','dia_chi_nhan')}
        return {'khach_id':khach.pk,'thong_tin_nhan':nhan,'hinh_thuc_tt':hinhThucTT,
            'cac_dong':lines,'cac_nhom':list(display.values()),'ma_hang':hang.ma_hang,'ten_hang':hang.ten_hang,
            'ty_le_chiet_khau':str(policy.ty_le_chiet_khau),'so_ngay_no':policy.so_ngay_no,
            **self._tinhTong(sum(Decimal(r['thanh_tien']) for r in lines),policy)}  # tt 19–21

    @staticmethod
    def _maDon(now):
        # UC07 b8: cấp mã duy nhất, không thêm bảng/sequence; lấy max đúng tiền tố tháng.
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_advisory_xact_lock(%s)',[230007])
        prefix = 'DH-'+timezone.localtime(now).strftime('%y%m')+'-'
        numbers = [int(ma[len(prefix):]) for ma in DonHang.objects.filter(ma_don__startswith=prefix).values_list('ma_don',flat=True)
                   if ma[len(prefix):].isdigit()]
        return prefix+f'{max(numbers,default=0)+1:04d}'

    def xacNhanDat(self, donNhap):
        # UC07 b5–10, Hình 3.3 tt 23, critical 23a–40.
        from django.db import DatabaseError
        from django.core.exceptions import ValidationError
        from .models import DonHang, ChiTietDonHang, GiuHang, LichSuTrangThaiDon
        from m2_san_pham_gia_si.models import HangKhachHang
        if not isinstance(donNhap,dict) or 'khach_id' not in donNhap:
            raise LoiDatHang('Đơn nháp không hợp lệ. Vui lòng lập lại từ giỏ.')
        khach = self._khach(donNhap['khach_id'])
        if not isinstance(donNhap.get('cac_dong'),list) or not donNhap['cac_dong'] or any(not isinstance(r,dict) or not isinstance(r.get('bien_the_id'),int) for r in donNhap['cac_dong']):
            raise LoiDatHang('Dòng đơn nháp không hợp lệ. Vui lòng lập lại từ giỏ.')
        try:
            with transaction.atomic():
                # Khóa kỹ thuật đồng bộ giỏ với UC06 (cùng thứ tự KH -> SP), không phải kiểm tín dụng TRA_TRUOC.
                khach = KhachHang.objects.select_for_update(of=('self',)).select_related('hang_khach_hang').get(pk=khach.pk)
                cart = GioHang.objects.filter(khach_hang=khach).first()
                if cart is None:
                    raise LoiDatHang('Không còn giỏ hàng. Vui lòng lập lại đơn nháp.')
                ids = list(BienThe.objects.filter(pk__in=[r['bien_the_id'] for r in donNhap['cac_dong']]).values_list('san_pham_id',flat=True))
                list(SanPham.objects.select_for_update().filter(pk__in=ids).order_by('pk'))
                list(HangKhachHang.objects.select_for_update().filter(pk=khach.hang_khach_hang_id))
                fresh = self._lap(khach,donNhap.get('thong_tin_nhan',{}),donNhap.get('hinh_thuc_tt'),kiem_lai=True,cac_dong_nhap=donNhap['cac_dong'])
                if fresh != donNhap:
                    # tt 23a–23b: ngoại lệ thoát atomic; chưa đặt/giữ gì, hiển thị lại để xác nhận.
                    raise DonNhapThayDoi(fresh)
                if fresh['hinh_thuc_tt']=='MUA_CHIU':
                    khach = KhachHang.khoaHoSoTinDung(khach.pk)  # tt 24
                    _, policy = khach.layHangVaChinhSach()
                    no_qua_han = khach.coNoQuaHan()  # tt 25
                    du_no, cam_ket = khach.tinhDuNo(),khach.tinhCamKet()  # tt 25–26
                    if no_qua_han:
                        raise KhongDuHanMuc('Khách hàng có khoản phải thu quá hạn.',policy.han_muc-du_no-cam_ket)
                    if du_no+cam_ket+Decimal(fresh['tong_thanh_toan'])>policy.han_muc:
                        raise KhongDuHanMuc('Tổng nghĩa vụ vượt hạn mức mua chịu.',policy.han_muc-du_no-cam_ket)
                    # A2 tt 27–28: exception ra ngoài atomic để rollback và nhả khóa.
                # b7 tt 29–30: khóa thực sự từng SKU ngay, theo bien_the_id tăng dần.
                stocks = {row['bien_the_id']:TonKho.khoa(row['bien_the_id'])
                          for row in sorted(fresh['cac_dong'],key=lambda r:r['bien_the_id'])}
                missing = [{'sku':row['sku'],'kha_dung':stocks[row['bien_the_id']].tonKhaDung() if stocks[row['bien_the_id']] else 0}
                    for row in fresh['cac_dong'] if stocks[row['bien_the_id']] is None or stocks[row['bien_the_id']].tonKhaDung()<row['so_luong']]
                if missing:
                    raise ThieuTonKho(missing)  # A3 rollback tt 31–32, view tt 44
                now = timezone.now()
                tra_truoc = fresh['hinh_thuc_tt']=='TRA_TRUOC'
                expiry = now+settings.BANSI['THOI_HAN_GIU_HANG'] if tra_truoc else None
                state = 'CHO_THANH_TOAN' if tra_truoc else 'SAN_SANG_XUAT'
                order = DonHang.taoDon(  # tt 33: NOT NULL cần gán đích ban đầu ngay khi INSERT.
                    ma_don=self._maDon(now),khach_hang=khach,hinh_thuc_tt=fresh['hinh_thuc_tt'],
                    trang_thai=state,trang_thai_tt='CHUA_THU',**fresh['thong_tin_nhan'],ma_hang_ap_dung=fresh['ma_hang'],
                    ty_le_chiet_khau=Decimal(fresh['ty_le_chiet_khau']),so_ngay_no=fresh['so_ngay_no'],
                    **{key:Decimal(fresh[key]) for key in ('tien_hang','tien_chiet_khau','phi_van_chuyen','tong_thanh_toan')},
                    han_giu_hang=expiry,ly_do_ngoai_le=None,so_lan_giu_lai=0,ngay_vao_ngoai_le=None,ngay_giao_thanh_cong=None)
                for row in fresh['cac_dong']:  # tt 33a
                    ChiTietDonHang.objects.create(don_hang=order,bien_the_id=row['bien_the_id'],so_luong=row['so_luong'],
                        don_gia_si=Decimal(row['don_gia']),thanh_tien=Decimal(row['thanh_tien']))
                LichSuTrangThaiDon.objects.create(don_hang=order,trang_thai_cu=None,trang_thai_moi=state,
                    ly_do='Đặt hàng sỉ',nguoi_thuc_hien=self.nguoi_dung,thoi_diem=now)  # tt 33b
                for row in fresh['cac_dong']:
                    GiuHang.objects.create(don_hang=order,yeu_cau_huy_tra=None,bien_the_id=row['bien_the_id'],
                        so_luong=row['so_luong'],trang_thai='DANG_GIU',het_han_luc=expiry)  # tt 34
                    stocks[row['bien_the_id']].giu(row['so_luong'])  # tt 35
                order.chuyenTrangThai(state)  # tt 36–37; không thêm lịch sử trùng ban đầu.
            # tt 38: đã commit, không bắt nghiệp vụ bên trong atomic.
        except (DatabaseError,ValidationError):
            raise LoiDatHang('Không lưu được đơn hàng. Toàn bộ giao dịch đã hoàn tác, vui lòng thử lại.') from None  # A4
        transaction.on_commit(cart.xoaHet)  # tt 39; nằm ngoài catch A4, chỉ sau commit, không xóa giỏ khi rollback.
        return order  # tt 40, view thông báo tt 45.

    def xacNhanChuyenTraTruoc(self, donNhap):
        # UC07 A2, Hình 3.3 tt 43: chạy lại toàn bộ b6, không tự động đổi khi khách chưa đồng ý.
        from copy import deepcopy
        draft = deepcopy(donNhap)
        draft['hinh_thuc_tt'] = 'TRA_TRUOC'
        return self.xacNhanDat(draft)

    def layKetQuaDatHang(self, don_id):
        # Chỉ kết quả UC07 của chính khách, chưa thực hiện màn hình UC09.
        khach = self._khach()
        order = DonHang.objects.filter(pk=don_id,khach_hang=khach).first()
        if order is None:
            raise PermissionDenied
        return order

    # ================================================================== UC12 – Xử lý đơn ngoại lệ (lát 4.4)
    # Lớp biên FormDonNgoaiLe (NB-01, Hình 6.6). Phương thức bổ sung theo docs/03 mục 3.3: giuLaiHang, huyDonNgoaiLe;
    # thêm layHangDoiNgoaiLe, xemDonNgoaiLe, lapDeNghiHoanTien (Q2) và hai việc cho TacVuDinhKy (docs/07 mục 7.3).
    NGUON_HOAN_NB01 = ('NGOAI_LE', 'GIAO_THAT_BAI', 'THU_SAU_HUY')

    def _nvBanHang(self):
        from m1_tai_khoan.models import NhanVien
        if vai_tro_cua(self.nguoi_dung) != 'BAN_HANG':
            raise PermissionDenied  # UC12 tác nhân chính: NV bán hàng; NV kho, Kế toán không thao tác.
        return NhanVien.objects.get(pk=self.nguoi_dung.pk)

    @staticmethod
    def hanXuLy(order):
        # BR08: đơn ngoại lệ phải được xử lý trong BANSI["THOI_HAN_NGOAI_LE"] (72 giờ) tính từ ngay_vao_ngoai_le.
        if order.ngay_vao_ngoai_le is None:
            return None
        return order.ngay_vao_ngoai_le + settings.BANSI['THOI_HAN_NGOAI_LE']

    @staticmethod
    def _canGiu(order):
        # UC12 b2, b4 (bao hàm UC29): theo từng SKU, phần cần giữ thêm = số lượng đơn − phân bổ Đang giữ còn hợp lệ, đủ.
        from .models import ChiTietDonHang, GiuHang
        cac_dong = list(ChiTietDonHang.objects.filter(don_hang=order).select_related('bien_the__san_pham')
                        .order_by('bien_the_id'))
        giu = {g.bien_the_id: g for g in GiuHang.objects.filter(don_hang=order, trang_thai='DANG_GIU')}
        ton = {t.bien_the_id: t for t in TonKho.objects.filter(bien_the_id__in=[d.bien_the_id for d in cac_dong])}
        ket_qua = []
        for d in cac_dong:
            g = giu.get(d.bien_the_id)
            hop_le = g is not None and g.so_luong == d.so_luong and g.kiemTraConHieuLuc()
            can = 0 if hop_le else d.so_luong
            kha_dung = ton[d.bien_the_id].tonKhaDung() if d.bien_the_id in ton else 0
            ket_qua.append({'dong': d, 'dang_giu': g.so_luong if hop_le else 0, 'can_giu': can,
                            'kha_dung': kha_dung, 'thieu': max(0, can - kha_dung)})
        return ket_qua

    @staticmethod
    def _choGiuLai(order):
        # UC12 b4, A2, A3: điều kiện hiển thị và kiểm nút "Giữ lại hàng" (kiểm lại dưới khóa ở giuLaiHang).
        if order.hinh_thuc_tt == 'MUA_CHIU' and order.khach_hang.coNoQuaHan():
            return False, 'Khách có nợ quá hạn: đơn mua chịu chỉ được hủy (UC12 A2).'
        if (order.hinh_thuc_tt == 'TRA_TRUOC' and order.trang_thai_tt != 'DA_THU_DU'
                and order.so_lan_giu_lai >= 1):
            return False, 'Đơn chưa thanh toán đã được giữ lại một lần (UC12 A3).'
        return True, ''

    @staticmethod
    def skuKhoBaoThieu(order):
        # UC12 b2 + UC16 A1: SKU kho báo thiếu/lệch khi xuất, đọc từ dòng lịch sử UC16 A1 ghi lúc vào ngoại lệ
        # ("Thiếu hàng khi xuất: <SKU> cần N, quét M[, giữ K]; ..."). Không thêm cột; ly_do bị cắt ở 255 ký tự thì
        # có thể thiếu SKU cuối.
        import re
        from .models import LichSuTrangThaiDon
        if order.ly_do_ngoai_le != 'THIEU_HANG_KHI_XUAT':
            return set()
        dong = (LichSuTrangThaiDon.objects.filter(don_hang=order, trang_thai_moi='CHO_XU_LY_NGOAI_LE',
                                                  ly_do__startswith='Thiếu hàng khi xuất:')
                .order_by('-thoi_diem', '-pk').values_list('ly_do', flat=True).first())
        if not dong:
            return set()
        return set(re.findall(r'(?:: |; )(\S+) cần \d+, quét \d+', dong))

    def _dongHangDoi(self, order):
        cac_sku = self._canGiu(order)
        bao_thieu = self.skuKhoBaoThieu(order)
        for r in cac_sku:
            r['kho_bao_thieu'] = r['dong'].bien_the.sku in bao_thieu
        thieu = sum(r['thieu'] for r in cac_sku)
        cho_giu, ly_do_chan = self._choGiuLai(order)
        da_thu = order.layDaThu() if order.hinh_thuc_tt == 'TRA_TRUOC' else 0
        return {'don': order, 'cac_sku': cac_sku, 'thieu': thieu, 'cac_sku_thieu': [r for r in cac_sku if r['thieu']],
                'cho_giu_lai': cho_giu, 'ly_do_chan': ly_do_chan, 'da_thu': da_thu, 'han_xu_ly': self.hanXuLy(order),
                'qua_han_xu_ly': self.hanXuLy(order) is not None and self.hanXuLy(order) <= timezone.now(),
                'kho_bao_thieu': bool(bao_thieu)}

    @staticmethod
    def tienChoHoan(order):
        # UC08 A6, UC12 b5, BR13: phần nghĩa vụ hoàn chưa được đề nghị = Σ THU Thành công − Σ đề nghị Chờ duyệt,
        # Đã duyệt, Đã hoàn (mỗi đề nghị một lần, không cộng HOAN). Dẫn xuất, không lưu cột (Bảng 5.14).
        from django.db.models import Sum
        from m6_hau_ban_hang.models import DeNghiHoanTien
        de_nghi = DeNghiHoanTien.objects.filter(don_hang=order, trang_thai__in=['CHO_DUYET', 'DA_DUYET', 'DA_HOAN']
                                                ).aggregate(t=Sum('so_tien'))['t'] or 0
        return max(0, order.layDaThu() - de_nghi)

    @classmethod
    def danhSachTienChoHoan(cls):
        # Q2: danh sách Tiền chờ hoàn (đơn Đã hủy có khoản thu chưa được đề nghị hoàn) – chỉ đọc ở NB-01, NB-03.
        from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
        ids = GiaoDichThanhToan.objects.filter(loai='THU', trang_thai='THANH_CONG', don_hang__trang_thai='DA_HUY'
                                               ).values_list('don_hang_id', flat=True).distinct()
        ket_qua = []
        for order in DonHang.objects.filter(pk__in=ids).select_related('khach_hang').order_by('created_at', 'pk'):
            con = cls.tienChoHoan(order)
            if con > 0:
                ket_qua.append({'don': order, 'da_thu': order.layDaThu(), 'chua_de_nghi': con})
        return ket_qua

    # UC12 b2, Hình 6.6: thẻ đếm theo lý do, bảng đơn sắp theo thời hạn xử lý còn lại, tồn khả dụng hiện tại.
    def layHangDoiNgoaiLe(self):
        from m6_hau_ban_hang.models import YeuCauHuyTra
        self._nvBanHang()
        cac_don = list(DonHang.objects.filter(trang_thai='CHO_XU_LY_NGOAI_LE').select_related('khach_hang'))
        cac_don.sort(key=lambda d: (self.hanXuLy(d) is None, self.hanXuLy(d) or d.created_at, d.pk))
        dem = {ma: sum(1 for d in cac_don if d.ly_do_ngoai_le == ma)
               for ma in ('QUA_HAN_GIU', 'THIEU_HANG_KHI_XUAT', 'DA_TT_THIEU_HANG')}
        return {'cac_dong': [self._dongHangDoi(d) for d in cac_don], 'dem': dem,
                'so_yeu_cau_cho_duyet': YeuCauHuyTra.objects.filter(trang_thai='CHO_DUYET').count(),
                'tien_cho_hoan': self.danhSachTienChoHoan(), 'du_lieu_luc': timezone.now()}

    # UC12 b2: chi tiết đơn, số đã thu, thời hạn xử lý còn lại, tồn khả dụng từng SKU; đơn Đã hủy: Tiền chờ hoàn (Q2).
    def xemDonNgoaiLe(self, maDon):
        from .models import LichSuTrangThaiDon
        self._nvBanHang()
        order = DonHang.objects.select_related('khach_hang').get(ma_don=maDon)
        if order.trang_thai not in ('CHO_XU_LY_NGOAI_LE', 'DA_HUY'):
            raise DonHang.DoesNotExist
        data = self._dongHangDoi(order) if order.trang_thai == 'CHO_XU_LY_NGOAI_LE' else {
            'don': order, 'da_thu': order.layDaThu()}
        data['lich_su'] = list(LichSuTrangThaiDon.objects.filter(don_hang=order).select_related('nguoi_thuc_hien')
                               .order_by('thoi_diem', 'pk'))
        data['chua_de_nghi'] = self.tienChoHoan(order) if order.trang_thai == 'DA_HUY' else 0
        data['cac_nguon'] = self.nguonHoanHopLe(order) if data['chua_de_nghi'] else []
        from m6_hau_ban_hang.models import DeNghiHoanTien
        from m5_tai_chinh_cong_no.dieu_khien import ThanhToanCtrl
        data['cac_de_nghi'] = list(DeNghiHoanTien.objects.filter(don_hang=order).select_related('nguoi_lap')
                                   .order_by('created_at', 'pk'))
        # UC21 A1: đề nghị Chờ duyệt vượt mức được hoàn -> NV lập xem lại (dẫn xuất lúc hiển thị).
        data['vuot_muc'] = (any(d.trang_thai == 'CHO_DUYET' for d in data['cac_de_nghi'])
                            and ThanhToanCtrl.vuotMucDuocHoan(order))
        data['du_lieu_luc'] = timezone.now()
        return data

    @staticmethod
    def _khoaGiuVaTon(order):
        # docs/05 thứ tự khóa: đơn (đã khóa) -> GiuHang hiện hành -> TonKho theo bien_the_id tăng dần.
        from .models import ChiTietDonHang, GiuHang
        cac_dong = list(ChiTietDonHang.objects.filter(don_hang=order).select_related('bien_the').order_by('bien_the_id'))
        cac_giu = list(GiuHang.objects.select_for_update().filter(don_hang=order, trang_thai='DANG_GIU')
                       .order_by('bien_the_id'))
        ids = sorted({d.bien_the_id for d in cac_dong} | {g.bien_the_id for g in cac_giu})
        return cac_dong, cac_giu, {i: TonKho.khoa(i) for i in ids}

    @classmethod
    def giaiPhongGiuHang(cls, order):
        # UC12 b1, b5: giải phóng mọi bản ghi Đang giữ của đơn (GiuHang DA_GIAI_PHONG, giảm ton_da_giu).
        _, cac_giu, ton = cls._khoaGiuVaTon(order)
        for g in cac_giu:
            g.giaiPhong()
            ton[g.bien_the_id].giaiPhong(g.so_luong)
        return len(cac_giu)

    @classmethod
    def thuGiuLai(cls, order, hetHanLuc):
        # UC12 b4 (dùng chung cho UC12 A4, UC08 A5, UC19 b5): gọi trong transaction, đơn đã khóa. Giữ nguyên phân
        # bổ Đang giữ hợp lệ, đủ; SKU thiếu/không hợp lệ: giải phóng bản ghi cũ, kiểm tồn, tạo GiuHang MỚI (không
        # kích hoạt lại lịch sử). Thiếu bất kỳ SKU nào -> hoàn tác savepoint, trả danh sách SKU thiếu.
        from .models import GiuHang
        cac_dong, cac_giu, ton = cls._khoaGiuVaTon(order)
        giu = {g.bien_the_id: g for g in cac_giu}
        thieu = []
        try:
            with transaction.atomic():  # Savepoint: "nếu thiếu thì hoàn tác các thay đổi của lần giữ lại".
                for g in cac_giu:
                    if g.bien_the_id not in {d.bien_the_id for d in cac_dong}:
                        g.giaiPhong()
                        ton[g.bien_the_id].giaiPhong(g.so_luong)
                for d in cac_dong:
                    g = giu.get(d.bien_the_id)
                    if g is not None and g.so_luong == d.so_luong and g.kiemTraConHieuLuc():
                        continue
                    if g is not None:
                        g.giaiPhong()
                        ton[d.bien_the_id].giaiPhong(g.so_luong)
                    t = ton[d.bien_the_id]
                    if t is None or t.tonKhaDung() < d.so_luong:  # BR07.
                        thieu.append({'sku': d.bien_the.sku, 'can': d.so_luong,
                                      'kha_dung': t.tonKhaDung() if t else 0})
                        continue
                    GiuHang.objects.create(don_hang=order, yeu_cau_huy_tra=None, bien_the_id=d.bien_the_id,
                                           so_luong=d.so_luong, trang_thai='DANG_GIU', het_han_luc=hetHanLuc)
                    t.giu(d.so_luong)
                if thieu:
                    raise ThieuTonKho(thieu)
                # Mọi bản ghi Đang giữ của đơn nhận cùng hạn giữ mới (null khi đã thu đủ/mua chịu – BR08).
                GiuHang.objects.filter(don_hang=order, trang_thai='DANG_GIU').update(het_han_luc=hetHanLuc)
        except ThieuTonKho as exc:
            return exc.cac_sku
        return []

    @staticmethod
    def _choXuat(order):
        # UC12 b4: đơn đã thu đủ hoặc mua chịu -> Sẵn sàng xuất kho, hetHanLuc rỗng.
        return order.hinh_thuc_tt == 'MUA_CHIU' or order.trang_thai_tt == 'DA_THU_DU'

    @staticmethod
    def _chuoiThieu(thieu):
        return '; '.join(f"{r['sku']} cần {r['can']}, khả dụng {r['kha_dung']}" for r in thieu)

    # UC12 b3–4, A1–A3; docs/03: giuLaiHang. ngayHen dùng cho A1 (Q6: ghi vào lich_su_trang_thai_don.ly_do).
    def giuLaiHang(self, maDon, ngayHen=None):
        from .models import LichSuTrangThaiDon
        nv = self._nvBanHang()
        with transaction.atomic():
            order = DonHang.objects.select_for_update().select_related('khach_hang').get(ma_don=maDon)
            if order.trang_thai != 'CHO_XU_LY_NGOAI_LE':
                raise LoiDatHang('Đơn không còn ở Chờ xử lý ngoại lệ.')  # Bảng 4.37: thao tác đến sau dừng.
            cho, ly_do = self._choGiuLai(order)
            if not cho:
                raise LoiDatHang(ly_do)  # A2, A3.
            now = timezone.now()
            xuat = self._choXuat(order)
            han = None if xuat else now + settings.BANSI['THOI_HAN_GIU_HANG']
            thieu = self.thuGiuLai(order, han)
            if thieu:
                # A1: vẫn thiếu hàng -> giữ trạng thái ngoại lệ; NV ghi ngày hẹn kiểm tra lại trong thời hạn xử lý.
                if ngayHen is None:
                    raise ThieuTonKho(thieu)
                han_xu_ly = self.hanXuLy(order)
                if ngayHen < timezone.localdate() or (han_xu_ly and ngayHen > timezone.localtime(han_xu_ly).date()):
                    raise LoiDatHang('Ngày hẹn phải trong thời hạn xử lý còn lại.')
                LichSuTrangThaiDon.objects.create(
                    don_hang=order, trang_thai_cu=order.trang_thai, trang_thai_moi=order.trang_thai,
                    ly_do=(f'Hẹn kiểm tra lại {ngayHen:%d/%m/%Y}. Thiếu: {self._chuoiThieu(thieu)}')[:255],
                    nguoi_thuc_hien=nv, thoi_diem=now)
                transaction.on_commit(lambda: log_nv.info('UC12 A1 hen_kiem_tra ma_don=%s ngay=%s', maDon, ngayHen))
                return {'giu_lai': False, 'thieu': thieu, 'ngay_hen': ngayHen}
            order.han_giu_hang = han
            order.ngay_vao_ngoai_le = None  # BR08: dừng hẳn thời hạn 72 giờ của đợt ngoại lệ cũ.
            fields = ['han_giu_hang', 'ngay_vao_ngoai_le']
            if not xuat:
                order.so_lan_giu_lai = 1  # Chỉ giữ lại một lần đơn chưa thu đủ (ck_don_hang_so_lan_giu_lai).
                fields.append('so_lan_giu_lai')
            order.save(update_fields=fields)
            order.chuyenTrangThai('SAN_SANG_XUAT' if xuat else 'CHO_THANH_TOAN', 'NV giữ lại hàng (UC12 b4).', nv)
            transaction.on_commit(lambda: log_nv.info('UC12 giu_lai ma_don=%s trang_thai=%s thong_bao_khach',
                                                      maDon, 'SAN_SANG_XUAT' if xuat else 'CHO_THANH_TOAN'))
        return {'giu_lai': True, 'don': order}

    # UC12 b3, b5–6; docs/03: huyDonNgoaiLe. Không tự lập hoàn: đơn đã thu vào Tiền chờ hoàn, NV lập đề nghị (Q2).
    def huyDonNgoaiLe(self, maDon, lyDo):
        nv = self._nvBanHang()
        ly_do = (lyDo or '').strip()
        if not ly_do:
            raise LoiDatHang('Nhập lý do hủy.')
        with transaction.atomic():
            order = DonHang.objects.select_for_update().get(ma_don=maDon)
            if order.trang_thai != 'CHO_XU_LY_NGOAI_LE':
                raise LoiDatHang('Đơn không còn ở Chờ xử lý ngoại lệ.')
            self.giaiPhongGiuHang(order)  # b5: giải phóng toàn bộ hàng còn giữ; cam kết mua chịu tự hết (dẫn xuất).
            order.huy(f'Hủy đơn ngoại lệ: {ly_do}'[:255], nv)  # BR15.
            cho_hoan = self.tienChoHoan(order)
            transaction.on_commit(lambda: log_nv.info('UC12 huy ma_don=%s tien_cho_hoan=%s thong_bao_khach',
                                                      maDon, cho_hoan))
        return {'don': order, 'tien_cho_hoan': cho_hoan}

    def nguonHoanHopLe(self, order):
        # Q2: NV lập đề nghị ở NB-01 cho nguồn NGOAI_LE (hủy từ ngoại lệ), GIAO_THAT_BAI (hủy sau giao thất bại),
        # THU_SAU_HUY (có khoản thu ghi sau thời điểm hủy). HUY_DON, TRA_HANG, DOI_HANG đi qua UC14 (lát 5.x).
        from .models import LichSuTrangThaiDon
        from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
        huy = LichSuTrangThaiDon.objects.filter(don_hang=order, trang_thai_moi='DA_HUY').order_by('-thoi_diem').first()
        if huy is None:
            return []
        # trang_thai_tt của đơn Đã hủy giữ nguyên lúc hủy (tiền về sau hủy chỉ vào Tiền chờ hoàn – UC08 A6), nên
        # CHUA_THU nghĩa là mọi khoản thu đều đến sau khi hủy.
        co_thu_truoc_huy = order.trang_thai_tt != 'CHUA_THU'
        nguon = []
        if co_thu_truoc_huy and huy.trang_thai_cu == 'CHO_XU_LY_NGOAI_LE':
            nguon.append('NGOAI_LE')
        if co_thu_truoc_huy and huy.trang_thai_cu == 'GIAO_THAT_BAI':
            nguon.append('GIAO_THAT_BAI')
        if not co_thu_truoc_huy or GiaoDichThanhToan.objects.filter(
                don_hang=order, loai='THU', trang_thai='THANH_CONG', thoi_diem__gte=huy.thoi_diem).exists():
            nguon.append('THU_SAU_HUY')
        return nguon

    # UC12 b5, UC08 A6, UC19 A4, BR13 (Q2 – hộp thoại "Lập đề nghị hoàn" trên chi tiết đơn ở NB-01).
    def lapDeNghiHoanTien(self, maDon, soTien, nguonPhatSinh):
        from m6_hau_ban_hang.models import DeNghiHoanTien
        nv = self._nvBanHang()
        with transaction.atomic():
            order = DonHang.objects.select_for_update().get(ma_don=maDon)  # Bảng 4.37: khóa đơn khi lập đề nghị.
            if order.trang_thai != 'DA_HUY':
                raise LoiDatHang('Chỉ lập đề nghị hoàn cho đơn Đã hủy có tiền đã thu.')
            if nguonPhatSinh not in self.nguonHoanHopLe(order):
                raise LoiDatHang('Nguồn phát sinh không đúng với đơn.')
            con = self.tienChoHoan(order)
            if soTien is None or soTien <= 0 or soTien > con:
                raise LoiDatHang(f'Số tiền phải lớn hơn 0 và không vượt phần chưa được đề nghị {con:,.0f} đ.'
                                 .replace(',', '.'))
            de_nghi = DeNghiHoanTien.objects.create(don_hang=order, yeu_cau_huy_tra=None,
                                                    nguon_phat_sinh=nguonPhatSinh, so_tien=soTien,
                                                    trang_thai='CHO_DUYET', nguoi_lap=nv)
            transaction.on_commit(lambda: log_nv.info('UC12 lap_de_nghi_hoan ma_don=%s de_nghi=%s so_tien=%s',
                                                      maDon, de_nghi.pk, soTien))
        return de_nghi

    # ------------------------------------------------------------------ TacVuDinhKy (UC12 b1, A5; BR08)
    @classmethod
    def hetHanGiuHang(cls, donId):
        # UC12 b1 (và A5 đợt mới): đơn trả trước Chờ thanh toán quá hạn giữ chưa thu đủ -> giải phóng hàng giữ,
        # Chờ xử lý ngoại lệ QUA_HAN_GIU, ngay_vao_ngoai_le = bây giờ. Không lập hoàn. Một transaction mỗi đơn.
        with transaction.atomic():
            order = DonHang.objects.select_for_update().get(pk=donId)
            now = timezone.now()
            if not (order.hinh_thuc_tt == 'TRA_TRUOC' and order.trang_thai == 'CHO_THANH_TOAN'
                    and order.trang_thai_tt != 'DA_THU_DU' and order.han_giu_hang and order.han_giu_hang <= now):
                return False  # Bảng 4.37: thanh toán/NV đến trước, tác vụ kiểm lại dưới khóa rồi dừng.
            cls.giaiPhongGiuHang(order)
            order.capNhatLyDo('QUA_HAN_GIU', now)
            order.chuyenTrangThai('CHO_XU_LY_NGOAI_LE', 'Quá hạn giữ hàng, chưa thu đủ (BR08).')
            ma = order.ma_don
            transaction.on_commit(lambda: log_nv.info('UC12 b1 qua_han_giu ma_don=%s thong_bao_khach_nv_ban_hang', ma))
        return True

    @classmethod
    def hetHanNgoaiLe(cls, donId):
        # UC12 A5, BR08: hết 72 giờ của đợt ngoại lệ QUA_HAN_GIU (đơn trả trước) mà chưa thu đồng nào -> tự hủy
        # (không hoàn). Mọi đơn ngoại lệ khác quá 72 giờ (mua chịu, đã thu một phần/đủ, DA_TT_THIEU_HANG,
        # THIEU_HANG_KHI_XUAT) không tự hủy, nhắc NV và quản trị viên (log, Q4; BR08 "phải được xử lý trong 72 giờ").
        # Trả 'huy' | 'nhac' | None.
        with transaction.atomic():
            order = DonHang.objects.select_for_update().get(pk=donId)
            han = cls.hanXuLy(order)
            if not (order.trang_thai == 'CHO_XU_LY_NGOAI_LE' and han and han <= timezone.now()):
                return None
            ma, ly_do = order.ma_don, order.ly_do_ngoai_le
            if not (ly_do == 'QUA_HAN_GIU' and order.hinh_thuc_tt == 'TRA_TRUOC' and order.layDaThu() == 0):
                transaction.on_commit(lambda: log_nv.warning('UC12 A5 nhac_nv_qtv ma_don=%s ly_do=%s qua_han_xu_ly',
                                                             ma, ly_do))
                return 'nhac'
            cls.giaiPhongGiuHang(order)
            order.huy('Tự hủy: quá thời hạn xử lý ngoại lệ, chưa thu tiền (BR08).')
            transaction.on_commit(lambda: log_nv.info('UC12 A5 tu_huy ma_don=%s thong_bao_khach', ma))
        return 'huy'


import logging  # noqa: E402
log_nv = logging.getLogger('forme')
