"""Module M3 – Bán hàng (Người 2).

BanHangCtrl: UC04, UC05, UC06, UC09 (lớp bổ sung, docs/07 7.2).
DatHangCtrl: UC07 (Hình 3.3, tên phương thức đúng thông điệp 2, 8, 23, 43) và UC12.

Quy ước: mọi kiểm tra quyền và chủ sở hữu ở đây, không dựa vào việc ẩn nút. Lỗi nghiệp vụ được
ném ra khỏi khối transaction.atomic để Django hoàn tác toàn bộ; lớp biên bắt và hiển thị.
"""
import logging
from dataclasses import asdict, dataclass, field
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone

from apigateway.quyen import vai_tro_cua
from m1_tai_khoan.models import KhachHang
from m2_san_pham_gia_si.models import BienThe, DanhMuc, SanPham
from m4_kho_giao_hang.models import TonKho, VanDon
from .ma_chung_tu import capMa
from .models import ChiTietDonHang, DonHang, GioHang, GiuHang, LichSuTrangThaiDon

nhat_ky = logging.getLogger('forme')


# ---------------------------------------------------------------- lỗi trả cho lớp biên
class LoiNghiepVu(Exception):
    """Lỗi có thông báo cho người dùng; Ctrl đã hoàn tác (nếu có giao dịch)."""


class LoiDuLieu(LoiNghiepVu):
    def __init__(self, loi):
        super().__init__('Dữ liệu chưa hợp lệ.')
        self.loi = loi  # {khóa: [thông báo]}


class LoiMOQ(LoiNghiepVu):
    # UC07 A1, Hình 3.3 tt 15: loi(sanPham, soLuongConThieu).
    def __init__(self, cac_loi):
        self.cac_loi = cac_loi  # [(tên sản phẩm, số còn thiếu hoặc None nếu ngừng bán)]
        super().__init__(' '.join(
            f'{ten} đã ngừng bán, hãy xóa khỏi giỏ.' if thieu is None
            else f'{ten} chưa đạt MOQ: còn thiếu {thieu} chiếc.' for ten, thieu in cac_loi))


class LoiHanMuc(LoiNghiepVu):
    # UC07 A2, Hình 3.3 tt 27–28: deNghiChuyenTraTruoc(hanMucConLai).
    def __init__(self, ly_do, han_muc_con_lai):
        self.han_muc_con_lai = han_muc_con_lai
        super().__init__(ly_do)


class LoiThieuTon(LoiNghiepVu):
    # UC07 A3, Hình 3.3 tt 32: loi(SKU, soLuongKhaDung); UC12 A1 dùng lại.
    def __init__(self, cac_sku):
        self.cac_sku = cac_sku  # [(sku, khả dụng, cần)]
        super().__init__('Không đủ tồn khả dụng: ' + '; '.join(
            f'{sku} còn {kha_dung} (cần {can})' for sku, kha_dung, can in cac_sku) + '.')


class LoiTongThayDoi(LoiNghiepVu):
    # UC07 b6, Hình 3.3 tt 23a–23b: tổng khác bảng đã hiển thị → hiển thị lại để khách xác nhận.
    def __init__(self, don_nhap):
        self.don_nhap = don_nhap
        super().__init__('Giá hoặc chính sách vừa thay đổi; tổng thanh toán đã được tính lại, '
                         'vui lòng kiểm tra và xác nhận lại.')


# ---------------------------------------------------------------- tiện ích dùng chung
def lamTron(so):
    # docs/05 5.7: Decimal, làm tròn đến đồng ROUND_HALF_UP.
    return Decimal(so).quantize(Decimal('1'), rounding=ROUND_HALF_UP)


def tongThuCuaDon(don):
    """Σ THU Thành công của đơn (gắn đơn hoặc gắn khoản phải thu của đơn) – giới hạn đề nghị hoàn."""
    from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
    return GiaoDichThanhToan.objects.filter(loai='THU', trang_thai='THANH_CONG').filter(
        Q(don_hang=don) | Q(khoan_phai_thu__don_hang=don)).aggregate(s=Sum('so_tien'))['s'] or Decimal(0)


def daThuTraTruoc(don):
    """Bảng 5.14: đã thu của đơn trả trước = Σ THU Thành công theo don_hang_id."""
    from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
    return GiaoDichThanhToan.objects.filter(loai='THU', trang_thai='THANH_CONG', don_hang=don).aggregate(
        s=Sum('so_tien'))['s'] or Decimal(0)


def tongDeNghiConHieuLuc(don, tru_yeu_cau=None, chi_yeu_cau=None):
    """Bảng 4.37: Σ đề nghị Chờ duyệt, Đã duyệt, Đã hoàn của đơn; mỗi đề nghị tính một lần."""
    from m6_hau_ban_hang.models import DeNghiHoanTien
    qs = DeNghiHoanTien.objects.filter(don_hang=don, trang_thai__in=DeNghiHoanTien.CON_HIEU_LUC)
    if tru_yeu_cau is not None:
        qs = qs.exclude(yeu_cau_huy_tra=tru_yeu_cau)
    if chi_yeu_cau is not None:
        qs = qs.filter(yeu_cau_huy_tra=chi_yeu_cau)
    return qs.aggregate(s=Sum('so_tien'))['s'] or Decimal(0)


def anhSanPham(sp):
    if not sp.duong_dan_anh:
        return []
    thu_muc = Path(settings.MEDIA_ROOT) / sp.duong_dan_anh
    if not thu_muc.is_dir():
        return []
    return [settings.MEDIA_URL + p.relative_to(Path(settings.MEDIA_ROOT)).as_posix()
            for p in sorted(thu_muc.iterdir()) if p.is_file() and p.suffix.lower() in {'.jpg', '.png', '.webp'}]


def tinhTrangHang(kha_dung, moq):
    # UC05 b3, Q7: không hiện số tồn; "sắp hết" khi dưới ngưỡng (mặc định MOQ của sản phẩm).
    nguong = settings.BANSI['NGUONG_SAP_HET'] or moq or 0
    if kha_dung <= 0:
        return 'HET', 'Hết hàng'
    if kha_dung < nguong:
        return 'SAP_HET', 'Sắp hết'
    return 'CON', 'Còn hàng'


def khoaTon(cac_bien_the_id):
    # Bảng 5.13 / docs/05 5.3: khóa ton_kho theo bien_the_id TĂNG DẦN, ép truy vấn chạy ngay.
    return {t.bien_the_id: t for t in TonKho.objects.select_for_update().filter(
        bien_the_id__in=cac_bien_the_id).order_by('bien_the_id')}


def giaiPhongGiuHangCuaDon(don):
    # Hình 3.6: DANG_GIU → DA_GIAI_PHONG, tonDaGiu −= soLuong; khóa tồn theo thứ tự SKU.
    cac_giu = list(GiuHang.objects.select_for_update().filter(don_hang=don, trang_thai='DANG_GIU').order_by('bien_the_id'))
    ton = khoaTon([g.bien_the_id for g in cac_giu])
    for giu in cac_giu:
        ton[giu.bien_the_id].giaiPhong(giu.so_luong)
        giu.giaiPhong()
    return cac_giu


@dataclass
class DonNhap:
    """Đơn nháp UC07 b2 (Hình 3.3 tt 8): chưa ghi CSDL; lớp biên giữ trong phiên giữa hai bước."""
    khach_id: int
    ten_nguoi_nhan: str
    sdt_nhan: str
    dia_chi_nhan: str
    hinh_thuc_tt: str
    cac_dong: list = field(default_factory=list)  # [[bien_the_id, so_luong]]
    tien_hang: str = '0'
    ma_hang: str = ''
    ten_hang: str = ''
    ty_le_chiet_khau: str = '0'
    so_ngay_no: int = 0
    tien_chiet_khau: str = '0'
    phi_van_chuyen: str = '0'
    tong_thanh_toan: str = '0'
    nhom: list = field(default_factory=list)  # hiển thị: theo sản phẩm

    def sangPhien(self):
        return asdict(self)

    @classmethod
    def tuPhien(cls, du_lieu):
        return cls(**du_lieu) if du_lieu else None

    @property
    def tong(self):
        return Decimal(self.tong_thanh_toan)


# ================================================================ BanHangCtrl
class BanHangCtrl:
    """UC04, UC05, UC06, UC09 – lớp điều khiển bổ sung (docs/07 7.2)."""

    def __init__(self, nguoi_dung):
        self.nguoi_dung = nguoi_dung

    def _khach(self):
        # UC04–UC09 tiên quyết: khách đã đăng nhập; kiểm ở Ctrl, độc lập mixin.
        if vai_tro_cua(self.nguoi_dung) != 'KHACH_HANG':
            raise PermissionDenied
        return KhachHang.objects.select_related('hang_khach_hang').get(pk=self.nguoi_dung.pk)

    # ---------------------------------------------------- UC04
    def timSanPham(self, tu_khoa='', danh_muc_id=None, mau='', kich_thuoc='', gia_tu=None, gia_den=None,
                   sap_xep='ten', trang=1):
        # UC04 b1–4, A1; BR01: chỉ sản phẩm Đang bán có ít nhất một biến thể Đang bán khớp bộ lọc.
        self._khach()
        hom_nay = timezone.localdate()
        bien_the = BienThe.objects.filter(trang_thai='DANG_BAN')
        if mau:
            bien_the = bien_the.filter(mau_sac__iexact=mau)
        if kich_thuoc:
            bien_the = bien_the.filter(kich_thuoc__iexact=kich_thuoc)
        qs = SanPham.objects.filter(trang_thai='DANG_BAN', pk__in=bien_the.values('san_pham_id')).select_related('danh_muc')
        if danh_muc_id:
            qs = qs.filter(danh_muc_id=danh_muc_id)
        if tu_khoa:
            qs = qs.filter(Q(ten_san_pham__icontains=tu_khoa) | Q(ma_san_pham__icontains=tu_khoa)
                           | Q(mo_ta__icontains=tu_khoa))
        the = []
        for sp in qs:
            bac = sp.layBacGiaHieuLuc(hom_nay)
            if not bac:  # UC25 ghi chú: chưa có bảng giá hiệu lực thì chưa bán
                continue
            gia_thap = min(b.don_gia for b in bac)
            if gia_tu is not None and gia_thap < gia_tu:
                continue
            if gia_den is not None and gia_thap > gia_den:
                continue
            anh = anhSanPham(sp)
            the.append({'san_pham': sp, 'moq': bac[0].so_luong_tu, 'gia_thap_nhat': gia_thap,
                        'anh': anh[0] if anh else None})
        khoa_sap_xep = {
            'ten': (lambda t: t['san_pham'].ten_san_pham.lower(), False),
            'gia_tang': (lambda t: t['gia_thap_nhat'], False),
            'gia_giam': (lambda t: t['gia_thap_nhat'], True),
            'moi': (lambda t: t['san_pham'].pk, True),
        }.get(sap_xep, (lambda t: t['san_pham'].ten_san_pham.lower(), False))
        the.sort(key=khoa_sap_xep[0], reverse=khoa_sap_xep[1])
        trang_kq = Paginator(the, 12).get_page(trang)
        dang_ban = BienThe.objects.filter(trang_thai='DANG_BAN', san_pham__trang_thai='DANG_BAN')
        return {
            'trang': trang_kq,
            'so_ket_qua': len(the),
            'cac_danh_muc': list(DanhMuc.objects.filter(trang_thai='DANG_DUNG').order_by('ten_danh_muc')),
            'cac_mau': sorted(set(dang_ban.values_list('mau_sac', flat=True))),
            'cac_kich_thuoc': sorted(set(dang_ban.values_list('kich_thuoc', flat=True))),
        }

    # ---------------------------------------------------- UC05
    def xemChiTiet(self, san_pham_id, so_luong_nhap=None):
        # UC05 b1–4, A1; BR02, BR03, BR07.
        khach = self._khach()
        hom_nay = timezone.localdate()
        sp = SanPham.objects.select_related('danh_muc').get(pk=san_pham_id)
        bac = sp.layBacGiaHieuLuc(hom_nay)
        bien_the = list(BienThe.objects.filter(san_pham=sp, trang_thai='DANG_BAN').order_by('pk'))
        if sp.trang_thai != 'DANG_BAN' or not bac or not bien_the:
            raise LoiNghiepVu(f'Sản phẩm {sp.ten_san_pham} đã ngừng bán.')  # UC05 A1
        hang, cs = khach.layHangVaChinhSach(hom_nay)
        ty_le = cs.ty_le_chiet_khau if cs else Decimal(0)
        moq = bac[0].so_luong_tu
        ton = {t.bien_the_id: t for t in TonKho.objects.filter(bien_the__in=bien_the)}
        cac_mau, cac_size = [], []
        for bt in bien_the:
            if bt.mau_sac not in cac_mau:
                cac_mau.append(bt.mau_sac)
            if bt.kich_thuoc not in cac_size:
                cac_size.append(bt.kich_thuoc)
        so_luong_nhap = so_luong_nhap or {}
        o = {(bt.mau_sac, bt.kich_thuoc): bt for bt in bien_the}
        luoi = []
        for mau in cac_mau:
            hang_o = []
            for size in cac_size:
                bt = o.get((mau, size))
                if bt is None:
                    hang_o.append(None)
                    continue
                t = ton.get(bt.pk)
                ma, nhan = tinhTrangHang(t.tonKhaDung() if t else 0, moq)
                hang_o.append({'bien_the': bt, 'tinh_trang': ma, 'nhan': nhan,
                               'so_luong': so_luong_nhap.get(bt.pk, 0)})
            luoi.append({'mau': mau, 'cac_o': hang_o})
        tong = sum(v for v in so_luong_nhap.values() if v > 0)
        dat_moq = sp.datMOQ(tong, hom_nay) if tong else False
        don_gia_ap_dung = sp.layDonGia(tong, hom_nay) if dat_moq else None
        cac_bac = [{'bac': b, 'gia_sau_ck': lamTron(b.don_gia * (Decimal(100) - ty_le) / Decimal(100)),
                    'dang_ap_dung': dat_moq and b.so_luong_tu <= tong and (b.so_luong_den is None or tong <= b.so_luong_den)}
                   for b in bac]
        return {'san_pham': sp, 'moq': moq, 'cac_bac': cac_bac, 'hang': hang, 'ty_le_chiet_khau': ty_le,
                'cac_size': cac_size, 'luoi': luoi, 'anh': anhSanPham(sp), 'tong': tong,
                'dat_moq': dat_moq, 'con_thieu': max(moq - tong, 0), 'don_gia_ap_dung': don_gia_ap_dung}

    # ---------------------------------------------------- UC06
    def _gio(self, khach, khoa=False):
        gio, _ = GioHang.objects.get_or_create(khach_hang=khach)
        if khoa:
            gio = GioHang.objects.select_for_update().get(pk=gio.pk)
        return gio

    def layGioHang(self):
        # UC06 b3: nhóm theo sản phẩm, tổng mỗi sản phẩm so với MOQ, bậc giá tạm tính (BR02).
        khach = self._khach()
        with transaction.atomic():
            gio = self._gio(khach)
        hom_nay = timezone.localdate()
        nhom = {}
        for dong in gio.layDong():
            sp = dong.bien_the.san_pham
            nhom.setdefault(sp.pk, {'san_pham': sp, 'cac_dong': []})['cac_dong'].append({
                'dong': dong, 'bien_the': dong.bien_the,
                # UC06 A3: biến thể/sản phẩm đã ngừng bán được đánh dấu, phải xóa trước khi đặt.
                'ngung_ban': dong.bien_the.trang_thai != 'DANG_BAN' or sp.trang_thai != 'DANG_BAN'})
        cac_nhom, tam_tinh, co_the_dat = [], Decimal(0), bool(nhom)
        for item in nhom.values():
            sp = item['san_pham']
            tong = sum(d['dong'].so_luong for d in item['cac_dong'])
            bac = sp.layBacGiaHieuLuc(hom_nay)
            moq = bac[0].so_luong_tu if bac else None
            dat = bool(bac) and tong >= moq
            don_gia = sp.layDonGia(tong, hom_nay) if dat else None
            ngung = any(d['ngung_ban'] for d in item['cac_dong']) or not bac
            item.update(tong=tong, moq=moq, dat_moq=dat, con_thieu=(moq - tong) if moq and not dat else 0,
                        don_gia=don_gia, thanh_tien=(don_gia * tong) if don_gia else None, ngung_ban=ngung)
            tam_tinh += item['thanh_tien'] or 0
            co_the_dat = co_the_dat and dat and not ngung
            cac_nhom.append(item)
        return {'gio': gio, 'cac_nhom': cac_nhom, 'tam_tinh': tam_tinh, 'co_the_dat': co_the_dat,
                'so_dong': sum(len(n['cac_dong']) for n in cac_nhom)}

    def themVaoGio(self, cac_so_luong):
        # UC06 b1–2, A1; BR01. Không giữ hàng: ton_da_giu không đổi.
        khach = self._khach()
        loi, hop_le = {}, []
        for bien_the_id, gia_tri in cac_so_luong.items():
            text = str(gia_tri).strip()
            if text in ('', '0'):
                continue
            if not text.isdigit() or int(text) <= 0:
                loi[bien_the_id] = ['Số lượng phải là số nguyên dương.']
                continue
            hop_le.append((bien_the_id, int(text)))
        if loi:
            raise LoiDuLieu(loi)
        if not hop_le:
            raise LoiDuLieu({'__all__': ['Hãy nhập số lượng cho ít nhất một biến thể.']})
        with transaction.atomic():
            gio = self._gio(khach, khoa=True)
            for bien_the_id, so_luong in hop_le:
                bt = BienThe.objects.select_related('san_pham').get(pk=bien_the_id)
                if bt.trang_thai != 'DANG_BAN' or bt.san_pham.trang_thai != 'DANG_BAN':
                    raise LoiDuLieu({bien_the_id: [f'{bt.sku} đã ngừng bán.']})
                gio.themDong(bt, so_luong)
        return len(hop_le)

    def suaGio(self, bien_the_id, so_luong):
        # UC06 b4, A1: sửa số lượng; giỏ giữ nguyên nếu lỗi.
        khach = self._khach()
        text = str(so_luong).strip()
        if not text.isdigit() or int(text) <= 0:
            raise LoiDuLieu({bien_the_id: ['Số lượng phải là số nguyên dương.']})
        with transaction.atomic():
            gio = self._gio(khach, khoa=True)
            dong = gio.ref_dong_gio_hang_gio_hang.select_for_update().get(bien_the_id=bien_the_id)
            dong.so_luong = int(text)
            dong.save(update_fields=['so_luong'])
            gio.save(update_fields=['updated_at'])

    def xoaKhoiGio(self, bien_the_id):
        khach = self._khach()
        with transaction.atomic():
            gio = self._gio(khach, khoa=True)
            gio.xoaDong(BienThe.objects.get(pk=bien_the_id))

    # ---------------------------------------------------- UC09
    def layDonCuaKhach(self, trang_thai=None):
        # UC09 b1: chỉ đơn của khách đăng nhập (khách lấy từ phiên), mới nhất trước, lọc theo trạng thái.
        khach = self._khach()
        qs = DonHang.objects.filter(khach_hang=khach).order_by('-created_at', '-pk')
        if trang_thai:
            qs = qs.filter(trang_thai=trang_thai)
        return list(qs)

    def xemChiTietDon(self, ma_don):
        # UC09 b2–4, A1 (TC27): đơn của khách khác → từ chối và ghi nhật ký.
        khach = self._khach()
        don = DonHang.objects.get(ma_don=ma_don)
        if don.khach_hang_id != khach.pk:
            nhat_ky.warning('UC09 A1 từ chối truy cập: nguoi_dung_id=%s mở đơn %s của khach_hang_id=%s',
                            khach.pk, don.ma_don, don.khach_hang_id)
            raise PermissionDenied
        from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
        from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
        bay_gio = timezone.now()
        da_thu = daThuTraTruoc(don)
        con_phai_thu = max(don.tong_thanh_toan - da_thu, Decimal(0)) if don.hinh_thuc_tt == 'TRA_TRUOC' else None
        con_giu = None
        if don.trang_thai == 'CHO_THANH_TOAN' and don.han_giu_hang:
            con_giu = max(don.han_giu_hang - bay_gio, timedelta(0))
        co_the_thanh_toan = (don.hinh_thuc_tt == 'TRA_TRUOC' and con_phai_thu and con_phai_thu > 0
                             and don.trang_thai in ('CHO_THANH_TOAN', 'CHO_XU_LY_NGOAI_LE'))
        return {
            'don': don,
            'cac_dong': list(ChiTietDonHang.objects.filter(don_hang=don).select_related(
                'bien_the', 'bien_the__san_pham').order_by('bien_the_id')),
            'lich_su': list(LichSuTrangThaiDon.objects.filter(don_hang=don).order_by('thoi_diem', 'pk')),
            'van_don': VanDon.objects.filter(don_hang=don).first(),
            'cac_yeu_cau': list(don.ref_yeu_cau_huy_tra_don_hang.order_by('-created_at')),
            'cac_giao_dich': list(GiaoDichThanhToan.objects.filter(don_hang=don).order_by('-thoi_diem')),
            'da_thu': da_thu, 'con_phai_thu': con_phai_thu, 'con_giu': con_giu,
            'co_the_thanh_toan': bool(co_the_thanh_toan),
            'loai_yeu_cau': HauBanHangCtrl.loaiHopLe(don, bay_gio),
        }


# ================================================================ DatHangCtrl
class DatHangCtrl:
    """UC07 (Hình 3.3) và UC12. Tên phương thức theo thông điệp tuần tự hoặc docs/07 7.3."""

    def __init__(self, nguoi_dung=None):
        self.nguoi_dung = nguoi_dung

    def _khach(self):
        if vai_tro_cua(self.nguoi_dung) != 'KHACH_HANG':
            raise PermissionDenied
        return KhachHang.objects.select_related('hang_khach_hang').get(pk=self.nguoi_dung.pk)

    def _nhanVienBanHang(self):
        if vai_tro_cua(self.nguoi_dung) != 'BAN_HANG':
            raise PermissionDenied
        return self.nguoi_dung.nhan_vien

    # ---------------------------------------------------- UC07 b1 (tt 2–5)
    def moFormDatHang(self, khachId=None):
        khach = self._khach()  # khachId lấy từ phiên, không tin dữ liệu trình duyệt (docs/05 5.4)
        hang, cs = khach.layHangVaChinhSach()
        han_muc = cs.han_muc if cs else Decimal(0)
        du_no, cam_ket = khach.tinhDuNo(), khach.tinhCamKet()
        return {'thong_tin_nhan': khach.layThongTinNhanHang(), 'hang': hang, 'chinh_sach': cs,
                'mua_chiu_duoc': han_muc > 0,  # UC07 b1: "Mua chịu" chỉ hiện khi hạn mức > 0
                'han_muc': han_muc, 'du_no': du_no, 'cam_ket': cam_ket,
                'con_kha_dung': han_muc - du_no - cam_ket, 'co_no_qua_han': khach.coNoQuaHan(),
                'phi_van_chuyen': settings.BANSI['PHI_VAN_CHUYEN'],
                'thoi_han_giu_gio': int(settings.BANSI['THOI_HAN_GIU_HANG'].total_seconds() // 3600)}

    # ---------------------------------------------------- UC07 b2–4 (tt 8–21)
    @staticmethod
    def _tinhDonNhap(khach, cac_dong, thong_tin_nhan, hinh_thuc_tt):
        # UC07 b3 (tt 9–14, loop): gộp theo sản phẩm, kiểm Đang bán, MOQ, lấy giá bậc theo tổng (BR02).
        hom_nay = timezone.localdate()
        bien_the = {bt.pk: bt for bt in BienThe.objects.select_related('san_pham').filter(
            pk__in=[bt_id for bt_id, _ in cac_dong])}
        theo_sp = {}
        for bt_id, so_luong in cac_dong:
            bt = bien_the[bt_id]
            theo_sp.setdefault(bt.san_pham_id, {'san_pham': bt.san_pham, 'cac_dong': []})['cac_dong'].append((bt, so_luong))
        loi, nhom, tien_hang = [], [], Decimal(0)
        for item in sorted(theo_sp.values(), key=lambda i: i['san_pham'].ma_san_pham):
            sp = item['san_pham']
            tong = sum(sl for _, sl in item['cac_dong'])
            ngung = sp.trang_thai != 'DANG_BAN' or any(bt.trang_thai != 'DANG_BAN' for bt, _ in item['cac_dong'])
            bac = sp.layBacGiaHieuLuc(hom_nay)
            if ngung or not bac:
                loi.append((sp.ten_san_pham, None))
                continue
            if not sp.datMOQ(tong, hom_nay):
                loi.append((sp.ten_san_pham, bac[0].so_luong_tu - tong))
                continue
            don_gia = sp.layDonGia(tong, hom_nay)
            thanh_tien = don_gia * tong
            tien_hang += thanh_tien
            nhom.append({'ma_san_pham': sp.ma_san_pham, 'ten_san_pham': sp.ten_san_pham, 'tong': tong,
                         'moq': bac[0].so_luong_tu, 'don_gia': str(don_gia), 'thanh_tien': str(thanh_tien),
                         'cac_dong': [[bt.sku, f'{bt.mau_sac} / {bt.kich_thuoc}', sl] for bt, sl in item['cac_dong']]})
        if loi:
            raise LoiMOQ(loi)  # UC07 A1, tt 15–16
        # UC07 b4 (tt 17–19), BR03: giá bậc trước rồi chiết khấu hạng; không chiết khấu phí vận chuyển.
        hang, cs = khach.layHangVaChinhSach(hom_nay)
        ty_le = cs.ty_le_chiet_khau if cs else Decimal(0)
        tien_ck = lamTron(tien_hang * ty_le / Decimal(100))
        phi = settings.BANSI['PHI_VAN_CHUYEN']
        return DonNhap(
            khach_id=khach.pk, ten_nguoi_nhan=thong_tin_nhan['ten_nguoi_nhan'],
            sdt_nhan=thong_tin_nhan['sdt_nhan'], dia_chi_nhan=thong_tin_nhan['dia_chi_nhan'],
            hinh_thuc_tt=hinh_thuc_tt, cac_dong=[[bt_id, sl] for bt_id, sl in cac_dong],
            tien_hang=str(tien_hang), ma_hang=hang.ma_hang, ten_hang=hang.ten_hang,
            ty_le_chiet_khau=str(ty_le), so_ngay_no=cs.so_ngay_no if cs else 0,
            tien_chiet_khau=str(tien_ck), phi_van_chuyen=str(phi),
            tong_thanh_toan=str(tien_hang - tien_ck + phi), nhom=nhom)

    def lapDonNhap(self, khachId, thongTinNhan, hinhThucTT):
        # Hình 3.3 tt 8: lập đơn nháp, CHƯA mở giao dịch, chưa giữ hàng.
        khach = self._khach()
        thieu = {k: ['Bắt buộc nhập.'] for k in ('ten_nguoi_nhan', 'sdt_nhan', 'dia_chi_nhan')
                 if not (thongTinNhan.get(k) or '').strip()}
        if thieu:
            raise LoiDuLieu(thieu)
        if hinhThucTT not in ('TRA_TRUOC', 'MUA_CHIU'):
            raise LoiDuLieu({'hinh_thuc_tt': ['Chọn hình thức thanh toán.']})
        _, cs = khach.layHangVaChinhSach()
        if hinhThucTT == 'MUA_CHIU' and not (cs and cs.han_muc > 0):
            # BR05: hạng có hạn mức 0 chỉ trả trước (lựa chọn đã ẩn ở b1, kiểm lại ở đây).
            raise LoiDuLieu({'hinh_thuc_tt': ['Hạng của bạn chỉ được trả trước.']})
        gio = GioHang.objects.filter(khach_hang=khach).first()
        dong = gio.layDong() if gio else []
        if not dong:
            raise LoiNghiepVu('Giỏ hàng trống.')
        return self._tinhDonNhap(khach, [(d.bien_the_id, d.so_luong) for d in dong],
                                 {k: thongTinNhan[k].strip() for k in ('ten_nguoi_nhan', 'sdt_nhan', 'dia_chi_nhan')},
                                 hinhThucTT)

    # ---------------------------------------------------- UC07 b6–10 (tt 23–40)
    def xacNhanDat(self, donNhap):
        khach_phien = self._khach()
        if donNhap is None or donNhap.khach_id != khach_phien.pk:
            raise PermissionDenied
        with transaction.atomic():  # khung critical tt 24–40: MỘT giao dịch dữ liệu
            # tt 23a–23b: kiểm tra lại Đang bán, đơn giá, chính sách hiện hành (có thể ném LoiMOQ).
            moi = self._tinhDonNhap(khach_phien, [tuple(d) for d in donNhap.cac_dong],
                                    {'ten_nguoi_nhan': donNhap.ten_nguoi_nhan, 'sdt_nhan': donNhap.sdt_nhan,
                                     'dia_chi_nhan': donNhap.dia_chi_nhan}, donNhap.hinh_thuc_tt)
            if moi.tong != donNhap.tong:
                raise LoiTongThayDoi(moi)
            if moi.hinh_thuc_tt == 'MUA_CHIU':
                # tt 24: khóa hồ sơ tín dụng → đơn mua chịu đồng thời của cùng khách xử lý tuần tự (TC07).
                khach = KhachHang.objects.select_for_update().get(pk=khach_phien.pk)
                # tt 25–26, BR05/BR06: không nợ quá hạn và dư nợ + cam kết + tổng ≤ hạn mức hiện hành.
                _, cs = khach.layHangVaChinhSach()
                han_muc = cs.han_muc if cs else Decimal(0)
                con_lai = han_muc - khach.tinhDuNo() - khach.tinhCamKet()
                if khach.coNoQuaHan():
                    raise LoiHanMuc('Bạn đang có khoản nợ quá hạn nên không thể mua chịu.', con_lai)  # A2, TC05
                if moi.tong > con_lai:
                    raise LoiHanMuc('Tổng thanh toán vượt hạn mức còn khả dụng.', con_lai)  # A2, tt 27–28
            # tt 29–30 (loop): khóa ton_kho theo bien_the_id tăng dần, kiểm khả dụng cho TOÀN BỘ đơn.
            can = {}
            for bt_id, sl in moi.cac_dong:
                can[bt_id] = can.get(bt_id, 0) + sl
            ton = khoaTon(sorted(can))
            thieu = [(BienThe.objects.get(pk=bt_id).sku, ton[bt_id].tonKhaDung() if bt_id in ton else 0, sl)
                     for bt_id, sl in sorted(can.items())
                     if bt_id not in ton or ton[bt_id].tonKhaDung() < sl]
            if thieu:
                raise LoiThieuTon(thieu)  # A3, tt 31–32: hoàn tác toàn bộ (BR07)
            bay_gio = timezone.now()
            tra_truoc = moi.hinh_thuc_tt == 'TRA_TRUOC'
            het_han = bay_gio + settings.BANSI['THOI_HAN_GIU_HANG'] if tra_truoc else None
            trang_thai = 'CHO_THANH_TOAN' if tra_truoc else 'SAN_SANG_XUAT'
            # tt 33: tạo đơn kèm bản chụp đơn giá, hạng, tỷ lệ chiết khấu, thời hạn nợ (BR03, TC08).
            don = DonHang.objects.create(
                ma_don=capMa(DonHang, 'ma_don', 'DH'), khach_hang_id=khach_phien.pk,
                hinh_thuc_tt=moi.hinh_thuc_tt, trang_thai=trang_thai, trang_thai_tt='CHUA_THU',
                ten_nguoi_nhan=moi.ten_nguoi_nhan, sdt_nhan=moi.sdt_nhan, dia_chi_nhan=moi.dia_chi_nhan,
                ma_hang_ap_dung=moi.ma_hang, ty_le_chiet_khau=Decimal(moi.ty_le_chiet_khau),
                so_ngay_no=moi.so_ngay_no, tien_hang=Decimal(moi.tien_hang),
                tien_chiet_khau=Decimal(moi.tien_chiet_khau), phi_van_chuyen=Decimal(moi.phi_van_chuyen),
                tong_thanh_toan=moi.tong, han_giu_hang=het_han, so_lan_giu_lai=0)
            don_gia = {}
            for nhom in moi.nhom:
                for sku, _, _ in nhom['cac_dong']:
                    don_gia[sku] = Decimal(nhom['don_gia'])
            for bt_id, sl in sorted(can.items()):
                bt = BienThe.objects.get(pk=bt_id)
                # tt 33a: chi tiết đơn với đơn giá bậc đã chụp.
                ChiTietDonHang.objects.create(don_hang=don, bien_the=bt, so_luong=sl,
                                              don_gia_si=don_gia[bt.sku], thanh_tien=don_gia[bt.sku] * sl)
                # tt 34–35: GiuHang cho từng SKU, tăng tồn đã giữ.
                GiuHang.objects.create(don_hang=don, bien_the=bt, so_luong=sl, trang_thai='DANG_GIU',
                                       het_han_luc=het_han)
                if not ton[bt_id].giu(sl):
                    raise LoiThieuTon([(bt.sku, ton[bt_id].tonKhaDung(), sl)])
            # tt 33b, 36–37: trạng thái ban đầu và lịch sử. Mua chịu: cam kết tăng vì là thuộc tính dẫn xuất.
            don.chuyenTrangThai(trang_thai, 'UC07: tạo đơn, giữ toàn bộ hàng', self.nguoi_dung, cu=None)
        # tt 38 commit xong; tt 39 xóa giỏ hàng.
        gio = GioHang.objects.filter(khach_hang_id=khach_phien.pk).first()
        if gio:
            gio.xoaHet()
        nhat_ky.info('UC07 đặt hàng: khach_hang_id=%s ma_don=%s trang_thai=%s', khach_phien.pk, don.ma_don, trang_thai)
        return don  # tt 40: maDon, trangThai

    def xacNhanChuyenTraTruoc(self, donNhap):
        # Hình 3.3 tt 43, UC07 A2: khách đồng ý → lặp lại khối giao dịch với TRA_TRUOC.
        donNhap.hinh_thuc_tt = 'TRA_TRUOC'
        return self.xacNhanDat(donNhap)

    # ================================================================ UC12
    @staticmethod
    def thoiHanXuLyConLai(don, luc=None):
        if don.ngay_vao_ngoai_le is None:
            return None
        return don.ngay_vao_ngoai_le + settings.BANSI['THOI_HAN_NGOAI_LE'] - (luc or timezone.now())

    @staticmethod
    def _tonTheoSku(don):
        # UC12 b2 (bao hàm UC29): tồn khả dụng hiện tại từng SKU; lượng đang giữ hợp lệ cho chính đơn được tính là đủ.
        dong = list(ChiTietDonHang.objects.filter(don_hang=don).select_related('bien_the').order_by('bien_the_id'))
        ton = {t.bien_the_id: t for t in TonKho.objects.filter(bien_the_id__in=[d.bien_the_id for d in dong])}
        giu = {g.bien_the_id: g for g in GiuHang.objects.filter(don_hang=don, trang_thai='DANG_GIU')}
        kq = []
        for d in dong:
            kha_dung = ton[d.bien_the_id].tonKhaDung() if d.bien_the_id in ton else 0
            dang_giu = giu[d.bien_the_id].so_luong if d.bien_the_id in giu else 0
            thieu = max(d.so_luong - dang_giu - kha_dung, 0)
            kq.append({'dong': d, 'kha_dung': kha_dung, 'dang_giu': dang_giu, 'thieu': thieu})
        return kq

    def layDonNgoaiLe(self):
        # UC12 kích hoạt: danh sách Đơn ngoại lệ sắp theo thời hạn xử lý còn lại; NB-01 Hình 6.6.
        self._nhanVienBanHang()
        from m6_hau_ban_hang.models import YeuCauHuyTra
        bay_gio = timezone.now()
        cac_don = list(DonHang.objects.filter(trang_thai='CHO_XU_LY_NGOAI_LE').select_related('khach_hang'))
        dong = []
        for don in cac_don:
            ton = self._tonTheoSku(don)
            con_lai = self.thoiHanXuLyConLai(don, bay_gio)
            dong.append({'don': don, 'da_thu': tongThuCuaDon(don), 'con_lai': con_lai,
                         'qua_thoi_han': con_lai is not None and con_lai.total_seconds() <= 0,
                         'thieu': [t for t in ton if t['thieu'] > 0]})
        dong.sort(key=lambda r: (r['con_lai'] is None, r['con_lai'].total_seconds() if r['con_lai'] is not None else 0))
        dem = {ma: sum(1 for d in cac_don if d.ly_do_ngoai_le == ma)
               for ma in ('QUA_HAN_GIU', 'THIEU_HANG_KHI_XUAT', 'DA_TT_THIEU_HANG')}
        return {'cac_dong': dong, 'dem': dem,
                'yeu_cau_cho_duyet': YeuCauHuyTra.objects.filter(trang_thai='CHO_DUYET').count(),
                'tien_cho_hoan': self.layTienChoHoan(), 'du_lieu_tai': bay_gio}

    def xemDonNgoaiLe(self, ma_don):
        # UC12 b2; Q2: cũng là nơi lập đề nghị hoàn cho đơn đã hủy (Tiền chờ hoàn).
        self._nhanVienBanHang()
        don = DonHang.objects.select_related('khach_hang').get(ma_don=ma_don)
        if don.trang_thai not in ('CHO_XU_LY_NGOAI_LE', 'DA_HUY'):
            raise LoiNghiepVu(f'Đơn {don.ma_don} không ở hàng đợi ngoại lệ.')
        from m6_hau_ban_hang.models import DeNghiHoanTien
        tong_thu = tongThuCuaDon(don)
        return {'don': don, 'ton': self._tonTheoSku(don), 'da_thu': tong_thu,
                'con_lai': self.thoiHanXuLyConLai(don),
                'lich_su': list(LichSuTrangThaiDon.objects.filter(don_hang=don).order_by('thoi_diem', 'pk')),
                'cac_de_nghi': list(DeNghiHoanTien.objects.filter(don_hang=don).order_by('-created_at')),
                'co_the_de_nghi': max(tong_thu - tongDeNghiConHieuLuc(don), Decimal(0)) if don.trang_thai == 'DA_HUY' else Decimal(0),
                'co_the_giu_lai': don.trang_thai == 'CHO_XU_LY_NGOAI_LE' and not (
                    don.hinh_thuc_tt == 'TRA_TRUOC' and don.trang_thai_tt != 'DA_THU_DU' and don.so_lan_giu_lai >= 1)}

    def _giuDuHang(self, don, het_han_luc):
        """UC12 b4 / Bảng 4.37 dòng 3: giữ nguyên phân bổ DANG_GIU hợp lệ và đủ; SKU thiếu thì
        giải phóng bản ghi cũ, kiểm tồn, tạo GiuHang MỚI. Thiếu bất kỳ SKU nào → LoiThieuTon (caller hoàn tác)."""
        bay_gio = timezone.now()
        dong = list(ChiTietDonHang.objects.filter(don_hang=don).select_related('bien_the').order_by('bien_the_id'))
        hien_hanh = {g.bien_the_id: g for g in GiuHang.objects.select_for_update().filter(
            don_hang=don, trang_thai='DANG_GIU').order_by('bien_the_id')}
        ton = khoaTon([d.bien_the_id for d in dong])
        thieu = []
        for d in dong:
            giu = hien_hanh.get(d.bien_the_id)
            if giu and giu.so_luong == d.so_luong and giu.kiemTraConHieuLuc(bay_gio):
                continue  # phân bổ còn hợp lệ, đủ số lượng: giữ nguyên
            t = ton.get(d.bien_the_id)
            if giu:  # phân bổ thiếu hoặc hết hạn: giải phóng bản ghi cũ, không kích hoạt lại
                t.giaiPhong(giu.so_luong)
                giu.giaiPhong()
            if t is None or not t.giu(d.so_luong):
                thieu.append((d.bien_the.sku, t.tonKhaDung() if t else 0, d.so_luong))
                continue
            GiuHang.objects.create(don_hang=don, bien_the=d.bien_the, so_luong=d.so_luong,
                                   trang_thai='DANG_GIU', het_han_luc=het_han_luc)
        if thieu:
            raise LoiThieuTon(thieu)
        for giu in GiuHang.objects.filter(don_hang=don, trang_thai='DANG_GIU'):
            if giu.het_han_luc != het_han_luc:
                giu.het_han_luc = het_han_luc
                giu.save(update_fields=['het_han_luc'])

    def giuLaiHang(self, ma_don):
        # UC12 b3–4, A2, A3; BR08.
        nv = self._nhanVienBanHang()
        with transaction.atomic():
            don = DonHang.objects.select_for_update().get(ma_don=ma_don)
            if don.trang_thai != 'CHO_XU_LY_NGOAI_LE':
                raise LoiNghiepVu('Đơn không còn ở trạng thái Chờ xử lý ngoại lệ.')
            if don.hinh_thuc_tt == 'MUA_CHIU' and don.khach_hang.coNoQuaHan():
                # A2: không đổi hình thức thanh toán; NV hủy theo b5, khách đặt đơn trả trước mới.
                raise LoiNghiepVu('Khách đang có nợ quá hạn: không giữ lại đơn mua chịu, hãy hủy đơn.')
            da_thu_du = don.hinh_thuc_tt == 'MUA_CHIU' or don.trang_thai_tt == 'DA_THU_DU'
            if not da_thu_du and don.so_lan_giu_lai >= 1:
                raise LoiNghiepVu('Đơn chưa thanh toán đã được giữ lại một lần: chỉ có thể hủy '
                                  'hoặc chờ khách thanh toán (UC12 A3).')
            het_han = None if da_thu_du else timezone.now() + settings.BANSI['THOI_HAN_GIU_HANG']
            self._giuDuHang(don, het_han)  # thiếu → LoiThieuTon, hoàn tác (A1)
            don.ly_do_ngoai_le = None
            don.ngay_vao_ngoai_le = None  # dừng hẳn thời hạn 72 giờ của đợt cũ
            don.han_giu_hang = het_han
            if not da_thu_du:
                don.so_lan_giu_lai = 1
            don.save(update_fields=['ly_do_ngoai_le', 'ngay_vao_ngoai_le', 'han_giu_hang', 'so_lan_giu_lai'])
            moi = 'SAN_SANG_XUAT' if da_thu_du else 'CHO_THANH_TOAN'
            don.chuyenTrangThai(moi, 'UC12 b4: NV giữ lại hàng', nv)  # b6: lưu lịch sử, người xử lý
        nhat_ky.info('UC12 giữ lại: nhan_vien_id=%s ma_don=%s -> %s', nv.pk, ma_don, moi)
        return don

    def henKiemTraLai(self, ma_don, ngay_hen, ghi_chu=''):
        # UC12 A1, Q6: ghi ngày hẹn vào lich_su_trang_thai_don.ly_do, không đổi trạng thái.
        nv = self._nhanVienBanHang()
        with transaction.atomic():
            don = DonHang.objects.select_for_update().get(ma_don=ma_don)
            if don.trang_thai != 'CHO_XU_LY_NGOAI_LE':
                raise LoiNghiepVu('Đơn không còn ở trạng thái Chờ xử lý ngoại lệ.')
            if ngay_hen < timezone.localdate():
                raise LoiDuLieu({'ngay_hen': ['Ngày hẹn không được trước hôm nay.']})
            if don.ngay_vao_ngoai_le is not None:
                han = timezone.localtime(don.ngay_vao_ngoai_le + settings.BANSI['THOI_HAN_NGOAI_LE']).date()
                if ngay_hen > han:
                    raise LoiDuLieu({'ngay_hen': [f'Ngày hẹn phải trong thời hạn xử lý (đến {han:%d/%m/%Y}).']})
            don.ghiGhiChuNgoaiLe(f'UC12 A1: hẹn kiểm tra lại ngày {ngay_hen:%d/%m/%Y}. {ghi_chu}'.strip(), nv)

    def huyDonNgoaiLe(self, ma_don, ly_do):
        # UC12 b5: giải phóng toàn bộ hàng giữ và cam kết, đơn → Đã hủy (BR15).
        nv = self._nhanVienBanHang()
        if not (ly_do or '').strip():
            raise LoiDuLieu({'ly_do': ['Nhập lý do hủy.']})
        with transaction.atomic():
            don = DonHang.objects.select_for_update().get(ma_don=ma_don)
            if don.trang_thai != 'CHO_XU_LY_NGOAI_LE':
                raise LoiNghiepVu('Đơn không còn ở trạng thái Chờ xử lý ngoại lệ.')
            giaiPhongGiuHangCuaDon(don)
            don.huy(f'UC12 b5: NV hủy đơn ngoại lệ – {ly_do.strip()}', nv)
            da_thu = tongThuCuaDon(don)
        nhat_ky.info('UC12 hủy: nhan_vien_id=%s ma_don=%s da_thu=%s', nv.pk, ma_don, da_thu)
        return {'don': don, 'da_thu': da_thu}

    def xuLyThuDu(self, don):
        """UC08 b6 / UC12 A4 / UC19 b5 – điểm nối cho ThanhToanCtrl (lát 4.1, 4.2).

        Gọi TRONG giao dịch của ThanhToanCtrl, sau khi đã khóa đơn và cập nhật trang_thai_tt = DA_THU_DU.
        Không kiểm vai trò: đây là bước hệ thống. TC12."""
        if don.trang_thai == 'CHO_THANH_TOAN':
            for giu in GiuHang.objects.select_for_update().filter(don_hang=don, trang_thai='DANG_GIU'):
                giu.boHanGiu()  # Hình 3.6: DANG_GIU → DANG_GIU, hetHanLuc = null (BR08)
            don.han_giu_hang = None
            don.save(update_fields=['han_giu_hang'])
            don.chuyenTrangThai('SAN_SANG_XUAT', 'UC08 b6: thu đủ tổng thanh toán, bỏ hạn giữ hàng')
        elif don.trang_thai == 'CHO_XU_LY_NGOAI_LE':
            try:
                with transaction.atomic():  # điểm lưu: thiếu hàng chỉ hoàn tác phần giữ lại
                    self._giuDuHang(don, None)
            except LoiThieuTon as exc:
                don.capNhatLyDo('DA_TT_THIEU_HANG')
                don.ghiGhiChuNgoaiLe(f'UC12 A4: khách đã thu đủ nhưng thiếu hàng – {exc}', None)
            else:
                don.ly_do_ngoai_le = None
                don.ngay_vao_ngoai_le = None
                don.han_giu_hang = None
                don.save(update_fields=['ly_do_ngoai_le', 'ngay_vao_ngoai_le', 'han_giu_hang'])
                don.chuyenTrangThai('SAN_SANG_XUAT', 'UC12 A4: khách thu đủ, hệ thống tự giữ lại đủ hàng')
        # DA_HUY: không khôi phục đơn, không giữ hàng mới – tiền vào Tiền chờ hoàn (TC13, TC33).
        return don.trang_thai

    # ---------------------------------------------------- Q2: lập đề nghị hoàn trên chi tiết đơn NB-01
    @staticmethod
    def _nguonHoan(don):
        from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
        huy = LichSuTrangThaiDon.objects.filter(don_hang=don, trang_thai_moi='DA_HUY').order_by('-thoi_diem').first()
        if huy and GiaoDichThanhToan.objects.filter(loai='THU', trang_thai='THANH_CONG', thoi_diem__gt=huy.thoi_diem).filter(
                Q(don_hang=don) | Q(khoan_phai_thu__don_hang=don)).exists():
            return 'THU_SAU_HUY'
        if huy and huy.trang_thai_cu == 'GIAO_THAT_BAI':
            return 'GIAO_THAT_BAI'
        if huy and huy.trang_thai_cu == 'CHO_XU_LY_NGOAI_LE':
            return 'NGOAI_LE'
        return 'HUY_DON'

    def lapDeNghiHoanTien(self, ma_don, so_tien):
        # UC12 b5, UC13 A3, UC08 A6, UC19 A4 (Q2); giới hạn Bảng 4.37: Σ đề nghị còn hiệu lực ≤ Σ THU.
        from m6_hau_ban_hang.models import DeNghiHoanTien, YeuCauHuyTra
        nv = self._nhanVienBanHang()
        with transaction.atomic():
            don = DonHang.objects.select_for_update().get(ma_don=ma_don)
            if don.trang_thai != 'DA_HUY':
                raise LoiNghiepVu('Chỉ lập đề nghị hoàn cho đơn đã hủy.')
            con = tongThuCuaDon(don) - tongDeNghiConHieuLuc(don)
            if so_tien is None or so_tien <= 0:
                raise LoiDuLieu({'so_tien': ['Số tiền phải lớn hơn 0.']})
            if so_tien > con:
                raise LoiDuLieu({'so_tien': [f'Vượt phần chưa được đề nghị ({con:,.0f} đ).'.replace(',', '.')]})
            yc = YeuCauHuyTra.objects.filter(don_hang=don, loai='HUY', trang_thai='CHO_HOAN_TIEN').first()
            dn = DeNghiHoanTien.tao(so_tien, 'HUY_DON' if yc else self._nguonHoan(don), nv, don, yc)
        nhat_ky.info('Lập đề nghị hoàn: nhan_vien_id=%s ma_don=%s so_tien=%s', nv.pk, ma_don, so_tien)
        return dn

    def layTienChoHoan(self):
        # BR13, docs/05 5.3: "Tiền chờ hoàn" là truy vấn, không phải bảng – đơn DA_HUY có Σ THU > Σ đề nghị còn hiệu lực.
        kq = []
        for don in DonHang.objects.filter(trang_thai='DA_HUY').select_related('khach_hang').order_by('-pk'):
            thu = tongThuCuaDon(don)
            if thu <= 0:
                continue
            de_nghi = tongDeNghiConHieuLuc(don)
            if thu > de_nghi:
                kq.append({'don': don, 'da_thu': thu, 'da_de_nghi': de_nghi, 'cho_hoan': thu - de_nghi})
        return kq
