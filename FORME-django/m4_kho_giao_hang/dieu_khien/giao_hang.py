"""GiaoHangCtrl: UC13 theo Hình 3.10; lớp biên/adapter không ghi ORM."""
import logging
from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import DataError, IntegrityError, transaction
from django.utils import timezone

from apigateway.quyen import vai_tro_cua
from m1_tai_khoan.models import NhanVien
from tich_hop.van_chuyen import LoiKetNoiVanChuyen
from ..models import PhieuNhap, PhieuXuat, VanDon

log = logging.getLogger('forme')


class LoiGiaoHang(Exception):
    def __init__(self, thong_bao, ket_noi=False):
        super().__init__(thong_bao)
        self.ket_noi = ket_noi  # UC13 A1: lớp biên mở form nhập mã vận đơn thủ công.


def _cat255(text):
    return text if len(text) <= 255 else text[:254] + '…'


class GiaoHangCtrl:
    TRANG_THAI_CAP_NHAT = ('THANH_CONG', 'GIAO_LAI', 'HOAN_HANG')

    def __init__(self, nguoi_dung=None, adapter=None):
        # nguoi_dung None: gọi từ VanChuyenAdapter sau khi đã xác minh chữ ký (Hình 3.10 tt14).
        self.nguoi_dung = nguoi_dung
        self._adapter = adapter

    @property
    def adapter(self):
        if self._adapter is None:
            from tich_hop.van_chuyen import layAdapterVanChuyen
            self._adapter = layAdapterVanChuyen()
        return self._adapter

    def _nhanVien(self):
        if vai_tro_cua(self.nguoi_dung) != 'BAN_HANG':
            raise PermissionDenied
        return NhanVien.objects.get(pk=self.nguoi_dung.pk)

    def layTrangGiaoHang(self):
        # NB-01 tab Giao hàng: đơn Đã xuất kho chờ tạo vận đơn/bàn giao; đơn Đang giao.
        self._nhanVien()
        from m3_ban_hang.models import DonHang
        van_don = {v.don_hang_id: v for v in VanDon.objects.filter(
            don_hang__trang_thai__in=['DA_XUAT', 'DANG_GIAO'])}
        def dong(d):
            return {'don': d, 'van_don': van_don.get(d.pk)}
        qs = DonHang.objects.select_related('khach_hang').order_by('created_at', 'pk')
        return {'cac_don_da_xuat': [dong(d) for d in qs.filter(trang_thai='DA_XUAT')],
                'cac_don_dang_giao': [dong(d) for d in qs.filter(trang_thai='DANG_GIAO')],
                'du_lieu_luc': timezone.now()}

    def _donDaXuat(self, donId):
        from m3_ban_hang.models import DonHang
        order = DonHang.objects.get(pk=donId)
        if order.trang_thai != 'DA_XUAT':
            raise LoiGiaoHang('Chỉ tạo vận đơn cho đơn Đã xuất kho.')
        self._chanChoHoanNhap(order)
        return order

    @staticmethod
    def _chanChoHoanNhap(order):
        # UC14 b4, BR15: yêu cầu hủy sau xuất đã duyệt, kho đang hoàn nhập -> không giao đơn này.
        from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
        if HauBanHangCtrl.dangChoHoanNhap(order):
            raise LoiGiaoHang('Đơn có yêu cầu hủy đã duyệt, đang chờ kho hoàn nhập: không tạo vận đơn, không bàn '
                              'giao (BR15).')

    # UC13 b1–3, Hình 3.10 tt2–8; BR12 một vận đơn chính cho đơn.
    def taoVanDon(self, donId):
        nv = self._nhanVien()
        order = self._donDaXuat(donId)
        old = VanDon.objects.filter(don_hang=order).first()
        if old:
            return old  # BR12: đã có vận đơn chính, không tạo thêm.
        try:
            # tt3 guiYeuCau(diaChi, soKien): gọi ngoài giao dịch, không giữ khóa khi chờ bên ngoài.
            # Số kiện: RPN3 không quy định cách tính; giả lập nhận 1 kiện/đơn (câu hỏi ở BAO-CAO).
            ma = self.adapter.guiYeuCau(order.dia_chi_nhan, order.ten_nguoi_nhan, 1)  # tt4–6.
        except LoiKetNoiVanChuyen:
            # UC13 A1: NV nhập mã vận đơn thủ công.
            raise LoiGiaoHang('Không kết nối được đơn vị vận chuyển. Nhập mã vận đơn thủ công.',
                              ket_noi=True) from None
        return self._luuVanDon(order.pk, ma, nv)

    def taoVanDonThuCong(self, donId, maVanDon):
        # UC13 A1 (bổ sung): mã nhập tay, kiểm tra mã chưa dùng cho đơn khác.
        nv = self._nhanVien()
        maVanDon = (maVanDon or '').strip()
        if not maVanDon:
            raise LoiGiaoHang('Nhập mã vận đơn.')
        self._donDaXuat(donId)
        return self._luuVanDon(donId, maVanDon, nv)

    def _luuVanDon(self, donId, ma, nv):
        from m3_ban_hang.models import DonHang
        try:
            with transaction.atomic():
                order = DonHang.objects.select_for_update().get(pk=donId)
                old = VanDon.objects.select_for_update().filter(don_hang=order).first()
                if old:
                    return old  # BR12.
                if order.trang_thai != 'DA_XUAT':
                    raise LoiGiaoHang('Chỉ tạo vận đơn cho đơn Đã xuất kho.')
                if VanDon.objects.filter(ma_van_don=ma).exists():
                    raise LoiGiaoHang(f'Mã vận đơn {ma} đã dùng cho đơn khác.')  # UC13 A1.
                van_don = VanDon.luu(ma, order, self.adapter.ten_don_vi)  # tt7.
                transaction.on_commit(lambda: log.info('UC13 tao_van_don ma_don=%s ma_van_don=%s nv=%s',
                                                       order.ma_don, ma, nv.pk))
                return van_don  # tt8.
        except IntegrityError:
            raise LoiGiaoHang(f'Mã vận đơn {ma} đã dùng cho đơn khác.') from None

    # UC13 b4, Hình 3.10 tt10–12.
    def banGiao(self, donId):
        nv = self._nhanVien()
        from m3_ban_hang.models import DonHang
        with transaction.atomic():
            order = DonHang.objects.select_for_update().get(pk=donId)
            van_don = VanDon.objects.select_for_update().filter(don_hang=order).first()
            if van_don is None:
                raise LoiGiaoHang('Đơn chưa có vận đơn. Tạo vận đơn trước khi bàn giao.')
            if order.trang_thai == 'DANG_GIAO' and van_don.trang_thai != 'DA_TAO':
                return van_don  # Xác nhận lặp.
            self._chanChoHoanNhap(order)  # Kiểm lại dưới khóa đơn (duyệt hủy khóa đơn trước).
            if order.trang_thai != 'DA_XUAT' or van_don.trang_thai != 'DA_TAO':
                raise LoiGiaoHang('Chỉ bàn giao đơn Đã xuất kho có vận đơn vừa tạo.')
            van_don.capNhatTrangThai('DANG_GIAO')
            order.chuyenTrangThai('DANG_GIAO', f'Bàn giao vận chuyển, vận đơn {van_don.ma_van_don}.', nv)  # tt11.
            return van_don  # tt12.

    # UC13 b5–8, A2–A4; Hình 3.10 tt14–19. Gọi từ VanChuyenAdapter (đã xác minh chữ ký) hoặc NV (A4).
    def capNhatTrangThai(self, maVanDon, trangThai, *, lyDo=None, bangChung=None, donId=None):
        from m3_ban_hang.models import DonHang
        thu_cong = self.nguoi_dung is not None
        nv = self._nhanVien() if thu_cong else None
        if thu_cong:
            # UC13 A4: bắt buộc lý do và bằng chứng.
            lyDo, bangChung = (lyDo or '').strip(), (bangChung or '').strip()
            if not lyDo or not bangChung:
                raise LoiGiaoHang('Cập nhật thủ công cần lý do và bằng chứng.')
        if trangThai not in self.TRANG_THAI_CAP_NHAT:
            raise LoiGiaoHang('Trạng thái cập nhật không hợp lệ.')
        van_don = VanDon.objects.filter(ma_van_don=maVanDon).first()
        if van_don is None:
            raise LoiGiaoHang('Không tìm thấy vận đơn.')
        nguon = 'thủ công' if thu_cong else 'đơn vị vận chuyển'
        ghi_chu = f'Cập nhật thủ công: {lyDo}; bằng chứng: {bangChung}' if thu_cong else None
        if van_don.yeu_cau_huy_tra_id is not None:
            # Webhook dùng chung, phân biệt qua van_don.yeu_cau_huy_tra_id (người soát chốt 5.4 câu 3).
            return self._capNhatVanDonDoi(van_don, trangThai, nv, nguon, lyDo, bangChung)
        if donId is not None and van_don.don_hang_id != donId:
            raise LoiGiaoHang('Vận đơn không thuộc đơn này.')
        try:
            with transaction.atomic():
                # Khóa đơn rồi vận đơn (cùng thứ tự với banGiao), kiểm lại dưới khóa.
                order = DonHang.objects.select_for_update().get(pk=van_don.don_hang_id)
                van_don = VanDon.objects.select_for_update().get(pk=van_don.pk)
                if van_don.trang_thai == trangThai and trangThai in ('THANH_CONG', 'HOAN_HANG'):
                    # TC18 / sự kiện lặp: trả kết quả cũ, không ghi thêm.
                    return self._ketQua(van_don, order, lap_lai=True)
                if van_don.trang_thai in ('THANH_CONG', 'HOAN_HANG') or van_don.trang_thai == 'DA_TAO':
                    # UC13 A4: giữ trạng thái gần nhất đã xác nhận.
                    raise LoiGiaoHang('Vận đơn không ở trạng thái nhận cập nhật này; giữ trạng thái gần nhất.')
                if order.trang_thai != 'DANG_GIAO':
                    raise LoiGiaoHang('Đơn không ở trạng thái Đang giao.')
                now = timezone.now()
                van_don.capNhatTrangThai(trangThai, now)  # tt15.
                if trangThai == 'THANH_CONG':
                    self._ghiNhanGiaoThanhCong(order, now, nv, ghi_chu or f'Giao thành công, vận đơn {maVanDon}.')
                elif trangThai == 'HOAN_HANG':
                    # UC13 A3: Giao thất bại + lệnh nhận hàng HOAN_NHAP nháp gắn phiếu xuất gốc (UC17 ở 5.2).
                    phieu_xuat = PhieuXuat.objects.get(don_hang=order, loai='BAN_HANG')
                    order.chuyenTrangThai('GIAO_THAT_BAI',
                        _cat255(ghi_chu or f'Đơn vị vận chuyển báo hoàn hàng, vận đơn {maVanDon}.'), nv)
                    from .kho import KhoCtrl
                    PhieuNhap.objects.create(ma_phieu=KhoCtrl._maPhieu(PhieuNhap, 'PN'), loai='HOAN_NHAP',
                        ngay_nhap=now, nhan_vien=phieu_xuat.nhan_vien, phieu_xuat_goc=phieu_xuat, trang_thai='NHAP')
                # GIAO_LAI (UC13 A2): đơn vẫn Đang giao; lần cập nhật ghi ở trạng thái vận đơn + log.
                ket_qua = self._ketQua(van_don, order, lap_lai=False)
                transaction.on_commit(lambda: log.info(
                    'UC13 cap_nhat ma_van_don=%s trang_thai=%s nguon=%s nv=%s ly_do=%s bang_chung=%s',
                    maVanDon, trangThai, nguon, nv.pk if nv else None, lyDo, bangChung))
                if trangThai == 'THANH_CONG':
                    # UC13 b8: trang Thông báo đọc lịch sử đơn, dòng log dùng cho vận hành.
                    transaction.on_commit(lambda: log.info('UC13 thong_bao_khach ma_don=%s giao_thanh_cong',
                                                           order.ma_don))
                return ket_qua
        except (IntegrityError, DataError, ValidationError):
            raise LoiGiaoHang('Không lưu được cập nhật giao hàng. Giữ trạng thái gần nhất; thử lại.') from None

    # ------------------------------------------------------------------ lát 5.4: vận đơn giao hàng đổi (UC14 b6, A4)
    def _khoaYeuCauDoi(self, maYeuCau):
        # Thứ tự khóa: đơn -> yêu cầu -> vận đơn (docs/05).
        from m3_ban_hang.models import DonHang
        from m6_hau_ban_hang.models import YeuCauHuyTra
        don_id = YeuCauHuyTra.objects.values_list('don_hang_id', flat=True).get(ma_yeu_cau=maYeuCau)
        order = DonHang.objects.select_for_update().get(pk=don_id)
        return order, YeuCauHuyTra.objects.select_for_update().get(ma_yeu_cau=maYeuCau)

    def taoVanDonDoi(self, maYeuCau, maVanDon=None):
        # UC14 b6 "lập vận đơn đổi" (như UC13 b1–3, Hình 3.10 tt2–8; A1 nhập mã thủ công). Không tính phí, địa chỉ giao
        # theo địa chỉ nhận của đơn (người soát chốt 5.4 câu 3). Gọi đơn vị vận chuyển ngoài giao dịch, không giữ khóa.
        from m6_hau_ban_hang.models import YeuCauHuyTra
        nv = self._nhanVien()
        yc = YeuCauHuyTra.objects.select_related('don_hang').get(ma_yeu_cau=maYeuCau)
        if yc.trang_thai != 'DANG_GIAO_DOI':
            raise LoiGiaoHang('Chỉ lập vận đơn đổi cho yêu cầu Đang giao hàng đổi.')
        old = VanDon.objects.filter(yeu_cau_huy_tra=yc).first()
        if old:
            return old  # Mỗi yêu cầu đổi một vận đơn đổi; hẹn lại giao trên cùng vận đơn (A4).
        if maVanDon is None:
            try:
                ma = self.adapter.guiYeuCau(yc.don_hang.dia_chi_nhan, yc.don_hang.ten_nguoi_nhan, 1)
            except LoiKetNoiVanChuyen:
                raise LoiGiaoHang('Không kết nối được đơn vị vận chuyển. Nhập mã vận đơn thủ công.',
                                  ket_noi=True) from None
        else:
            ma = maVanDon.strip()
            if not ma:
                raise LoiGiaoHang('Nhập mã vận đơn.')
        try:
            with transaction.atomic():
                order, yc = self._khoaYeuCauDoi(maYeuCau)
                old = VanDon.objects.select_for_update().filter(yeu_cau_huy_tra=yc).first()
                if old:
                    return old
                if yc.trang_thai != 'DANG_GIAO_DOI':
                    raise LoiGiaoHang('Chỉ lập vận đơn đổi cho yêu cầu Đang giao hàng đổi.')
                if VanDon.objects.filter(ma_van_don=ma).exists():
                    raise LoiGiaoHang(f'Mã vận đơn {ma} đã dùng cho đơn khác.')
                van_don = VanDon.luu(ma, None, self.adapter.ten_don_vi, yeu_cau_huy_tra=yc)
                transaction.on_commit(lambda: log.info('UC14 b6 tao_van_don_doi ma_yeu_cau=%s ma_van_don=%s nv=%s',
                                                       maYeuCau, ma, nv.pk))
                return van_don
        except IntegrityError:
            raise LoiGiaoHang(f'Mã vận đơn {ma} đã dùng cho đơn khác.') from None

    def banGiaoDoi(self, maYeuCau):
        # UC14 b6, như UC13 b4: bàn giao hàng đổi cho đơn vị vận chuyển (vận đơn đổi Đã tạo -> Đang giao).
        nv = self._nhanVien()
        with transaction.atomic():
            order, yc = self._khoaYeuCauDoi(maYeuCau)
            van_don = VanDon.objects.select_for_update().filter(yeu_cau_huy_tra=yc).first()
            if van_don is None:
                raise LoiGiaoHang('Yêu cầu chưa có vận đơn đổi. Tạo vận đơn trước khi bàn giao.')
            if van_don.trang_thai != 'DA_TAO':
                return van_don  # Xác nhận lặp.
            if yc.trang_thai != 'DANG_GIAO_DOI':
                raise LoiGiaoHang('Chỉ bàn giao hàng đổi của yêu cầu Đang giao hàng đổi.')
            van_don.capNhatTrangThai('DANG_GIAO')
            transaction.on_commit(lambda: log.info('UC14 b6 ban_giao_doi ma_yeu_cau=%s ma_van_don=%s nv=%s',
                                                   maYeuCau, van_don.ma_van_don, nv.pk))
            return van_don

    def _capNhatVanDonDoi(self, van_don, trangThai, nv, nguon, lyDo, bangChung):
        # UC14 b7 (d), A4 qua webhook dùng chung: THANH_CONG -> yêu cầu Hoàn tất, không ghi TRA_HANG (TC32); GIAO_LAI ->
        # giao lại trên cùng vận đơn, yêu cầu giữ Đang giao hàng đổi; HOAN_HANG (khách không nhận) -> lệnh HOAN_NHAP
        # Nháp theo phiếu xuất đổi, yêu cầu giữ Đang giao hàng đổi tới khi thu hồi, kiểm nhận và xử lý xong.
        from m3_ban_hang.models import DonHang
        from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
        from m6_hau_ban_hang.models import YeuCauHuyTra
        try:
            with transaction.atomic():
                don_id = YeuCauHuyTra.objects.values_list('don_hang_id', flat=True).get(pk=van_don.yeu_cau_huy_tra_id)
                order = DonHang.objects.select_for_update().get(pk=don_id)
                yc = YeuCauHuyTra.objects.select_for_update().get(pk=van_don.yeu_cau_huy_tra_id)
                van_don = VanDon.objects.select_for_update().get(pk=van_don.pk)
                if van_don.trang_thai == trangThai and trangThai in ('THANH_CONG', 'HOAN_HANG'):
                    return self._ketQuaDoi(van_don, order, yc, lap_lai=True)  # Sự kiện lặp: kết quả cũ.
                if van_don.trang_thai in ('THANH_CONG', 'HOAN_HANG', 'DA_TAO'):
                    raise LoiGiaoHang('Vận đơn không ở trạng thái nhận cập nhật này; giữ trạng thái gần nhất.')
                if yc.trang_thai != 'DANG_GIAO_DOI':
                    raise LoiGiaoHang('Yêu cầu không ở trạng thái Đang giao hàng đổi.')
                now = timezone.now()
                van_don.capNhatTrangThai(trangThai, now)
                if trangThai == 'THANH_CONG':
                    HauBanHangCtrl.sauGiaoDoiThanhCong(order, yc)
                elif trangThai == 'HOAN_HANG':
                    from .kho import KhoCtrl
                    phieu_xuat = PhieuXuat.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG')
                    PhieuNhap.objects.create(ma_phieu=KhoCtrl._maPhieu(PhieuNhap, 'PN'), loai='HOAN_NHAP',
                                             ngay_nhap=now, nhan_vien=phieu_xuat.nhan_vien, yeu_cau_huy_tra=yc,
                                             phieu_xuat_goc=phieu_xuat, trang_thai='NHAP')
                ma = van_don.ma_van_don
                transaction.on_commit(lambda: log.info(
                    'UC14 cap_nhat_van_don_doi ma_van_don=%s ma_yeu_cau=%s trang_thai=%s nguon=%s nv=%s ly_do=%s '
                    'bang_chung=%s', ma, yc.ma_yeu_cau, trangThai, nguon, nv.pk if nv else None, lyDo, bangChung))
                return self._ketQuaDoi(van_don, order, yc, lap_lai=False)
        except (IntegrityError, DataError, ValidationError):
            raise LoiGiaoHang('Không lưu được cập nhật giao hàng. Giữ trạng thái gần nhất; thử lại.') from None

    @staticmethod
    def _ketQuaDoi(van_don, order, yc, lap_lai):
        return {'ma_van_don': van_don.ma_van_don, 'trang_thai_van_don': van_don.trang_thai,
                'ma_don': order.ma_don, 'trang_thai_don': order.trang_thai, 'ma_yeu_cau': yc.ma_yeu_cau,
                'trang_thai_yeu_cau': yc.trang_thai, 'lap_lai': lap_lai}

    @staticmethod
    def _ghiNhanGiaoThanhCong(order, now, nv, ly_do):
        # Khung critical Hình 3.10 tt16–19, BR14: trong giao dịch của capNhatTrangThai.
        from m5_tai_chinh_cong_no.models import ButToanGhiNhan, KhoanPhaiThu
        phieu_xuat = PhieuXuat.objects.get(don_hang=order, loai='BAN_HANG')
        ngay = timezone.localdate(now)
        order.ghiNhanGiaoThanhCong(now)  # tt16.
        ButToanGhiNhan.tao('BAN_HANG', order.tien_hang, order.tien_chiet_khau, phieu_xuat.tong_gia_von,
                           don_hang=order, ngay_ghi_nhan=ngay)  # tt17.
        if order.hinh_thuc_tt == 'MUA_CHIU':
            # tt18 opt [đơn mua chịu]: đến hạn = ngày giao + so_ngay_no lưu trên đơn.
            KhoanPhaiThu.tao(order, order.tong_thanh_toan, ngay + timedelta(days=order.so_ngay_no), ngay)
        order.chuyenTrangThai('HOAN_THANH', _cat255(ly_do), nv)  # tt19.

    @staticmethod
    def _ketQua(van_don, order, lap_lai):
        from m5_tai_chinh_cong_no.models import ButToanGhiNhan, KhoanPhaiThu
        but_toan = ButToanGhiNhan.objects.filter(don_hang=order, loai='BAN_HANG').first()
        khoan = KhoanPhaiThu.objects.filter(don_hang=order).first()
        return {'ma_van_don': van_don.ma_van_don, 'trang_thai_van_don': van_don.trang_thai,
                'ma_don': order.ma_don, 'trang_thai_don': order.trang_thai, 'lap_lai': lap_lai,
                'but_toan_id': but_toan.pk if but_toan else None, 'khoan_phai_thu_id': khoan.pk if khoan else None}
