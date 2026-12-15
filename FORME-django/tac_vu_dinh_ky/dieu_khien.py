"""TacVuDinhKy (RPN3 Bảng 3.1, mục 4.8; docs/06 mục 6.4). Mỗi việc là một phương thức.

Lát 4.1 thêm việc "Đối soát cổng" cho giao dịch THU; lát 4.4 thêm "Hết hạn giữ hàng và tự hủy 72 giờ". Lát 4.5 thêm
đối soát HOAN vào doi_soat_cong. Lát 4.7 thêm chuyển nợ quá hạn, xét hạng.
"""
import logging

log = logging.getLogger('forme')


class TacVuDinhKy:
    def __init__(self, cong_thanh_toan=None, ngay=None):
        self._cong = cong_thanh_toan
        self._ngay = ngay  # Ngày giả lập cho chuyển nợ quá hạn, xét hạng (--ngay); mặc định hôm nay.

    @property
    def ngay(self):
        from django.utils import timezone
        return self._ngay or timezone.localdate()

    @property
    def cong(self):
        if self._cong is None:
            from tich_hop.cong_thanh_toan import layAdapterCongThanhToan
            self._cong = layAdapterCongThanhToan()
        return self._cong

    def doiSoatCong(self):
        # UC08 A2: giao dịch THU CHO_XAC_MINH -> hỏi lại cổng, tiếp tục từ UC08 b5 (xuLyKetQua).
        # Mỗi giao dịch xử lý trong transaction riêng của ThanhToanCtrl, không gộp cả lô.
        from m5_tai_chinh_cong_no.dieu_khien import LoiThanhToan, ThanhToanCtrl
        from django.conf import settings
        from django.utils import timezone
        from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
        # UC08 A2, Hình 3.15: KHOI_TAO quá BANSI["CHO_KET_QUA_PHUT"] mà chưa nhận kết quả -> CHO_XAC_MINH.
        moc = timezone.now() - settings.BANSI['CHO_KET_QUA_PHUT']
        for gd in GiaoDichThanhToan.objects.filter(loai='THU', trang_thai='KHOI_TAO', thoi_diem__lt=moc).order_by('pk'):
            ThanhToanCtrl(adapter=self.cong).khongNhanKetQua(gd, 'qua_thoi_gian_cho')
        da_xu_ly = 0
        for ma in GiaoDichThanhToan.objects.filter(loai='THU', trang_thai='CHO_XAC_MINH').order_by('pk').values_list(
                'ma_tham_chieu', flat=True):
            ket_qua = self.cong.hoiKetQua(ma)
            if ket_qua is None:
                continue  # Cổng chưa có kết quả: giữ Chờ xác minh, lượt sau hỏi lại.
            try:
                kq = ThanhToanCtrl(adapter=self.cong).xuLyKetQua(ma, ket_qua['so_tien'], ket_qua['chu_ky'],
                                                                 ketQua=ket_qua['ket_qua'])
            except LoiThanhToan as exc:
                log.warning('TacVuDinhKy doi_soat_cong ma_tham_chieu=%s loi=%s', ma, exc)
                continue
            log.info('TacVuDinhKy doi_soat_cong ma_tham_chieu=%s trang_thai=%s', ma, kq['trang_thai'])
            da_xu_ly += 1
        # UC21 A3, TC15 (lát 4.5): HOAN Chờ xác minh -> hỏi lại cổng; chỉ khi cổng xác nhận chưa hoàn (THAT_BAI)
        # mới cho thử lại hoặc hoàn thủ công.
        for ma in GiaoDichThanhToan.objects.filter(loai='HOAN', trang_thai='CHO_XAC_MINH').order_by('pk').values_list(
                'ma_tham_chieu', flat=True):
            ket_qua = self.cong.hoiKetQua(ma)
            if ket_qua is None:
                continue
            try:
                kq = ThanhToanCtrl(adapter=self.cong).xuLyKetQuaHoan(ma, ket_qua['so_tien'], ket_qua['chu_ky'],
                                                                     ketQua=ket_qua['ket_qua'])
            except LoiThanhToan as exc:
                log.warning('TacVuDinhKy doi_soat_cong hoan ma_tham_chieu=%s loi=%s', ma, exc)
                continue
            log.info('TacVuDinhKy doi_soat_cong hoan ma_tham_chieu=%s trang_thai=%s', ma, kq['trang_thai'])
            da_xu_ly += 1
        return da_xu_ly

    def hetHanGiuHang(self):
        # UC12 b1, A5; BR08 (chu kỳ BANSI["CHU_KY_TAC_VU_HET_HAN"] = 15 phút; demo: --lap). Mỗi đơn một transaction
        # riêng trong DatHangCtrl, kiểm lại trạng thái dưới khóa đơn (Bảng 4.37).
        from django.conf import settings
        from django.utils import timezone
        from m3_ban_hang.dieu_khien import DatHangCtrl
        from m3_ban_hang.models import DonHang
        now = timezone.now()
        so_vao_ngoai_le = 0
        for pk in DonHang.objects.filter(hinh_thuc_tt='TRA_TRUOC', trang_thai='CHO_THANH_TOAN', han_giu_hang__lte=now
                                         ).exclude(trang_thai_tt='DA_THU_DU').order_by('han_giu_hang', 'pk'
                                                                                         ).values_list('pk', flat=True):
            so_vao_ngoai_le += DatHangCtrl.hetHanGiuHang(pk)
        so_tu_huy = so_nhac = 0
        han = now - settings.BANSI['THOI_HAN_NGOAI_LE']
        # BR08: mọi đơn ngoại lệ quá 72 giờ – tự hủy (A5) hoặc nhắc NV, quản trị viên.
        for pk in DonHang.objects.filter(trang_thai='CHO_XU_LY_NGOAI_LE', ngay_vao_ngoai_le__lte=han
                                         ).order_by('ngay_vao_ngoai_le', 'pk').values_list('pk', flat=True):
            kq = DatHangCtrl.hetHanNgoaiLe(pk)
            so_tu_huy += kq == 'huy'
            so_nhac += kq == 'nhac'
        log.info('TacVuDinhKy het_han_giu_hang vao_ngoai_le=%s tu_huy=%s nhac=%s', so_vao_ngoai_le, so_tu_huy, so_nhac)
        return so_vao_ngoai_le + so_tu_huy

    def chuyenNoQuaHan(self):
        # Hình 3.16, UC20: KhoanPhaiThu Chưa đến hạn, qua ngày đến hạn, còn số dư -> Quá hạn (hằng ngày, docs/06).
        from m5_tai_chinh_cong_no.dieu_khien import TaiChinhCongNoCtrl
        from m5_tai_chinh_cong_no.models import KhoanPhaiThu
        ngay = self.ngay
        so = 0
        for pk in KhoanPhaiThu.objects.filter(trang_thai='CHUA_DEN_HAN', so_du__gt=0, ngay_den_han__lt=ngay
                                              ).order_by('ngay_den_han', 'pk').values_list('pk', flat=True):
            so += TaiChinhCongNoCtrl.chuyenNoQuaHan(pk, ngay)
        log.info('TacVuDinhKy chuyen_no_qua_han ngay=%s so_khoan=%s', ngay, so)
        return so

    def xetHang(self):
        # UC27 b5, BR04: ngày 1 hằng tháng (lượt đầu tiên trong tháng nếu ngày 1 bị lỡ); mỗi khách một transaction.
        # Chuyển nợ quá hạn chạy trước để điều kiện "không có nợ quá hạn" dùng trạng thái mới nhất.
        from m1_tai_khoan.models import KhachHang
        from m2_san_pham_gia_si.dieu_khien import SanPhamGiaSiCtrl
        ngay = self.ngay
        dem = {}
        for pk in KhachHang.objects.order_by('pk').values_list('pk', flat=True):
            kq = SanPhamGiaSiCtrl.xetHangKhach(pk, ngay)
            if kq:
                dem[kq] = dem.get(kq, 0) + 1
        log.info('TacVuDinhKy xet_hang ngay=%s ket_qua=%s', ngay, dem)
        return dem.get('nang', 0) + dem.get('ha', 0)

    VIEC = {'het_han_giu_hang': 'hetHanGiuHang', 'doi_soat_cong': 'doiSoatCong',
            'chuyen_no_qua_han': 'chuyenNoQuaHan', 'xet_hang': 'xetHang'}

    def chayMotLuot(self, viec=None):
        ket_qua = {}
        for ten, phuong_thuc in self.VIEC.items():
            if viec in (None, ten):
                ket_qua[ten] = getattr(self, phuong_thuc)()
        return ket_qua
