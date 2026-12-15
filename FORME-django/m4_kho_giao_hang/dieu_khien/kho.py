"""KhoCtrl: giao dịch kho theo UC15, UC29, UC16, UC17, UC18; lớp biên không ghi ORM."""
import logging
from decimal import ROUND_HALF_UP, Decimal

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, DataError, connection, transaction
from django.db.models import Q
from django.utils import timezone

from apigateway.quyen import vai_tro_cua
from m1_tai_khoan.models import NhanVien
from m2_san_pham_gia_si.models import BienThe
from ..models import TonKho, PhieuNhap, PhieuXuat, ChiTietPhieuNhap, ChiTietPhieuXuat, ChiTietKiemKe


class LoiKho(Exception):
    def __init__(self, thong_bao, dong=None, ngoai_le=False):
        super().__init__(thong_bao)
        self.dong = dong or {}
        self.ngoai_le = ngoai_le  # UC16 A1 đã commit đơn vào Chờ xử lý ngoại lệ.


class KhoCtrl:
    def __init__(self, nguoi_dung):
        self.nguoi_dung = nguoi_dung

    def _nhanVien(self, vai_tro=('KHO',)):
        if vai_tro_cua(self.nguoi_dung) not in vai_tro:
            raise PermissionDenied
        return NhanVien.objects.get(pk=self.nguoi_dung.pk)

    @staticmethod
    def _maPhieu(model, prefix):
        # Khóa kỹ thuật cấp số trong transaction, không thêm bảng/sequence nghiệp vụ.
        with connection.cursor() as cur:
            cur.execute('SELECT pg_advisory_xact_lock(%s)', [315001])
        prefix = f'{prefix}-{timezone.localdate():%y%m}-'
        nums = [int(ma[len(prefix):]) for ma in model.objects.filter(ma_phieu__startswith=prefix)
                .values_list('ma_phieu', flat=True) if ma[len(prefix):].isdigit()]
        return f'{prefix}{max(nums, default=0)+1:04d}'

    @staticmethod
    def _kiemTraLuotDem(ids):
        # BR11: gọi sau khóa TonKho, cùng khóa SKU với thao tác mở lượt đếm ở lát6.1.
        if ChiTietKiemKe.objects.filter(bien_the_id__in=ids, phieu_kiem_ke__trang_thai='NHAP').exists():
            raise LoiKho('SKU đang trong lượt đếm kiểm kê. Chờ chốt số đếm rồi xác nhận lại.')

    def layTrangNhap(self, maPhieu=None):
        self._nhanVien()
        data = {'cac_phieu': list(PhieuNhap.objects.filter(loai='THANH_PHAM').order_by('-pk'))}
        if maPhieu is not None:
            phieu = PhieuNhap.objects.get(ma_phieu=maPhieu, loai='THANH_PHAM')
            rows = list(ChiTietPhieuNhap.objects.filter(phieu_nhap=phieu)
                        .select_related('bien_the__san_pham').order_by('pk'))
            stocks = {t.bien_the_id:t for t in TonKho.objects.filter(bien_the_id__in=[r.bien_the_id for r in rows])}
            data.update(phieu=phieu, cac_dong=[{'dong':r, 'ton':stocks[r.bien_the_id]} for r in rows])
        return data

    def traCuuTon(self, tu_khoa='', sku=None):
        # UC29 b1–3/A1, BR07: DTO tường minh; BAN_HANG không nhận trường giá vốn.
        nv = self._nhanVien(('KHO', 'BAN_HANG'))
        stocks = TonKho.objects.select_related('bien_the__san_pham').order_by('bien_the__sku')
        if tu_khoa:
            stocks = stocks.filter(Q(bien_the__sku__icontains=tu_khoa)
                                   | Q(bien_the__san_pham__ten_san_pham__icontains=tu_khoa))
        rows = []
        for stock in stocks:
            bt = stock.bien_the
            row = {'sku':bt.sku, 'san_pham':bt.san_pham.ten_san_pham, 'mau_sac':bt.mau_sac,
                   'kich_thuoc':bt.kich_thuoc, 'ton_thuc_te':stock.ton_thuc_te,
                   'ton_da_giu':stock.ton_da_giu, 'ton_kha_dung':stock.tonKhaDung()}
            if nv.vai_tro == 'KHO':
                row['gia_von_binh_quan'] = stock.gia_von_binh_quan
            rows.append(row)
        data = {'cac_sku':rows, 'la_kho':nv.vai_tro == 'KHO', 'du_lieu_luc':timezone.now(),
                'sku_chon':None, 'cac_giu':[], 'cac_nhap':[], 'cac_xuat':[]}
        if sku:
            from m3_ban_hang.models import GiuHang
            bt = BienThe.objects.get(sku=sku)
            # Không đưa model TonKho/chứng từ có giá vốn vào context bán hàng.
            data['sku_chon'] = bt.sku
            data['cac_giu'] = [{'ma_don':g.don_hang.ma_don if g.don_hang_id else g.yeu_cau_huy_tra.don_hang.ma_don,
                'so_luong':g.so_luong, 'het_han_luc':g.het_han_luc}
                for g in GiuHang.objects.filter(bien_the=bt, trang_thai='DANG_GIU')
                    .select_related('don_hang', 'yeu_cau_huy_tra__don_hang').order_by('pk')]
            data['cac_nhap'] = list(ChiTietPhieuNhap.objects.filter(bien_the=bt,
                phieu_nhap__trang_thai='DA_XAC_NHAN').order_by('-phieu_nhap__ngay_xac_nhan','-pk')
                .values('phieu_nhap__ma_phieu', 'phieu_nhap__ngay_xac_nhan', 'so_luong')[:5])
            data['cac_xuat'] = list(ChiTietPhieuXuat.objects.filter(bien_the=bt,
                phieu_xuat__trang_thai='DA_XAC_NHAN').order_by('-phieu_xuat__ngay_xac_nhan','-pk')
                .values('phieu_xuat__ma_phieu', 'phieu_xuat__ngay_xac_nhan', 'so_luong')[:5])
        return data

    def layTrangXuat(self, donId=None, dsQuet=None):
        self._nhanVien()
        from m3_ban_hang.models import DonHang, ChiTietDonHang
        data = {'cac_don':list(DonHang.objects.filter(trang_thai='SAN_SANG_XUAT').order_by('created_at','pk')),
                'cac_don_dang_chuan_bi':list(DonHang.objects.filter(trang_thai='DANG_CHUAN_BI').order_by('created_at','pk')),
                'du_lieu_luc':timezone.now()}
        if donId is not None:
            order = DonHang.objects.get(pk=donId)
            lines = list(ChiTietDonHang.objects.filter(don_hang=order).select_related('bien_the__san_pham').order_by('bien_the_id'))
            scanned = self._gomQuet(dsQuet or [])
            stocks = {t.bien_the_id:t for t in TonKho.objects.filter(bien_the_id__in=[r.bien_the_id for r in lines])}
            # Hình 6.7: cột Tình trạng "Đủ" / "Thiếu N"; quét dư ghi "Lệch N" (chữ "lệch" của UC16 A1).
            rows = [{'dong':r, 'da_quet':scanned.get(r.bien_the.sku,0),
                     'du':scanned.get(r.bien_the.sku,0)==r.so_luong,
                     'thieu':r.so_luong-scanned.get(r.bien_the.sku,0),
                     'lech':scanned.get(r.bien_the.sku,0)-r.so_luong,
                     'gia_von':stocks[r.bien_the_id].gia_von_binh_quan if r.bien_the_id in stocks else None}
                    for r in lines]
            saved = PhieuXuat.objects.filter(don_hang=order,loai='BAN_HANG').first()
            if saved:
                # Đơn đã xuất: danh sách quét đã xóa; bảng hiện số đã xuất và giá vốn theo chi tiết phiếu xuất.
                da_xuat = {c.bien_the_id: c for c in ChiTietPhieuXuat.objects.filter(phieu_xuat=saved)}
                for row in rows:
                    ct = da_xuat.get(row['dong'].bien_the_id)
                    row['gia_von'] = ct.gia_von_don_vi if ct else None
                    row['da_xuat'] = ct.so_luong if ct else 0
            expected = {r.bien_the.sku:r.so_luong for r in lines}
            data.update(don=order, cac_dong=rows, du_toan_bo=bool(expected) and scanned==expected,
                        so_sku_chua_du=sum(1 for r in rows if not r['du']),
                        phieu_xuat=saved,
                        cac_dong_quet=dsQuet or [])
        return data

    @staticmethod
    def _gomQuet(dsQuet):
        # UC16 b2–4, Hình3.9 tt7: tổng số đã quét theo SKU; không lấy tiền/giá từ trình duyệt.
        from ..du_lieu import DuLieuDongQuet
        result = {}
        for row in dsQuet:
            if not row or not row.get('sku') and not row.get('so_luong'):
                continue
            form = DuLieuDongQuet(row)
            if not form.is_valid():
                raise LoiKho('SKU và số lượng quét không hợp lệ.')
            sku, qty = form.cleaned_data['sku'], form.cleaned_data['so_luong']
            if qty:
                result[sku] = result.get(sku,0)+qty
        return result

    def batDauChuanBi(self, donId):
        # UC16 b1, Hình3.9 tt2–4: chuyển trạng thái + lịch sử trong cùng transaction.
        nv = self._nhanVien()
        from m3_ban_hang.models import DonHang
        with transaction.atomic():
            order = DonHang.objects.select_for_update().get(pk=donId)
            if order.trang_thai == 'DA_HUY':
                raise LoiKho('Đơn đã bị hủy. Dừng chuẩn bị và đưa hàng về vị trí cũ.')
            if order.trang_thai == 'DANG_CHUAN_BI':
                return order
            if order.trang_thai != 'SAN_SANG_XUAT':
                raise LoiKho('Chỉ bắt đầu chuẩn bị đơn Sẵn sàng xuất kho.')
            order.chuyenTrangThai('DANG_CHUAN_BI','Kho bắt đầu chuẩn bị hàng.',nv)
            return order

    def layDeNghiKiemKe(self):
        # Q5 đã chốt ở docs07/7.1: danh sách truy vấn, không tạo phiếu/số đếm giả.
        # Mỗi đơn kèm đúng dòng ly_do lịch sử ghi lúc vào A1 (SKU thiếu/lệch); chỉ để hiển thị.
        self._nhanVien()
        from m3_ban_hang.models import DonHang, LichSuTrangThaiDon
        result = []
        for order in DonHang.objects.filter(trang_thai='CHO_XU_LY_NGOAI_LE',
                                            ly_do_ngoai_le='THIEU_HANG_KHI_XUAT').order_by('ngay_vao_ngoai_le','pk'):
            # Dòng lịch sử lúc VÀO đợt ngoại lệ hiện tại (bỏ các dòng cùng trạng thái ghi sau, như hẹn UC12 A1 hay
            # kiểm kê giải phóng thêm). Đơn vào ngoại lệ do kiểm kê giảm (UC18 A3, "Kiểm kê …") không phải đề nghị
            # kiểm kê: đề nghị chỉ sinh từ UC16 A1 (người soát chốt 6.2-dong câu 5).
            last = (LichSuTrangThaiDon.objects.filter(don_hang=order, trang_thai_moi='CHO_XU_LY_NGOAI_LE')
                    .exclude(trang_thai_cu='CHO_XU_LY_NGOAI_LE').order_by('-thoi_diem','-pk').first())
            if last is not None and (last.ly_do or '').startswith('Kiểm kê '):
                continue
            result.append({'ma_don':order.ma_don, 'ly_do':last.ly_do if last else None})
        return result

    @staticmethod
    def _lyDoThieuHang(lines, scanned, held):
        # UC16 A1: ghi đúng SKU thiếu/lệch vào lich_su_trang_thai_don.ly_do (VARCHAR 255), không thêm cột.
        parts = []
        for row in lines:
            sku, need = row.bien_the.sku, row.so_luong
            got, kept = scanned.get(sku, 0), held.get(row.bien_the_id, 0)
            if got != need or kept != need:
                text = f'{sku} cần {need}, quét {got}'
                if kept != need:
                    text += f', giữ {kept}'
                parts.append(text)
        skus = {r.bien_the.sku for r in lines}
        parts += [f'{sku} cần 0, quét {qty}' for sku, qty in sorted(scanned.items()) if sku not in skus]
        text = 'Thiếu hàng khi xuất: ' + '; '.join(parts or ['không đủ tồn để xuất'])
        return text if len(text) <= 255 else text[:254] + '…'

    def quetSKU(self, donId, dsQuet, sku, soLuong):
        # UC16 b2, Hình3.9 tt5 quetSKU(): chỉ cộng SKU thuộc chi tiết đơn; danh sách quét do lớp biên giữ ở session.
        self._nhanVien()
        from m3_ban_hang.models import DonHang, ChiTietDonHang
        order = DonHang.objects.get(pk=donId)
        if order.trang_thai != 'DANG_CHUAN_BI':
            raise LoiKho('Đơn chưa ở trạng thái Đang chuẩn bị hàng.')
        sku = (sku or '').strip()
        if soLuong is None or soLuong < 1:
            raise LoiKho('Số lượng quét phải lớn hơn 0.')
        if not ChiTietDonHang.objects.filter(don_hang=order, bien_the__sku=sku).exists():
            raise LoiKho(f'SKU {sku} không thuộc đơn {order.ma_don}. Không cộng vào số đã quét.')
        result = [dict(r) for r in (dsQuet or [])]
        for row in result:
            if row.get('sku') == sku:
                row['so_luong'] = int(row.get('so_luong', 0)) + soLuong
                break
        else:
            result.append({'sku':sku, 'so_luong':soLuong})
        return result

    def xacNhanXuat(self, donId, dsQuet, *, chi_bao_thieu=False):
        # UC16 b3–6, Hình3.9 tt6–19: không xuất một phần, không thay bản ghi giữ lịch sử.
        import logging
        from m3_ban_hang.models import DonHang, ChiTietDonHang, GiuHang
        nv = self._nhanVien()
        scanned = self._gomQuet(dsQuet)
        error = None
        try:
            with transaction.atomic():
                order = DonHang.objects.select_for_update().get(pk=donId)
                # UC16 A3/TC17: kiểm phiếu trước kiểm trạng thái đã xuất/giữ đã kết thúc.
                old = PhieuXuat.objects.filter(don_hang=order,loai='BAN_HANG').first()
                if old:
                    return old
                # UC16 A2: không ghi/không xuất khi đơn bị hủy trong lúc lấy hàng.
                if order.trang_thai == 'DA_HUY':
                    raise LoiKho('Đơn đã bị hủy. Dừng xuất kho và đưa hàng về vị trí cũ.')
                if order.trang_thai != 'DANG_CHUAN_BI':
                    raise LoiKho('Đơn chưa ở trạng thái Đang chuẩn bị hàng.')
                lines = list(ChiTietDonHang.objects.filter(don_hang=order).select_related('bien_the').order_by('bien_the_id'))
                # TT7 soSanh; khóa GiuHang hiện hành và TonKho tăng bien_the_id trước recheck.
                holds = list(GiuHang.objects.select_for_update().filter(don_hang=order,trang_thai='DANG_GIU').order_by('bien_the_id'))
                ids = sorted({r.bien_the_id for r in lines} | {g.bien_the_id for g in holds})
                stocks = {i:TonKho.khoa(i) for i in ids}
                expected = {r.bien_the.sku:r.so_luong for r in lines}
                expected_ids = {r.bien_the_id:r.so_luong for r in lines}
                # TT8 kiemTraConHieuLuc: chỉ các DANG_GIU, đúng SKU/lượng và hạn còn hiệu lực.
                held = {g.bien_the_id:g.so_luong for g in holds if g.kiemTraConHieuLuc()}
                valid_stock = all(stocks[i] is not None and stocks[i].ton_thuc_te >= qty
                                  and stocks[i].ton_da_giu >= qty for i,qty in expected_ids.items())
                if not expected or scanned != expected or held != expected_ids or not valid_stock:
                    # A1/TC16, TT17–19: commit ngoại lệ, tuyệt đối chưa ghi phiếu/trừ bất kỳ SKU.
                    order.ly_do_ngoai_le = 'THIEU_HANG_KHI_XUAT'
                    order.ngay_vao_ngoai_le = timezone.now()
                    order.save(update_fields=['ly_do_ngoai_le','ngay_vao_ngoai_le'])
                    order.chuyenTrangThai('CHO_XU_LY_NGOAI_LE',self._lyDoThieuHang(lines,scanned,held),nv)  # TT17.
                    # Hình 3.9 tt18–19: thông báo thiếu hàng; đề nghị kiểm kê là truy vấn theo Q5 (layDeNghiKiemKe).
                    error = 'Thiếu hoặc lệch SKU. Không xuất SKU nào; đơn chuyển sang Chờ xử lý ngoại lệ và lập đề nghị kiểm kê.'
                elif chi_bao_thieu:
                    raise LoiKho('Đã đối chiếu đủ toàn bộ SKU. Chọn Xác nhận xuất kho để xuất hàng.')
                else:
                    self._kiemTraLuotDem(ids)
                    now = timezone.now()
                    # TT9 create BAN_HANG, duy nhất theo đơn ở uq_phieu_xuat_ban_hang.
                    phieu = PhieuXuat.objects.create(ma_phieu=self._maPhieu(PhieuXuat,'PX'),
                        loai='BAN_HANG',don_hang=order,ngay_xuat=now,tong_gia_von=0,
                        nhan_vien=nv,trang_thai='DA_XAC_NHAN',ngay_xac_nhan=now)
                    total = Decimal(0)
                    for row in lines:
                        cost = stocks[row.bien_the_id].xuat(row.so_luong)  # TT10–11.
                        phieu.themDong(row.bien_the,row.so_luong,cost)  # TT12.
                        total += row.so_luong*cost
                    for hold in holds:
                        hold.xacNhanXuat()  # TT13 capNhat(DA_XUAT), Bảng4.19.
                    phieu.tong_gia_von = total
                    phieu.save(update_fields=['tong_gia_von'])
                    phieu.refresh_from_db()  # NUMERIC(15,0) của tổng theo lược đồ RPN3.
                    order.chuyenTrangThai('DA_XUAT','Đã xác nhận xuất kho nguyên đơn.',nv)  # TT14.
                    # UC16 b6/Q4: log sau commit, hàng đợi giao hàng thực hiện ở3.4.
                    transaction.on_commit(lambda: logging.getLogger('forme').info(
                        'UC16 da_xuat ma_don=%s ma_phieu=%s; NV ban hang lap van don (Q4, lat3.4)',order.ma_don,phieu.ma_phieu))
                    return phieu  # TT15–16.
            if error:
                raise LoiKho(error, ngoai_le=True)  # Ngoài atomic để ngoại lệ A1 được lưu, không rollback trạng thái.
        except (IntegrityError, DataError, OverflowError, ValidationError):
            raise LoiKho('Không lưu được phiếu xuất. Toàn bộ thay đổi xuất kho đã hoàn tác; kiểm tra lại rồi thử lại.') from None

    def taoPhieuNhap(self):
        # UC15 b1: nháp có số/ngày; chi tiết chỉ ghi khi xác nhận b5.
        nv = self._nhanVien()
        with transaction.atomic():
            return PhieuNhap.objects.create(ma_phieu=self._maPhieu(PhieuNhap, 'PN'),
                loai='THANH_PHAM', ngay_nhap=timezone.now(), nhan_vien=nv, trang_thai='NHAP')

    def xacNhanNhapKho(self, maPhieu, cac_dong):
        # UC15 b2–5, BR10: kiểm dòng, khóa SKU tăng dần, ghi toàn bộ trong một transaction.
        self._nhanVien()
        try:
            with transaction.atomic():
                phieu = PhieuNhap.objects.select_for_update().get(ma_phieu=maPhieu, loai='THANH_PHAM')
                if phieu.trang_thai == 'DA_XAC_NHAN':
                    return phieu  # Xác nhận lặp không sửa chứng từ/tồn.
                # Ctrl kiểm lại đầu vào kể cả khi được gọi ngoài view.
                prepared, errors = [], {}
                for index, values in enumerate(cac_dong):
                    if not values:
                        continue
                    from ..du_lieu import DuLieuDongNhap
                    form = DuLieuDongNhap(values)
                    if not form.is_valid():
                        errors[index] = dict(form.errors)
                        continue
                    data = form.cleaned_data
                    if not data:
                        continue
                    bt = BienThe.objects.filter(sku=data['sku']).first()
                    if bt is None:
                        errors[index] = {'sku':['SKU chưa tồn tại. Đề nghị Quản trị viên khai báo biến thể trước.']}
                    else:
                        prepared.append((bt, data['so_luong'], data['gia_von_don_vi']))
                if errors:
                    raise LoiKho('Kiểm tra các dòng nhập kho.', errors)
                if not prepared:
                    raise LoiKho('Nhập ít nhất một dòng SKU, số lượng và giá vốn.')
                ids = sorted({bt.pk for bt, _, _ in prepared})
                stocks = {i:TonKho.khoa(i) for i in ids}
                if any(t is None for t in stocks.values()):
                    raise LoiKho('Biến thể chưa có dòng tồn kho. Đề nghị Quản trị viên kiểm tra.')
                self._kiemTraLuotDem(ids)
                # Từng dòng theo đúng BR10; snapshot sau chính dòng nhập (Bảng4.22).
                for bt, qty, cost in prepared:
                    stock = stocks[bt.pk]
                    stock.nhap(qty, cost)
                    ChiTietPhieuNhap.objects.create(phieu_nhap=phieu, bien_the=bt, so_luong=qty,
                        gia_von_don_vi=cost, gia_von_binh_quan_sau=stock.gia_von_binh_quan)
                phieu.trang_thai = 'DA_XAC_NHAN'
                phieu.ngay_xac_nhan = timezone.now()
                phieu.save(update_fields=['trang_thai', 'ngay_xac_nhan'])
                return phieu
        except (IntegrityError, DataError, OverflowError, ValidationError):
            # UC15 A2: bắt ngoài atomic, không giữ một phần chi tiết/tồn/giá vốn.
            raise LoiKho('Không lưu được phiếu. Toàn bộ thay đổi nhập kho đã hoàn tác; kiểm tra dữ liệu rồi thử lại.') from None


    # ------------------------------------------------------------------ UC17 (lát 5.2): nhận hàng hoàn – Hình 3.18a
    LOAI_LENH_NHAN = ('HOAN_NHAP', 'HANG_TRA')  # HANG_TRA: trả hàng (lát 5.3), đổi hàng (lát 5.4).

    @staticmethod
    def daKiemNhan(phieuXuatGoc, loai='HOAN_NHAP'):
        # UC17 b1: số đã kiểm nhận ở các lần trước (Đạt + Lỗi + Không chấp nhận) theo SKU của phiếu xuất gốc.
        tong = {}
        for d in ChiTietPhieuNhap.objects.filter(phieu_nhap__phieu_xuat_goc=phieuXuatGoc, phieu_nhap__loai=loai,
                                                 phieu_nhap__trang_thai='DA_XAC_NHAN'):
            tong[d.bien_the_id] = tong.get(d.bien_the_id, 0) + d.so_luong + d.so_luong_loi + d.so_luong_khong_nhan
        return tong

    @classmethod
    def dongLenhNhan(cls, phieu):
        # UC17 b1: SKU, số lượng tối đa còn được nhận (lượng trên lệnh trừ số đã kiểm nhận), giá vốn phiếu xuất gốc.
        # HOAN_NHAP: lượng trên lệnh = lượng phiếu xuất gốc. HANG_TRA: lượng trên lệnh = số lượng yêu cầu của từng dòng
        # ChiTietYeuCau, số đã kiểm nhận là kết quả cộng dồn trên ChiTietYeuCau (UC17 b5).
        xuat = {x.bien_the_id: x for x in ChiTietPhieuXuat.objects.filter(phieu_xuat_id=phieu.phieu_xuat_goc_id)
                .select_related('bien_the__san_pham')}
        if phieu.loai == 'HANG_TRA':
            from m6_hau_ban_hang.models import ChiTietYeuCau
            rows = []
            for d in (ChiTietYeuCau.objects.filter(yeu_cau_huy_tra_id=phieu.yeu_cau_huy_tra_id)
                      .select_related('chi_tiet_don_hang').order_by('chi_tiet_don_hang__bien_the_id')):
                x = xuat[d.chi_tiet_don_hang.bien_the_id]
                rows.append({'dong_xuat': x, 'ctyc': d, 'so_luong_lenh': d.so_luong_yeu_cau, 'da_nhan': d.soLuongDaKiem(),
                             'con_lai': d.so_luong_yeu_cau - d.soLuongDaKiem()})
            return rows
        da = cls.daKiemNhan(phieu.phieu_xuat_goc_id, phieu.loai)
        return [{'dong_xuat': x, 'so_luong_lenh': x.so_luong, 'da_nhan': da.get(bt, 0), 'con_lai': x.so_luong - da.get(bt, 0)}
                for bt, x in sorted(xuat.items())]

    def layTrangNhanHang(self, maPhieu=None):
        # NB-02 tab "Nhận hàng trả/hoàn" (Bảng 6.3): lệnh nhận hàng Nháp và các phiếu đã xác nhận gần đây.
        self._nhanVien()
        qs = PhieuNhap.objects.filter(loai__in=self.LOAI_LENH_NHAN).select_related(
            'phieu_xuat_goc__don_hang__khach_hang', 'yeu_cau_huy_tra')
        # Lệnh HANG_TRA của yêu cầu đã đóng phần thiếu (UC14 A5) hoặc đã chốt không còn nhận.
        data = {'cac_lenh': list(qs.filter(trang_thai='NHAP').filter(
                    Q(loai='HOAN_NHAP') | Q(yeu_cau_huy_tra__trang_thai='CHO_NHAN_HANG')).order_by('pk')),
                'da_xac_nhan': list(qs.filter(trang_thai='DA_XAC_NHAN').order_by('-ngay_xac_nhan', '-pk')[:20])}
        if maPhieu is not None:
            phieu = qs.get(ma_phieu=maPhieu)
            data['phieu'] = phieu
            if phieu.trang_thai == 'NHAP':
                data['cac_dong'] = self.dongLenhNhan(phieu)
            else:
                from m5_tai_chinh_cong_no.models import ChiPhi
                data['ket_qua'] = list(ChiTietPhieuNhap.objects.filter(phieu_nhap=phieu)
                                       .select_related('bien_the__san_pham').order_by('bien_the_id'))
                data['chi_phi'] = ChiPhi.objects.filter(phieu_nhap=phieu, loai_chi_phi='HANG_HONG').first()
        return data

    def xacNhanPhanLoai(self, maPhieu, cac_dong, bienBan=None):
        # Hình 3.18a tt2–6, UC17 b2–6, A1; BR10, BR15. cac_dong: {bien_the_id: (dat, loi, khong_nhan)}.
        # critical: khóa đơn -> yêu cầu -> phiếu nhận (docs/05: đơn trước); phiếu đã xác nhận -> trả kết quả cũ.
        from m3_ban_hang.models import DonHang
        from m5_tai_chinh_cong_no.models import ChiPhi
        from m6_hau_ban_hang.models import YeuCauHuyTra
        nv = self._nhanVien()
        duong_dan = None
        try:
            with transaction.atomic():
                goc = PhieuNhap.objects.select_related('phieu_xuat_goc').get(ma_phieu=maPhieu,
                                                                             loai__in=self.LOAI_LENH_NHAN)
                order = DonHang.objects.select_for_update().get(pk=goc.phieu_xuat_goc.don_hang_id)
                yc = (YeuCauHuyTra.objects.select_for_update().get(pk=goc.yeu_cau_huy_tra_id)
                      if goc.yeu_cau_huy_tra_id else None)
                phieu = PhieuNhap.objects.select_for_update().get(pk=goc.pk)  # tt3.
                if phieu.trang_thai == 'DA_XAC_NHAN':
                    return {'phieu': phieu, 'lap_lai': True, 'lenh_tiep': None, 'du': None}  # break: kết quả cũ.
                if phieu.loai == 'HANG_TRA' and (yc is None or yc.trang_thai != 'CHO_NHAN_HANG'):
                    # UC14 A5: phần chưa nhận đã đóng (hoặc yêu cầu đã chốt) -> không nhận thêm theo yêu cầu này.
                    raise LoiKho(f'Yêu cầu {yc.ma_yeu_cau if yc else ""} đã đóng phần thiếu hoặc đã chốt; lệnh nhận này '
                                 f'không còn hiệu lực (UC14 A5).')
                dong_lenh = {r['dong_xuat'].bien_the_id: r for r in self.dongLenhNhan(phieu)}
                loi, chon = {}, []
                for bt_id, so in cac_dong.items():
                    r = dong_lenh.get(bt_id)
                    dat, hong, khong = so
                    if r is None:
                        loi[bt_id] = 'SKU không thuộc phiếu xuất gốc.'
                    elif min(dat, hong, khong) < 0:
                        loi[bt_id] = 'Số lượng không được âm.'
                    elif khong and phieu.loai == 'HOAN_NHAP':
                        # UC14 b4, b7(a): hàng hoàn xử lý toàn bộ lượng đã xuất theo hai loại, phần đạt nhập tồn bán,
                        # phần hỏng ghi chi phí; không có Không chấp nhận (người soát chốt 5.1-5.2 câu 4).
                        loi[bt_id] = 'Hàng hoàn chỉ phân loại Đạt hoặc Lỗi; Không chấp nhận phải bằng 0 (UC14 b4).'
                    elif dat + hong + khong > r['con_lai']:
                        # UC17 b3: tổng ba số không vượt số lượng còn được nhận.
                        loi[bt_id] = f"Tổng Đạt, Lỗi, Không chấp nhận vượt số còn được nhận {r['con_lai']}."
                    elif dat + hong + khong:
                        chon.append((r['dong_xuat'], dat, hong, khong))
                if loi:
                    raise LoiKho('Kiểm tra số lượng kiểm nhận.', loi)
                if not chon:
                    raise LoiKho('Nhập kết quả kiểm nhận cho ít nhất một SKU.')
                if phieu.loai == 'HOAN_NHAP' and bienBan is None and any(hong for _, _, hong, _ in chon):
                    # UC17 A1: hàng hoàn hỏng -> NV ghi biên bản, lưu đường dẫn ở chung_tu của ChiPhi (người soát chốt
                    # 5.1-5.2 câu 5: bắt buộc với HOAN_NHAP có Lỗi > 0).
                    raise LoiKho('Có hàng Lỗi: đính kèm biên bản hàng hỏng (UC17 A1).')
                ids = sorted(x.bien_the_id for x, *_ in chon)
                stocks = {i: TonKho.khoa(i) for i in ids}
                self._kiemTraLuotDem(ids)
                tien_hong = Decimal(0)
                for x, dat, hong, khong in sorted(chon, key=lambda c: c[0].bien_the_id):
                    stock = stocks[x.bien_the_id]
                    if dat:
                        stock.nhap(dat, x.gia_von_don_vi)  # tt4: tăng tồn phần Đạt theo giá vốn phiếu xuất gốc (BR10).
                    ChiTietPhieuNhap.objects.create(phieu_nhap=phieu, bien_the_id=x.bien_the_id, so_luong=dat,
                                                    so_luong_loi=hong, so_luong_khong_nhan=khong,
                                                    gia_von_don_vi=x.gia_von_don_vi,
                                                    gia_von_binh_quan_sau=stock.gia_von_binh_quan)
                    tien_hong += hong * x.gia_von_don_vi
                    if phieu.loai == 'HANG_TRA':
                        # UC17 b5 "Với hàng trả, kết quả cộng dồn vào ChiTietYeuCau" (yêu cầu đã khóa ở trên).
                        from django.db.models import F
                        from m6_hau_ban_hang.models import ChiTietYeuCau
                        ChiTietYeuCau.objects.filter(pk=dong_lenh[x.bien_the_id]['ctyc'].pk).update(
                            so_luong_dat=F('so_luong_dat') + dat, so_luong_loi_sx=F('so_luong_loi_sx') + hong,
                            so_luong_khong_nhan=F('so_luong_khong_nhan') + khong)
                phieu.trang_thai = 'DA_XAC_NHAN'
                phieu.ngay_xac_nhan = timezone.now()
                phieu.save(update_fields=['trang_thai', 'ngay_xac_nhan'])
                if tien_hong > 0:
                    # tt5 opt: HANG_HONG một lần theo phieu_nhap_id (UNIQUE Bảng 5.8); A1 biên bản ở chung_tu.
                    from m5_tai_chinh_cong_no.dieu_khien import LoiThanhToan, TaiChinhCongNoCtrl
                    if bienBan is not None:
                        try:
                            duong_dan = TaiChinhCongNoCtrl._luuChungTu(bienBan)  # Kiểm tệp như UC19 b3.
                        except LoiThanhToan as exc:
                            raise LoiKho(f'Biên bản: {exc}') from None
                    # so_tien DECIMAL(15,0): làm tròn một lần trên tổng Σ(so_luong_loi × gia_von_don_vi), ROUND_HALF_UP.
                    ChiPhi.objects.create(
                        loai_chi_phi='HANG_HONG', so_tien=tien_hong.quantize(Decimal(1), rounding=ROUND_HALF_UP),
                        ngay_phat_sinh=timezone.localdate(), nhan_vien=nv, phieu_nhap=phieu, yeu_cau_huy_tra=yc,
                        mo_ta=(f'Hàng lỗi sản xuất khi nhận trả, phiếu {phieu.ma_phieu} (UC17)' if phieu.loai == 'HANG_TRA'
                               else f'Hàng hỏng khi nhận hoàn, phiếu {phieu.ma_phieu} (UC17)'),
                        chung_tu=f'chung_tu/{duong_dan.name}' if duong_dan else None)  # Như UC19, UC22.
                # tt6: cộng dồn phân loại; còn lượng chưa nhận thì tạo lệnh nhận tiếp.
                con = sum(r['con_lai'] for r in self.dongLenhNhan(phieu))
                lenh_tiep = None
                if con > 0:
                    lenh_tiep = PhieuNhap.objects.create(
                        ma_phieu=self._maPhieu(PhieuNhap, 'PN'), loai=phieu.loai, ngay_nhap=timezone.now(),
                        nhan_vien=phieu.nhan_vien, yeu_cau_huy_tra=yc, phieu_xuat_goc=phieu.phieu_xuat_goc,
                        trang_thai='NHAP')
                else:
                    self._traKetQuaNhanDu(order, yc, nv, phieu.loai)  # UC17 b6: trả kết quả về UC14 hoặc UC13 A3.
                ma, ma_don = phieu.ma_phieu, order.ma_don
                transaction.on_commit(lambda: __import__('logging').getLogger('forme').info(
                    'UC17 xac_nhan_phan_loai phieu=%s ma_don=%s nv=%s hang_hong=%s con_lai=%s', ma, ma_don, nv.pk,
                    tien_hong, con))
                return {'phieu': phieu, 'lap_lai': False, 'lenh_tiep': lenh_tiep, 'du': con == 0, 'don': order, 'yc': yc}
        except (IntegrityError, DataError, OverflowError, ValidationError):
            if duong_dan is not None:
                duong_dan.unlink(missing_ok=True)
            raise LoiKho('Không lưu được kết quả kiểm nhận. Toàn bộ thay đổi đã hoàn tác; thử lại.') from None
        except LoiKho:
            if duong_dan is not None:
                duong_dan.unlink(missing_ok=True)
            raise

    @staticmethod
    def _traKetQuaNhanDu(order, yc, nv, loaiPhieu='HOAN_NHAP'):
        # BR15, UC14 b4, UC13 A3: toàn bộ lượng trên phiếu xuất đã được kiểm nhận và xử lý -> đơn mới chuyển Đã hủy.
        if yc is not None and yc.loai == 'TRA':
            from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
            HauBanHangCtrl.chotTraHang(order, yc, nv)  # UC14 b5, Hình 3.18b: kích hoạt bởi kết quả kiểm nhận đủ.
        elif yc is not None and yc.loai == 'DOI' and loaiPhieu == 'HANG_TRA':
            from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
            HauBanHangCtrl.chotDoiHang(order, yc, nv)  # UC14 b6: nhận đủ hàng cũ -> chốt đổi một lần.
        elif yc is not None and yc.loai == 'DOI':
            from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
            HauBanHangCtrl.chotThuHoiDoi(order, yc, nv)  # UC14 A4: thu hồi đủ hàng đổi theo phiếu xuất đổi.
        elif yc is not None:
            from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
            HauBanHangCtrl.sauNhanDuHuySauXuat(order, yc, nv)
        elif order.trang_thai == 'GIAO_THAT_BAI':
            # UC13 A3: đơn bị hủy theo BR15; đơn đã thu tiền: NV lập đề nghị hoàn (NB-01 Tiền chờ hoàn, nguồn
            # GIAO_THAT_BAI – Q2). Cam kết mua chịu là dẫn xuất, tự hết khi đơn Đã hủy.
            order.huy('Kho đã kiểm nhận đủ hàng hoàn sau giao thất bại (UC13 A3, BR15).', nv)

    # ------------------------------------------------------------------ lát 6.1: UC18 Kiểm kê kho (BR07, BR10, BR11)
    # Lượt đếm đang mở = phiếu kiểm kê NHAP, áp dụng cho các SKU trong chi_tiet_kiem_ke (docs/05 mục 5.6, chốt
    # 06/12/2026; không thêm cột). Chốt số đếm chuyển phiếu sang CHO_DUYET nên SKU hoạt động lại ngay (BR11), không
    # kéo dài tới lúc Kế toán duyệt. Mọi thao tác khóa TonKho theo bien_the_id tăng dần như xác nhận nhập, xuất, nên
    # mở lượt đếm và xác nhận di chuyển không chen nhau; không giữ giao dịch suốt thao tác đếm thủ công (UC18 A2).

    @staticmethod
    def _khoaTon(ids):
        return {i: TonKho.khoa(i) for i in sorted(set(ids))}

    def layTrangKiemKe(self, maPhieu=None):
        # UC18 b1, b3, b4: tab Kiểm kê NB-02. NV kho lập, đếm, chốt; Kế toán xem phiếu và duyệt/từ chối.
        from ..models import PhieuKiemKe
        vai_tro = vai_tro_cua(self.nguoi_dung)
        if vai_tro not in ('KHO', 'KE_TOAN'):
            raise PermissionDenied
        data = {'cac_phieu': list(PhieuKiemKe.objects.select_related('nguoi_lap', 'nguoi_duyet').order_by('-pk')),
                'la_kho': vai_tro == 'KHO', 'la_ke_toan': vai_tro == 'KE_TOAN', 'du_lieu_luc': timezone.now()}
        if vai_tro == 'KHO':
            data['cac_ton'] = list(TonKho.objects.select_related('bien_the__san_pham').order_by('bien_the__sku'))
            data['de_nghi_kiem_ke'] = self.layDeNghiKiemKe()  # UC16 A1 / Q5: đề nghị kiểm kê là truy vấn.
        if maPhieu is not None:
            phieu = PhieuKiemKe.objects.select_related('nguoi_lap', 'nguoi_duyet').get(ma_phieu=maPhieu)
            ton = {t.bien_the_id: t for t in TonKho.objects.filter(
                bien_the_id__in=phieu.ref_chi_tiet_kiem_ke_phieu_kiem_ke.values('bien_the_id'))}
            cac_dong = []
            for d, cl in phieu.tinhChenhLech():
                t = ton.get(d.bien_the_id)
                # UC18 b3: giá trị chênh lệch theo giá vốn bình quân (hiện tại).
                cac_dong.append({'dong': d, 'chenh_lech': cl, 'ton': t,
                                 'gia_tri': (cl * t.gia_von_binh_quan).quantize(Decimal(1), rounding=ROUND_HALF_UP)
                                 if t else Decimal(0)})
            data.update(phieu=phieu, cac_dong=cac_dong)
        return data

    def lapPhieuKiemKe(self, cacBienThe):
        # UC18 b1–2, A2, BR11: NV kho chọn phạm vi SKU rồi bắt đầu lượt đếm: hệ thống chụp tồn sổ sách; từ đây nhập,
        # xuất của các SKU này phải chờ tới khi chốt số đếm (_kiemTraLuotDem).
        from ..models import PhieuKiemKe
        nv = self._nhanVien()
        ids = sorted({int(i) for i in cacBienThe})
        if not ids:
            raise LoiKho('Chọn ít nhất một SKU trong phạm vi kiểm kê.')
        with transaction.atomic():
            ton = self._khoaTon(ids)
            if any(t is None for t in ton.values()):
                raise LoiKho('SKU chưa có bản ghi tồn kho.')
            # UC18 A2: còn phiếu nhập hoặc xuất của SKU chưa xác nhận -> hoàn tất phiếu trước khi chụp tồn.
            dang = sorted({f'{r.phieu_nhap.ma_phieu} ({r.bien_the.sku})' for r in ChiTietPhieuNhap.objects.filter(
                bien_the_id__in=ids, phieu_nhap__trang_thai='NHAP').select_related('phieu_nhap', 'bien_the')}
                | {f'{r.phieu_xuat.ma_phieu} ({r.bien_the.sku})' for r in ChiTietPhieuXuat.objects.filter(
                    bien_the_id__in=ids, phieu_xuat__trang_thai='NHAP').select_related('phieu_xuat', 'bien_the')})
            if dang:
                raise LoiKho('Còn phiếu nhập hoặc xuất của SKU chưa xác nhận: ' + ', '.join(dang)
                             + '. Hoàn tất phiếu trước khi chụp tồn (UC18 A2).')
            # Một SKU chỉ ở một phiếu chưa duyệt: hai phiếu cùng chụp một tồn sổ sách sẽ cộng chênh lệch hai lần
            # (BR11 "cộng vào tồn hiện tại"); docs/07 7.6.
            trung = sorted({f'{r.bien_the.sku} ({r.phieu_kiem_ke.ma_phieu})' for r in ChiTietKiemKe.objects.filter(
                bien_the_id__in=ids, phieu_kiem_ke__trang_thai__in=['NHAP', 'CHO_DUYET'])
                .select_related('bien_the', 'phieu_kiem_ke')})
            if trung:
                raise LoiKho('SKU đang có phiếu kiểm kê chưa duyệt: ' + ', '.join(trung) + '.')
            phieu = PhieuKiemKe.objects.create(ma_phieu=self._maPhieu(PhieuKiemKe, 'KK'), trang_thai='NHAP',
                                               nguoi_lap=nv)
            for i in ids:
                # tonSoSach chụp lúc bắt đầu đếm; ton_thuc_dem NOT NULL nên tạm bằng tồn sổ sách, được ghi đè khi chốt
                # (phiếu NHAP chưa có số đếm; giao diện không hiển thị giá trị tạm này).
                ChiTietKiemKe.objects.create(phieu_kiem_ke=phieu, bien_the_id=i, ton_so_sach=ton[i].ton_thuc_te,
                                             ton_thuc_dem=ton[i].ton_thuc_te)
            ma = phieu.ma_phieu
            transaction.on_commit(lambda: logging.getLogger('forme').info(
                'UC18 b2 bat_dau_dem ma_phieu=%s nguoi=%s bien_the=%s', ma, nv.pk, ids))
        return phieu

    def _khoaPhieuKiemKe(self, maPhieu):
        from ..models import PhieuKiemKe
        return PhieuKiemKe.objects.select_for_update().get(ma_phieu=maPhieu)

    def demLai(self, maPhieu):
        # UC18 b3: lượt đếm bị gián đoạn hoặc có di chuyển ngoài quy trình trước khi chốt -> hủy kết quả lượt đó, chụp
        # lại tồn sổ sách và đếm lại.
        nv = self._nhanVien()
        with transaction.atomic():
            phieu = self._khoaPhieuKiemKe(maPhieu)
            if phieu.trang_thai != 'NHAP':
                raise LoiKho('Chỉ hủy lượt đếm của phiếu đang đếm (Nháp).')
            cac_dong = list(ChiTietKiemKe.objects.filter(phieu_kiem_ke=phieu).order_by('bien_the_id'))
            ton = self._khoaTon([d.bien_the_id for d in cac_dong])
            for d in cac_dong:
                d.ton_so_sach = d.ton_thuc_dem = ton[d.bien_the_id].ton_thuc_te
                d.save(update_fields=['ton_so_sach', 'ton_thuc_dem'])
            transaction.on_commit(lambda: logging.getLogger('forme').info(
                'UC18 b3 huy_luot_dem_chup_lai ma_phieu=%s nguoi=%s', maPhieu, nv.pk))
        return phieu

    def chotDem(self, maPhieu, cacSoDem):
        # UC18 b2–3, BR11: chốt tồn đếm của mọi SKU trong cùng khoảng dừng, cho SKU hoạt động lại và gửi Kế toán
        # duyệt (NHAP -> CHO_DUYET). cacSoDem: {bien_the_id: tồn đếm}.
        nv = self._nhanVien()
        with transaction.atomic():
            phieu = self._khoaPhieuKiemKe(maPhieu)
            if phieu.trang_thai != 'NHAP':
                raise LoiKho('Phiếu đã chốt số đếm.')
            cac_dong = list(ChiTietKiemKe.objects.filter(phieu_kiem_ke=phieu).select_related('bien_the')
                            .order_by('bien_the_id'))
            loi = {d.bien_the_id: 'Nhập tồn đếm là số nguyên không âm.' for d in cac_dong
                   if not isinstance(cacSoDem.get(d.bien_the_id), int) or cacSoDem[d.bien_the_id] < 0}
            if loi:
                raise LoiKho('Nhập tồn đếm cho mọi SKU trong phạm vi.', dong=loi)
            ton = self._khoaTon([d.bien_the_id for d in cac_dong])
            lech = [d.bien_the.sku for d in cac_dong if ton[d.bien_the_id].ton_thuc_te != d.ton_so_sach]
            if lech:
                # UC18 b3: tồn sổ sách đổi trong lượt đếm (di chuyển ngoài quy trình) -> hủy lượt, chụp, đếm lại.
                raise LoiKho('Tồn sổ sách của ' + ', '.join(lech) + ' đã thay đổi trong lượt đếm. Hủy lượt đếm và '
                             'đếm lại (UC18 b3).')
            for d in cac_dong:
                d.ton_thuc_dem = cacSoDem[d.bien_the_id]
                d.save(update_fields=['ton_thuc_dem'])
            phieu.trang_thai = 'CHO_DUYET'
            phieu.save(update_fields=['trang_thai'])
            transaction.on_commit(lambda: logging.getLogger('forme').info(
                'UC18 b3 chot_dem_gui_duyet ma_phieu=%s nguoi=%s', maPhieu, nv.pk))
        return phieu

    def _keToanDuyet(self, phieu):
        # Tách nhiệm (Bảng 5.13, BR11, TC21): người duyệt có vai trò KE_TOAN và khác người lập.
        nv = self._nhanVien(('KE_TOAN',))
        if phieu.nguoi_lap_id == nv.pk:
            raise LoiKho('Người duyệt phải khác người lập phiếu kiểm kê (UC18 ghi chú, TC21).')
        return nv

    def tuChoiKiemKe(self, maPhieu, lyDo):
        # UC18 A1: Kế toán từ chối, phiếu trả về NV kho kèm lý do để đếm lại. Lý do ghi nhật ký thao tác (không có
        # cột; như UC21 A5). Đếm lại bằng phiếu mới cùng phạm vi SKU.
        from ..models import PhieuKiemKe
        ly_do = (lyDo or '').strip()
        phieu = PhieuKiemKe.objects.get(ma_phieu=maPhieu)
        nv = self._keToanDuyet(phieu)
        if not ly_do:
            raise LoiKho('Nhập lý do từ chối.')
        with transaction.atomic():
            if not PhieuKiemKe.objects.filter(pk=phieu.pk, trang_thai='CHO_DUYET').update(
                    trang_thai='TU_CHOI', nguoi_duyet=nv):
                raise LoiKho('Phiếu không còn ở Chờ duyệt (đã được duyệt hoặc từ chối).')
            transaction.on_commit(lambda: logging.getLogger('forme').info(
                'UC18 A1 tu_choi ma_phieu=%s nguoi=%s ly_do=%s', maPhieu, nv.pk, ly_do))
        phieu.refresh_from_db()
        return phieu

    def duyetKiemKe(self, maPhieu):
        # UC18 b4–5, A3, A4, BR10, BR11: điều chỉnh theo chênh lệch, không ghi đè tồn: tồn mới = tồn hiện tại +
        # chênh lệch; lập phiếu nhập DIEU_CHINH_TANG / phiếu xuất DIEU_CHINH_GIAM; ghi ChiPhi HAO_HUT phần thiếu.
        from ..models import PhieuKiemKe
        from m5_tai_chinh_cong_no.models import ChiPhi
        phieu = PhieuKiemKe.objects.get(ma_phieu=maPhieu)
        nv = self._keToanDuyet(phieu)
        with transaction.atomic():
            if not phieu.duyet(nv):
                # A4: không cập nhật được dòng nào -> dừng, không điều chỉnh tồn lần hai.
                raise LoiKho('Phiếu không còn ở Chờ duyệt (đã được duyệt hoặc từ chối); không điều chỉnh lần hai.')
            cac_dong = phieu.tinhChenhLech()
            # UC18 A3: khóa trước các đơn đang giữ SKU bị giảm (thứ tự đơn -> GiuHang -> TonKho tăng dần như UC12,
            # UC16) để giải phóng trong cùng giao dịch mà không đảo thứ tự khóa.
            from m3_ban_hang.models import DonHang, GiuHang
            giam_ids = [d.bien_the_id for d, cl in cac_dong if cl < 0]
            don_ids = GiuHang.objects.filter(bien_the_id__in=giam_ids, trang_thai='DANG_GIU', don_hang__isnull=False
                                             ).values_list('don_hang_id', flat=True)
            cac_don = {o.pk: o for o in DonHang.objects.select_for_update().filter(pk__in=list(don_ids)).order_by('pk')}
            ton = self._khoaTon([d.bien_the_id for d, _ in cac_dong])
            am = [f'{d.bien_the.sku} (tồn hiện tại {ton[d.bien_the_id].ton_thuc_te}, chênh lệch {cl})'
                  for d, cl in cac_dong if ton[d.bien_the_id].ton_thuc_te + cl < 0]
            if am:
                # A4: điều chỉnh giảm làm tồn thực tế âm (đã xuất sau thời điểm đếm) -> chặn, trả phiếu về đếm lại.
                PhieuKiemKe.objects.filter(pk=phieu.pk).update(trang_thai='TU_CHOI')
                phieu.trang_thai = 'TU_CHOI'
                ly_do = 'Điều chỉnh giảm làm tồn thực tế âm: ' + '; '.join(am)
                transaction.on_commit(lambda: logging.getLogger('forme').info(
                    'UC18 A4 ton_am_tra_ve ma_phieu=%s nguoi=%s ly_do=%s', maPhieu, nv.pk, ly_do))
                return {'phieu': phieu, 'loi': ly_do + '. Phiếu được trả về để đếm lại (UC18 A4).'}
            now = timezone.now()
            # UC18 A3 (lát 6.2): giải phóng phân bổ đơn bị ảnh hưởng, đưa đơn về ngoại lệ, rồi mới giảm tồn thực tế
            # (Bảng 4.37 "Điều chỉnh giảm do kiểm kê"), cùng giao dịch.
            cac_giai_phong = self._giaiPhongDoKiemKe(phieu, cac_dong, ton, cac_don, nv, now)
            ket_qua = {'phieu': phieu, 'loi': None, 'phieu_nhap': None, 'phieu_xuat': None, 'chi_phi': None,
                       'giai_phong': cac_giai_phong}
            tang = [(d, cl) for d, cl in cac_dong if cl > 0]
            giam = [(d, cl) for d, cl in cac_dong if cl < 0]
            if tang:
                pn = PhieuNhap.objects.create(ma_phieu=self._maPhieu(PhieuNhap, 'PN'), loai='DIEU_CHINH_TANG',
                                              ngay_nhap=now, nhan_vien=nv, trang_thai='DA_XAC_NHAN', ngay_xac_nhan=now)
                for d, cl in tang:
                    t = ton[d.bien_the_id]
                    gia_von = t.gia_von_binh_quan
                    if gia_von <= 0:
                        raise LoiKho(f'{d.bien_the.sku} chưa có giá vốn bình quân để nhập điều chỉnh tăng.')
                    t.nhap(cl, gia_von)  # BR10: nhập theo giá vốn bình quân hiện tại nên bình quân không đổi.
                    ChiTietPhieuNhap.objects.create(phieu_nhap=pn, bien_the_id=d.bien_the_id, so_luong=cl,
                                                    gia_von_don_vi=gia_von, gia_von_binh_quan_sau=t.gia_von_binh_quan)
                ket_qua['phieu_nhap'] = pn
            if giam:
                px = PhieuXuat.objects.create(ma_phieu=self._maPhieu(PhieuXuat, 'PX'), loai='DIEU_CHINH_GIAM',
                                              ngay_xuat=now, tong_gia_von=0, nhan_vien=nv, trang_thai='DA_XAC_NHAN',
                                              ngay_xac_nhan=now)
                tong = Decimal(0)
                for d, cl in giam:
                    gia_von = ton[d.bien_the_id].dieuChinhGiam(-cl)  # BR10: giá vốn bình quân tại thời điểm xuất.
                    px.themDong(d.bien_the, -cl, gia_von)
                    tong += -cl * gia_von
                px.tong_gia_von = tong.quantize(Decimal(1), rounding=ROUND_HALF_UP)
                px.save(update_fields=['tong_gia_von'])
                ket_qua['phieu_xuat'] = px
                if px.tong_gia_von > 0:
                    # BR11: thiếu hụt ghi chi phí hao hụt, một dòng mỗi phiếu (uq_chi_phi_hao_hut_kiem_ke); dòng tự
                    # sinh gắn phieu_kiem_ke_id nên UC22 không sửa/hủy được.
                    ket_qua['chi_phi'] = ChiPhi.objects.create(
                        loai_chi_phi='HAO_HUT', so_tien=px.tong_gia_von, ngay_phat_sinh=timezone.localdate(now),
                        mo_ta=f'Hao hụt kiểm kê {phieu.ma_phieu} (phiếu xuất {px.ma_phieu})', chung_tu=None,
                        nhan_vien=nv, phieu_kiem_ke=phieu)
            transaction.on_commit(lambda: logging.getLogger('forme').info(
                'UC18 b5 duyet ma_phieu=%s nguoi=%s', maPhieu, nv.pk))
        return ket_qua

    @staticmethod
    def _giaiPhongDoKiemKe(phieu, cac_dong, ton, cac_don, nv, now):
        # UC18 A3, TC19, Hình 3.6 "kiểm kê giảm làm thiếu hàng / tonDaGiu −= soLuong" (lát 6.2, người soát chốt
        # 6.1-6.2-tiep): với từng SKU giảm làm tồn đã giữ > tồn thực tế mới, giải phóng NGUYÊN bản ghi GiuHang Đang
        # giữ gắn đơn của SKU đó, giữ sau nhất trước (giu_hang không có created_at -> id giảm dần), tới khi tồn đã giữ
        # ≤ tồn mới. Phân bổ SKU khác của đơn giữ nguyên (UC12 b4 chỉ bổ sung phần thiếu). Không tự giải phóng hàng
        # giữ cho yêu cầu đổi: còn thiếu thì chặn duyệt (BR07 bất biến), hoàn tác toàn bộ.
        from m3_ban_hang.models import DonHang, GiuHang, LichSuTrangThaiDon
        ket_qua = []
        for d, cl in cac_dong:
            t = ton[d.bien_the_id]
            moi = t.ton_thuc_te + cl
            if cl >= 0 or t.ton_da_giu <= moi:
                continue
            for g in (GiuHang.objects.select_for_update().filter(bien_the_id=d.bien_the_id, trang_thai='DANG_GIU',
                                                                 don_hang__isnull=False).order_by('-pk')):
                if t.ton_da_giu <= moi:
                    break
                order = cac_don.get(g.don_hang_id) or DonHang.objects.select_for_update().get(pk=g.don_hang_id)
                if order.trang_thai == 'DANG_CHUAN_BI':
                    # UC18 A2 đã bắt hoàn tất phiếu xuất trước khi đếm; gặp đơn đang chuẩn bị thì chặn, báo.
                    raise LoiKho(f'Đơn {order.ma_don} đang chuẩn bị hàng giữ {d.bien_the.sku}. Hoàn tất xuất kho '
                                 f'hoặc báo thiếu (UC16) trước khi duyệt kiểm kê.')
                g.giaiPhong()
                t.giaiPhong(g.so_luong)
                ly_do = (f'Kiểm kê {phieu.ma_phieu} giảm tồn {d.bien_the.sku} {cl}: giải phóng {g.so_luong} đang giữ '
                         f'(UC18 A3).')[:255]
                if order.trang_thai == 'CHO_XU_LY_NGOAI_LE':
                    # Đã ở ngoại lệ: giữ lý do và mốc 72 giờ của đợt hiện tại, chỉ ghi lịch sử.
                    LichSuTrangThaiDon.objects.create(don_hang=order, trang_thai_cu=order.trang_thai,
                                                      trang_thai_moi=order.trang_thai, ly_do=ly_do,
                                                      nguoi_thuc_hien=nv, thoi_diem=now)
                else:
                    # Mã lý do (Bảng 4.36, người soát chốt câu 2): trả trước đã thu đủ -> DA_TT_THIEU_HANG; còn lại
                    # (mua chịu, trả trước chưa thu đủ) -> THIEU_HANG_KHI_XUAT.
                    ma = ('DA_TT_THIEU_HANG' if order.hinh_thuc_tt == 'TRA_TRUOC' and order.trang_thai_tt == 'DA_THU_DU'
                          else 'THIEU_HANG_KHI_XUAT')
                    order.capNhatLyDo(ma, now)
                    order.chuyenTrangThai('CHO_XU_LY_NGOAI_LE', ly_do, nv)
                ket_qua.append({'ma_don': order.ma_don, 'sku': d.bien_the.sku, 'so_luong': g.so_luong,
                                'ly_do_ngoai_le': order.ly_do_ngoai_le})
                transaction.on_commit(lambda ma_don=order.ma_don, sku=d.bien_the.sku, sl=g.so_luong, ma_lo=order
                                      .ly_do_ngoai_le: logging.getLogger('forme').info(
                    'UC18 A3 giai_phong ma_phieu=%s ma_don=%s sku=%s so_luong=%s ly_do_ngoai_le=%s', phieu.ma_phieu,
                    ma_don, sku, sl, ma_lo))
            if t.ton_da_giu > moi:
                cac_yc = sorted(set(GiuHang.objects.filter(bien_the_id=d.bien_the_id, trang_thai='DANG_GIU',
                                                           yeu_cau_huy_tra__isnull=False)
                                    .values_list('yeu_cau_huy_tra__ma_yeu_cau', flat=True)))
                raise LoiKho(f'Chênh lệch giảm {d.bien_the.sku} (tồn mới {moi}) nhỏ hơn hàng đang giữ cho yêu cầu đổi '
                             f'{", ".join(cac_yc)} ({t.ton_da_giu}). Chưa duyệt được; phiếu giữ Chờ duyệt (UC18 A3).')
        return ket_qua
