"""ThanhToanCtrl: UC08 (Hình 3.12), UC19 (Hình 3.14a/b). Lớp biên/adapter không ghi ORM."""
import logging
import secrets
from decimal import Decimal, InvalidOperation

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone

from apigateway.quyen import vai_tro_cua
from .models import GiaoDichThanhToan, KhoanPhaiThu

log = logging.getLogger('forme')

DON = 'DON'
KHOAN_PHAI_THU = 'KHOAN_PHAI_THU'


class LoiThanhToan(Exception):
    def __init__(self, thong_bao, ma=''):
        super().__init__(thong_bao)
        self.ma = ma  # 'khong_tim_thay' | 'ket_thuc' | '' – lớp biên chọn mã HTTP.


class ThanhToanCtrl:
    def __init__(self, nguoi_dung=None, adapter=None):
        # nguoi_dung None: gọi từ CongThanhToanAdapter sau khi nhận kết quả (Hình 3.12 tt16) hoặc từ TacVuDinhKy.
        self.nguoi_dung = nguoi_dung
        self._adapter = adapter

    @property
    def adapter(self):
        if self._adapter is None:
            from tich_hop.cong_thanh_toan import layAdapterCongThanhToan
            self._adapter = layAdapterCongThanhToan()
        return self._adapter

    def _khach(self):
        if vai_tro_cua(self.nguoi_dung) != 'KHACH_HANG':
            raise PermissionDenied
        return self.nguoi_dung.khach_hang

    @staticmethod
    def _maThamChieu():
        # BR13: mã tham chiếu duy nhất (uq_giao_dich_ma_tham_chieu); mã do hệ thống sinh cho giao dịch cổng.
        return f'TT{timezone.localdate():%y%m%d}{secrets.token_hex(5).upper()}'

    @staticmethod
    def donDuocThanhToan(order):
        # UC08 tiên quyết, docs/05 5.13: đơn trả trước chưa thu đủ, Chờ thanh toán hoặc ngoại lệ do quá hạn giữ.
        return order.hinh_thuc_tt == 'TRA_TRUOC' and (
            order.trang_thai == 'CHO_THANH_TOAN'
            or (order.trang_thai == 'CHO_XU_LY_NGOAI_LE' and order.ly_do_ngoai_le == 'QUA_HAN_GIU'))

    # ------------------------------------------------------------------ UC08
    # UC08 b1–2, Hình 3.12 tt2–12: xác định số tiền, tạo giao dịch KHOI_TAO, lấy URL trang cổng.
    def taoThanhToan(self, doiTuong, soTien=None):
        from m3_ban_hang.models import DonHang
        khach = self._khach()
        loai, pk = doiTuong
        if loai == DON:
            order = DonHang.objects.get(pk=pk)
            if order.khach_hang_id != khach.pk:
                raise PermissionDenied
            if not self.donDuocThanhToan(order):
                raise LoiThanhToan('Đơn không ở trạng thái được thanh toán.')
            so_tien = order.laySoConPhaiThu()  # tt3–4: soConPhaiThu = tongThanhToan − daThu.
            if so_tien <= 0:
                raise LoiThanhToan('Đơn đã thu đủ.')
            doi = {'don_hang': order}
        elif loai == KHOAN_PHAI_THU:
            khoan = KhoanPhaiThu.objects.get(pk=pk)
            if khoan.khach_hang_id != khach.pk:
                raise PermissionDenied
            so_du = khoan.laySoDu()  # tt5–6.
            # Hình 3.12 ghi chú: kiểm tra 0 < soTien ≤ soDu; sai -> báo lỗi, kết thúc.
            if khoan.trang_thai == 'TAT_TOAN' or soTien is None or not (0 < soTien <= so_du):
                raise LoiThanhToan(f'Số tiền phải lớn hơn 0 và không vượt số dư {so_du:,.0f}'.replace(',', '.') + '.')
            so_tien = soTien
            doi = {'khoan_phai_thu': khoan}
        else:
            raise LoiThanhToan('Đối tượng thanh toán không hợp lệ.')
        with transaction.atomic():
            # tt7 «create» tao(doiTuong, soTien, KHOI_TAO).
            gd = GiaoDichThanhToan.tao(doi, so_tien, 'KHOI_TAO', ma_tham_chieu=self._maThamChieu(),
                                       phuong_thuc='ONLINE')
        url = self.adapter.taoYeuCau(gd)  # tt8–11; ngoài transaction, không giữ khóa khi gọi cổng.
        log.info('UC08 tao_thanh_toan ma_tham_chieu=%s doi_tuong=%s:%s so_tien=%s', gd.ma_tham_chieu, loai, pk, so_tien)
        return url  # tt12; lớp biên chuyển khách sang trang cổng (tt13).

    @staticmethod
    def _khoaDoiTuong(gd):
        # UC08 b6, Hình 3.12 critical: khóa đơn hoặc khoản phải thu trước giao dịch (thứ tự khóa docs/05).
        from m3_ban_hang.models import DonHang
        if gd.don_hang_id:
            return DonHang.objects.select_for_update().get(pk=gd.don_hang_id)
        return KhoanPhaiThu.objects.select_for_update().get(pk=gd.khoan_phai_thu_id)

    @staticmethod
    def _vuotMuc(gd, doi):
        # BR13: đơn còn hiệu lực và khoản phải thu không nhận vượt số còn phải thu; đơn đã hủy không chặn (A6).
        if isinstance(doi, KhoanPhaiThu):
            return doi.trang_thai == 'TAT_TOAN' or gd.so_tien > doi.laySoDu()
        if doi.trang_thai == 'DA_HUY':
            return False
        return gd.so_tien > doi.laySoConPhaiThu()

    @staticmethod
    def _ketQua(gd, lap_lai=False, sai_chu_ky=False):
        return {'ma_tham_chieu': gd.ma_tham_chieu, 'trang_thai': gd.trang_thai, 'so_tien': int(gd.so_tien),
                'lap_lai': lap_lai, 'sai_chu_ky': sai_chu_ky}

    # UC08 b5–6, Hình 3.12 tt16–35: xác minh, chống trùng, ghi một lần trong một giao dịch dữ liệu.
    def xuLyKetQua(self, maThamChieu, soTien, chuKy, *, ketQua):
        so_tien_chuoi = str(soTien or '')
        try:
            so_tien = Decimal(so_tien_chuoi)
        except InvalidOperation:
            so_tien = None
        gd = GiaoDichThanhToan.objects.filter(ma_tham_chieu=maThamChieu, loai='THU').first()
        if gd is None:
            raise LoiThanhToan('Không tìm thấy giao dịch.', ma='khong_tim_thay')
        if gd.trang_thai == 'THANH_CONG':
            return self._ketQua(gd, lap_lai=True)  # UC08 A3, TC09: trả kết quả cũ, không ghi lần hai.
        with transaction.atomic():
            doi = self._khoaDoiTuong(gd)
            gd = GiaoDichThanhToan.objects.select_for_update().get(pk=gd.pk)
            if GiaoDichThanhToan.kiemTraTrung(maThamChieu):  # tt17 kiemTraTrung, kiểm lại dưới khóa.
                return self._ketQua(gd, lap_lai=True)
            if gd.trang_thai not in ('KHOI_TAO', 'CHO_XAC_MINH'):
                # Hình 3.15: THAT_BAI là kết thúc; CAN_DOI_SOAT chỉ do Kế toán quyết (lát 4.8).
                raise LoiThanhToan('Giao dịch đã kết thúc hoặc đang chờ Kế toán đối soát.', ma='ket_thuc')
            chu_ky_dung = gd.xacMinh(chuKy, soTien=so_tien_chuoi, ketQua=ketQua)  # tt17 xacMinh(chuKy).
            if chu_ky_dung and ketQua == 'THAT_BAI':
                gd.capNhat('THAT_BAI')  # UC08 A1, tt20: đơn giữ trạng thái hiện tại, khách thử lại được.
            elif chu_ky_dung and ketQua == 'THANH_CONG' and so_tien == gd.so_tien and not self._vuotMuc(gd, doi):
                gd.capNhat('THANH_CONG')  # tt21.
                self._ghiNhanThu(gd, doi, 'UC08')
            else:
                # UC08 A4, tt19: sai chữ ký hoặc sai số tiền -> CAN_DOI_SOAT, không ghi nhận; Kế toán kiểm tra.
                if gd.trang_thai == 'KHOI_TAO':
                    gd.capNhat('CAN_DOI_SOAT')
                else:
                    # Hình 3.15 không có cạnh CHO_XAC_MINH -> CAN_DOI_SOAT: giữ nguyên, ghi log (người soát chốt,
                    # docs/07 mục 7.6).
                    log.warning('UC08 A4 cho_xac_minh_giu_nguyen ma_tham_chieu=%s', maThamChieu)
                ket_qua = self._ketQua(gd, sai_chu_ky=not chu_ky_dung)
                transaction.on_commit(lambda: log.warning('UC08 can_doi_soat ma_tham_chieu=%s sai_chu_ky=%s',
                                                          maThamChieu, not chu_ky_dung))
                return ket_qua
            trang_thai = gd.trang_thai
            transaction.on_commit(lambda: log.info('UC08 ket_qua ma_tham_chieu=%s trang_thai=%s',
                                                   maThamChieu, trang_thai))
        return self._ketQua(gd)  # tt36 xacNhanDaNhanKetQua.

    def _ghiNhanThu(self, gd, doi, uc, nguoi_thuc_hien=None):
        # Hình 3.12 tt22–35, Hình 3.14b tt6–11: phần chung của UC08 b6 và UC19 b5 sau khi giao dịch THANH_CONG.
        if isinstance(doi, KhoanPhaiThu):
            doi.ghiThu(gd.so_tien)  # tt34–35: giảm soDu; soDu = 0 -> TAT_TOAN.
            return
        order = doi
        if order.trang_thai == 'DA_HUY':
            # UC08 A6 / UC19 A4, tt33: ghi tiền thực nhận, không khôi phục đơn, vào Tiền chờ hoàn.
            order.ghiTienChoHoan(gd.so_tien)
            ma_don = order.ma_don
            transaction.on_commit(lambda: log.info('%s tien_cho_hoan ma_don=%s thong_bao_nv_ban_hang', uc, ma_don))
            return
        da_thu = order.congDaThu(gd.so_tien)  # tt22.
        if da_thu < order.tong_thanh_toan:
            order.capNhatTT('THU_MOT_PHAN')  # tt32, UC19 A3: giữ trạng thái xử lý; chưa đủ điều kiện xuất kho.
            return
        order.capNhatTT('DA_THU_DU')  # tt23.
        self._moDieuKienXuat(order, uc, nguoi_thuc_hien)

    @staticmethod
    def _moDieuKienXuat(order, uc, nguoi_thuc_hien):
        # Hình 3.12 alt [còn hạn giữ] tt24–25 và alt [đã quá hạn giữ] tt26–31 (UC08 A5, UC12 A4, UC19 b5); BR13: chỉ
        # xuất khi thu đủ và giữ đủ hàng. Cùng cơ chế UC12 b4 (DatHangCtrl.thuGiuLai): phân bổ còn hợp lệ giữ nguyên,
        # SKU thiếu tạo GiuHang MỚI với hetHanLuc rỗng (giuLai(hetHanLuc = null)), không kích hoạt lại lịch sử.
        from django.utils import timezone
        from m3_ban_hang.dieu_khien import DatHangCtrl
        if not (order.trang_thai == 'CHO_THANH_TOAN'
                or (order.trang_thai == 'CHO_XU_LY_NGOAI_LE' and order.ly_do_ngoai_le == 'QUA_HAN_GIU')):
            return
        thieu = DatHangCtrl.thuGiuLai(order, None)  # tt24 boHanGiu / tt26–29 giuLai(hetHanLuc = null).
        ma_don = order.ma_don
        if not thieu:
            order.han_giu_hang = None
            order.ngay_vao_ngoai_le = None
            order.save(update_fields=['han_giu_hang', 'ngay_vao_ngoai_le'])
            order.chuyenTrangThai('SAN_SANG_XUAT', 'Đã thu đủ', nguoi_thuc_hien)  # tt25 / tt30.
            return
        # tt31: thiếu hàng -> ở lại (hoặc vào) Chờ xử lý ngoại lệ với lý do DA_TT_THIEU_HANG; NV xử lý theo UC12.
        order.capNhatLyDo('DA_TT_THIEU_HANG', order.ngay_vao_ngoai_le or timezone.now())
        order.chuyenTrangThai('CHO_XU_LY_NGOAI_LE', 'Đã thanh toán nhưng thiếu hàng: ' + DatHangCtrl._chuoiThieu(thieu)[:200],
                              nguoi_thuc_hien)
        transaction.on_commit(lambda: log.warning('%s A5 da_tt_thieu_hang ma_don=%s thong_bao_nv_ban_hang', uc, ma_don))

    def khongNhanKetQua(self, gd, ly_do):
        # UC08 A2, Hình 3.15 Khởi tạo -> Chờ xác minh "không nhận được kết quả". Hai lối vào: khách quay về trang
        # kết quả khi giao dịch còn KHOI_TAO, hoặc TacVuDinhKy thấy KHOI_TAO quá BANSI["CHO_KET_QUA_PHUT"] (docs/07 7.6).
        with transaction.atomic():
            self._khoaDoiTuong(gd)
            gd = GiaoDichThanhToan.objects.select_for_update().get(pk=gd.pk)
            if gd.trang_thai != 'KHOI_TAO':
                return False  # Kết quả đã về trong lúc chờ khóa: giữ trạng thái kết quả.
            gd.capNhat('CHO_XAC_MINH')
            ma = gd.ma_tham_chieu
            transaction.on_commit(lambda: log.info('UC08 A2 cho_xac_minh ma_tham_chieu=%s ly_do=%s', ma, ly_do))
        return True

    # Hình 3.12 tt39–42: khách về trang kết quả, Ctrl đọc trạng thái giao dịch.
    def layKetQua(self, maGiaoDich):
        khach = self._khach()
        gd = GiaoDichThanhToan.objects.select_related('don_hang', 'khoan_phai_thu__don_hang').get(
            ma_tham_chieu=maGiaoDich, loai='THU')
        chu = gd.don_hang.khach_hang_id if gd.don_hang_id else gd.khoan_phai_thu.khach_hang_id
        if chu != khach.pk:
            raise PermissionDenied
        if gd.layTrangThai() == 'KHOI_TAO':
            # UC08 A2: khách đã về từ cổng mà hệ thống chưa nhận kết quả -> CHO_XAC_MINH; tác vụ đối soát hỏi lại.
            self.khongNhanKetQua(gd, 'khach_quay_ve')
            gd = GiaoDichThanhToan.objects.select_related('don_hang', 'khoan_phai_thu__don_hang').get(pk=gd.pk)
        don = gd.don_hang or gd.khoan_phai_thu.don_hang
        con_lai = gd.don_hang.laySoConPhaiThu() if gd.don_hang_id else gd.khoan_phai_thu.laySoDu()
        return {'giao_dich': gd, 'don': don, 'con_lai': con_lai,
                'la_tra_no': gd.khoan_phai_thu_id is not None,
                'thu_lai': gd.trang_thai == 'THAT_BAI' and gd.don_hang_id and self.donDuocThanhToan(gd.don_hang)}

    # ------------------------------------------------------------------ UC19
    def _keToan(self):
        from m1_tai_khoan.models import NhanVien
        if vai_tro_cua(self.nguoi_dung) != 'KE_TOAN':
            raise PermissionDenied  # UC19 tiên quyết: quyền tài chính.
        return NhanVien.objects.get(pk=self.nguoi_dung.pk)

    @staticmethod
    def maDoiTuong(doi):
        return f'{DON}-{doi.pk}' if not isinstance(doi, KhoanPhaiThu) else f'{KHOAN_PHAI_THU}-{doi.pk}'

    @staticmethod
    def docMaDoiTuong(ma):
        loai, _, pk = (ma or '').rpartition('-')
        if loai not in (DON, KHOAN_PHAI_THU) or not pk.isdigit():
            raise LoiThanhToan('Chưa chọn đơn hoặc khoản phải thu.')
        return loai, int(pk)

    def layTrangGhiThu(self, tuKhoa=''):
        # UC19 b1: đơn trả trước chưa thu đủ, khoản phải thu còn số dư, hoặc đơn đã hủy có khoản tiền thực nhận cần
        # ghi vào Tiền chờ hoàn (A4, TC33): mọi đơn trả trước Đã hủy được chọn, không chặn bởi số còn phải thu.
        # Q3 (docs/07): danh sách giao dịch CAN_DOI_SOAT đặt trên NB-03 cùng các nút Xác nhận / Từ chối.
        from django.db.models import Q
        from m3_ban_hang.models import DonHang
        self._keToan()
        loc = Q()
        if tuKhoa:
            loc = Q(ma_don__icontains=tuKhoa) | Q(khach_hang__ten_cua_hang__icontains=tuKhoa)
        cac_doi_tuong = []
        for order in DonHang.objects.filter(loc, hinh_thuc_tt='TRA_TRUOC').select_related('khach_hang').order_by(
                'created_at', 'pk'):
            if order.trang_thai == 'DA_HUY':
                cac_doi_tuong.append({'ma': self.maDoiTuong(order), 'don': order, 'loai': 'Đơn đã hủy (Tiền chờ hoàn)',
                                      'con_lai': None, 'khach': order.khach_hang})
                continue
            con = order.laySoConPhaiThu()
            if con > 0:
                cac_doi_tuong.append({'ma': self.maDoiTuong(order), 'don': order, 'loai': 'Đơn trả trước',
                                      'con_lai': con, 'khach': order.khach_hang})
        loc_kpt = Q()
        if tuKhoa:
            loc_kpt = Q(don_hang__ma_don__icontains=tuKhoa) | Q(khach_hang__ten_cua_hang__icontains=tuKhoa)
        for khoan in KhoanPhaiThu.objects.filter(loc_kpt, so_du__gt=0).select_related(
                'don_hang', 'khach_hang').order_by('ngay_den_han', 'pk'):
            cac_doi_tuong.append({'ma': self.maDoiTuong(khoan), 'don': khoan.don_hang, 'loai': 'Khoản phải thu',
                                  'con_lai': khoan.so_du, 'khach': khoan.khach_hang})
        # Lát 4.8: THU và HOAN Cần đối soát; Xác nhận / Từ chối (xacNhanDoiSoat, tuChoiDoiSoat).
        can_doi_soat = list(GiaoDichThanhToan.objects.filter(trang_thai='CAN_DOI_SOAT').select_related(
            'don_hang', 'khoan_phai_thu__don_hang', 'de_nghi_hoan_tien__don_hang').order_by('thoi_diem', 'pk'))
        return {'cac_doi_tuong': cac_doi_tuong, 'can_doi_soat': can_doi_soat, 'du_lieu_luc': timezone.now()}

    @staticmethod
    def _kiemChungTu(tep):
        # UC19 b3, A2: bắt buộc chứng từ; ảnh JPEG/PNG/WebP hoặc PDF, tối đa như ảnh sản phẩm (lát 1.3).
        import warnings
        from io import BytesIO
        from django.conf import settings
        from PIL import Image, UnidentifiedImageError
        if not tep:
            raise LoiThanhToan('Thiếu chứng từ.', ma='chung_tu')
        gioi_han = settings.GIOI_HAN_ANH_SAN_PHAM
        if tep.size > gioi_han:
            raise LoiThanhToan('Chứng từ vượt quá 5 MiB.', ma='chung_tu')
        tep.seek(0)
        dau = tep.read(5)
        tep.seek(0)
        if dau == b'%PDF-':
            return tep.read(), '.pdf'
        try:
            with warnings.catch_warnings():
                warnings.simplefilter('error', Image.DecompressionBombWarning)
                with Image.open(tep) as img:
                    fmt = img.format
                    if fmt not in {'JPEG', 'PNG', 'WEBP'}:
                        raise ValueError
                    img.verify()
                tep.seek(0)
                with Image.open(tep) as img:
                    img.load()
                    out = BytesIO()
                    img.save(out, format=fmt)
            data = out.getvalue()
            if len(data) > gioi_han:
                raise ValueError
            return data, {'JPEG': '.jpg', 'PNG': '.png', 'WEBP': '.webp'}[fmt]
        except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError,
                Image.DecompressionBombWarning):
            raise LoiThanhToan('Chứng từ không hợp lệ. Chỉ nhận ảnh JPEG, PNG, WebP hoặc tệp PDF.',
                               ma='chung_tu') from None

    @staticmethod
    def _thoiDiemThu(ngayThu):
        # UC19 b2 "ngày thu" lưu vào giao_dich_thanh_toan.thoi_diem: RPN3 Bảng 5.14 tính công nợ tại ngày D theo
        # thoi_diem của khoản thu. Ngày thu hôm nay lấy giờ hiện tại; ngày khác lấy 00:00 giờ địa phương.
        from datetime import datetime, time
        if ngayThu == timezone.localdate():
            return timezone.now()
        return timezone.make_aware(datetime.combine(ngayThu, time.min))

    # UC19 b3–5, Hình 3.14a tt2 ghiThu(đối tượng, số tiền, mã tham chiếu) -> Hình 3.14b tt3–12.
    def ghiThu(self, doiTuong, soTien, maThamChieu, *, phuongThuc, ngayThu, chungTu):
        import uuid
        from django.conf import settings
        from django.db import IntegrityError
        from m3_ban_hang.models import DonHang
        nv = self._keToan()
        ma = (maThamChieu or '').strip()
        if not ma:
            raise LoiThanhToan('Thiếu mã tham chiếu.')
        cu = GiaoDichThanhToan.objects.filter(ma_tham_chieu=ma).first()
        if cu is not None and cu.trang_thai == 'THANH_CONG':
            return {'da_ghi': True, 'giao_dich': cu}  # UC19 A1: hiển thị giao dịch đã ghi, không ghi lại.
        if soTien is None or soTien <= 0:
            raise LoiThanhToan('Số tiền phải lớn hơn 0.')  # UC19 A2.
        if phuongThuc not in ('CHUYEN_KHOAN', 'TIEN_MAT'):
            raise LoiThanhToan('Phương thức không hợp lệ.')
        du_lieu_tep, duoi = self._kiemChungTu(chungTu)  # UC19 A2.
        loai, pk = doiTuong
        thu_muc = settings.THU_MUC_CHUNG_TU
        thu_muc.mkdir(parents=True, exist_ok=True)
        ten_tep = f'{uuid.uuid4().hex}{duoi}'
        duong_dan = thu_muc / ten_tep
        duong_dan.write_bytes(du_lieu_tep)
        try:
            with transaction.atomic():
                # Hình 3.14b tt4: khóa đơn hoặc khoản phải thu, đọc trạng thái và số đã thu / số dư.
                if loai == DON:
                    doi = DonHang.objects.select_for_update().get(pk=pk)
                    if doi.hinh_thuc_tt != 'TRA_TRUOC':
                        raise LoiThanhToan('Chỉ ghi thu cho đơn trả trước hoặc khoản phải thu.')
                elif loai == KHOAN_PHAI_THU:
                    doi = KhoanPhaiThu.objects.select_for_update().get(pk=pk)
                else:
                    raise LoiThanhToan('Chưa chọn đơn hoặc khoản phải thu.')
                if GiaoDichThanhToan.kiemTraTrung(ma):  # tt3 kiemTraTrung, kiểm lại dưới khóa (A1).
                    duong_dan.unlink(missing_ok=True)
                    return {'da_ghi': True, 'giao_dich': GiaoDichThanhToan.objects.get(ma_tham_chieu=ma)}
                if GiaoDichThanhToan.objects.filter(ma_tham_chieu=ma).exists():
                    raise LoiThanhToan('Mã tham chiếu đã thuộc một giao dịch khác chưa thành công.')
                # Hình 3.14b break: vượt mức của đối tượng còn hiệu lực -> rollback, trả lỗi (BR13).
                if self._vuotMuc(GiaoDichThanhToan(so_tien=soTien), doi):
                    con = doi.laySoDu() if isinstance(doi, KhoanPhaiThu) else doi.laySoConPhaiThu()
                    ten = 'số dư' if isinstance(doi, KhoanPhaiThu) else 'số còn phải thu'
                    raise LoiThanhToan(f'Số tiền vượt {ten} {con:,.0f}'.replace(',', '.') + '.')
                khoa = {'khoan_phai_thu': doi} if isinstance(doi, KhoanPhaiThu) else {'don_hang': doi}
                gd = GiaoDichThanhToan.tao(khoa, soTien, 'THANH_CONG', ma_tham_chieu=ma, phuong_thuc=phuongThuc,
                                           chung_tu=f'chung_tu/{ten_tep}', nguoi_xac_nhan=nv,
                                           thoi_diem=self._thoiDiemThu(ngayThu))  # tt5 tao(THU, THANH_CONG, …).
                self._ghiNhanThu(gd, doi, 'UC19', nv)  # tt6–11.
                con_lai = doi.laySoDu() if isinstance(doi, KhoanPhaiThu) else doi.laySoConPhaiThu()
                transaction.on_commit(lambda: log.info('UC19 ghi_thu ma_tham_chieu=%s doi_tuong=%s:%s so_tien=%s '
                                                       'nguoi_xac_nhan=%s', ma, loai, pk, soTien, nv.pk))
        except IntegrityError:
            duong_dan.unlink(missing_ok=True)
            cu = GiaoDichThanhToan.objects.filter(ma_tham_chieu=ma, trang_thai='THANH_CONG').first()
            if cu is not None:
                return {'da_ghi': True, 'giao_dich': cu}  # A1 khi hai người ghi cùng mã đồng thời.
            raise LoiThanhToan('Mã tham chiếu đã tồn tại.') from None
        except BaseException:
            duong_dan.unlink(missing_ok=True)
            raise
        return {'da_ghi': False, 'giao_dich': gd, 'con_lai': con_lai}  # tt12: commit; trả kết quả.


    # ------------------------------------------------------------------ UC21 (lát 4.5)
    # FormHoanTien (NB-03 "Đề nghị hoàn tiền"). docs/03: duyetHoanTien, tuChoiHoanTien, thucHienHoan (bổ sung).
    HOAN_TINH = ('THANH_CONG', 'KHOI_TAO', 'CHO_XAC_MINH', 'CAN_DOI_SOAT')  # UC21 b3: không gồm Thất bại.

    @staticmethod
    def _thuCuaDon(order):
        # UC21 b2: giao dịch THU Thành công của đơn, trực tiếp hoặc qua khoản phải thu; mới nhất trước (b3).
        from django.db.models import Q
        return GiaoDichThanhToan.objects.filter(Q(don_hang=order) | Q(khoan_phai_thu__don_hang=order), loai='THU',
                                                trang_thai='THANH_CONG').order_by('-thoi_diem', '-pk')

    @staticmethod
    def _tong(qs):
        from django.db.models import Sum
        return qs.aggregate(t=Sum('so_tien'))['t'] or Decimal(0)

    @classmethod
    def daHoanTheoDeNghi(cls, deNghi, trangThai=None):
        # UC21 b3 (a): Σ HOAN thuộc đề nghị (Thành công, Khởi tạo, Chờ xác minh, Cần đối soát).
        return cls._tong(GiaoDichThanhToan.objects.filter(loai='HOAN', de_nghi_hoan_tien=deNghi,
                                                          trang_thai__in=trangThai or cls.HOAN_TINH))

    @classmethod
    def daHoanTheoGoc(cls, thuGoc):
        # UC21 b3 (b): Σ HOAN trỏ đến THU gốc qua mọi đề nghị.
        return cls._tong(GiaoDichThanhToan.objects.filter(loai='HOAN', giao_dich_goc=thuGoc,
                                                          trang_thai__in=cls.HOAN_TINH))

    @classmethod
    def tongNghiaVu(cls, order):
        # UC21 b2, A4, BR13: Σ so_tien đề nghị Chờ duyệt, Đã duyệt, Đã hoàn của đơn (mỗi đề nghị đúng một lần);
        # không cộng giao dịch HOAN.
        from m6_hau_ban_hang.models import DeNghiHoanTien
        return cls._tong(DeNghiHoanTien.objects.filter(don_hang=order,
                                                       trang_thai__in=['CHO_DUYET', 'DA_DUYET', 'DA_HOAN']))

    @staticmethod
    def _vuotNghiaVuYeuCau(d):
        from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
        return HauBanHangCtrl.vuotNghiaVuYeuCau(d.yeu_cau_huy_tra)

    @classmethod
    def vuotMucDuocHoan(cls, order):
        # UC21 A1: tổng nghĩa vụ hoàn vượt tổng THU Thành công -> các đề nghị Chờ duyệt của đơn cần NV lập xem lại.
        # Dẫn xuất lúc hiển thị, không lưu cột (Bảng 5.14).
        return cls.tongNghiaVu(order) > cls._tong(cls._thuCuaDon(order))

    def _layDeNghiKhoa(self, deNghiId):
        # Bảng 4.37 "Nhiều đề nghị hoàn trên cùng đơn": khóa đơn rồi đề nghị.
        from m3_ban_hang.models import DonHang
        from m6_hau_ban_hang.models import DeNghiHoanTien
        don_id = DeNghiHoanTien.objects.values_list('don_hang_id', flat=True).get(pk=deNghiId)
        order = DonHang.objects.select_for_update().get(pk=don_id)
        return order, DeNghiHoanTien.objects.select_for_update().select_related('nguoi_lap').get(pk=deNghiId)

    def layDanhSachHoanTien(self):
        # UC21 kích hoạt: Kế toán mở danh sách đề nghị; kèm Tiền chờ hoàn chỉ đọc (Q2).
        from m3_ban_hang.dieu_khien import DatHangCtrl
        from m6_hau_ban_hang.models import DeNghiHoanTien
        self._keToan()
        thu_tu = {'CHO_DUYET': 0, 'DA_DUYET': 1, 'DA_HOAN': 2, 'TU_CHOI': 3}
        cac = list(DeNghiHoanTien.objects.select_related('don_hang__khach_hang', 'nguoi_lap', 'nguoi_duyet'))
        cac.sort(key=lambda d: (thu_tu[d.trang_thai], -d.pk))
        vuot = {}
        for d in cac:
            if d.trang_thai == 'CHO_DUYET' and d.don_hang_id not in vuot:
                vuot[d.don_hang_id] = self.vuotMucDuocHoan(d.don_hang)
        return {'cac_de_nghi': [{'de_nghi': d, 'da_hoan': self.daHoanTheoDeNghi(d, ('THANH_CONG',)),
                                 'vuot_muc': d.trang_thai == 'CHO_DUYET' and vuot[d.don_hang_id]} for d in cac],
                'tien_cho_hoan': DatHangCtrl.danhSachTienChoHoan(), 'du_lieu_luc': timezone.now()}

    # UC21 b1: đơn, nguồn phát sinh, người lập, số tiền đề nghị, các THU gốc và số đã hoàn trước đó.
    def xemDeNghiHoan(self, deNghiId):
        from m6_hau_ban_hang.models import DeNghiHoanTien
        nv = self._keToan()
        d = DeNghiHoanTien.objects.select_related('don_hang__khach_hang', 'nguoi_lap', 'nguoi_duyet').get(pk=deNghiId)
        cac_goc = [{'thu': g, 'da_hoan': self.daHoanTheoGoc(g), 'con': g.so_tien - self.daHoanTheoGoc(g)}
                   for g in self._thuCuaDon(d.don_hang)]
        con = d.so_tien - self.daHoanTheoDeNghi(d)
        goc_tiep = next((g for g in cac_goc if g['con'] > 0), None)
        cac_hoan = list(GiaoDichThanhToan.objects.filter(loai='HOAN', de_nghi_hoan_tien=d).select_related(
            'giao_dich_goc').order_by('thoi_diem', 'pk'))
        return {'de_nghi': d, 'don': d.don_hang, 'cac_goc': cac_goc, 'cac_hoan': cac_hoan,
                'da_hoan': self.daHoanTheoDeNghi(d, ('THANH_CONG',)), 'con_duoc_hoan': max(Decimal(0), con),
                'goc_tiep': goc_tiep, 'so_tien_tiep': min(con, goc_tiep['con']) if goc_tiep and con > 0 else 0,
                'tong_thu': self._tong(self._thuCuaDon(d.don_hang)), 'tong_nghia_vu': self.tongNghiaVu(d.don_hang),
                'tu_duyet': d.nguoi_lap_id == nv.pk, 'du_lieu_luc': timezone.now(),
                'vuot_muc': d.trang_thai == 'CHO_DUYET' and self.vuotMucDuocHoan(d.don_hang)}

    # UC21 b2, A1, A4: duyệt (Kế toán, khác người lập; tổng nghĩa vụ ≤ tổng THU Thành công của đơn).
    def duyetHoanTien(self, deNghiId):
        nv = self._keToan()  # A1: không có vai trò Kế toán -> chặn.
        vuot = None
        with transaction.atomic():
            order, d = self._layDeNghiKhoa(deNghiId)
            if d.trang_thai != 'CHO_DUYET':
                raise LoiThanhToan('Chỉ duyệt đề nghị đang Chờ duyệt.')
            if d.nguoi_lap_id == nv.pk:
                raise LoiThanhToan('Người duyệt phải khác người lập đề nghị (UC21 A1).')  # ck_de_nghi_hoan_tach_nhiem.
            tong_thu = self._tong(self._thuCuaDon(order))
            nghia_vu = self.tongNghiaVu(order)  # Gồm đề nghị đang xét đúng một lần (đang Chờ duyệt).
            if nghia_vu > tong_thu:
                vuot = (order.ma_don, d.nguoi_lap_id, nghia_vu, tong_thu)
            elif d.yeu_cau_huy_tra_id and self._vuotNghiaVuYeuCau(d):
                # UC21 b2, Bảng 4.37: tổng đề nghị của yêu cầu không vượt nghĩa vụ hoàn đã chốt của yêu cầu.
                from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
                yc = d.yeu_cau_huy_tra
                vuot = (order.ma_don, d.nguoi_lap_id, HauBanHangCtrl.tongDeNghi(yc), HauBanHangCtrl.nghiaVuHoan(yc),
                        yc.ma_yeu_cau)
            else:
                d.trang_thai = 'DA_DUYET'
                d.nguoi_duyet = nv
                d.ngay_duyet = timezone.now()  # b2: ghi người và thời điểm duyệt trong cùng giao dịch.
                d.save(update_fields=['trang_thai', 'nguoi_duyet', 'ngay_duyet'])
                transaction.on_commit(lambda: log.info('UC21 duyet de_nghi=%s nguoi_duyet=%s', deNghiId, nv.pk))
        if vuot:
            # A1: vượt mức được hoàn -> chặn (không đổi gì), trả đề nghị về người lập xem lại (thông báo theo Q4: log).
            ma, lap, nghia_vu, tong_thu = vuot[:4]
            log.warning('UC21 A1 vuot_muc ma_don=%s de_nghi=%s tra_ve_nguoi_lap=%s', ma, deNghiId, lap)
            if len(vuot) == 5:
                raise LoiThanhToan(f'Tổng đề nghị của yêu cầu {vuot[4]} {nghia_vu:,.0f} đ vượt nghĩa vụ hoàn đã chốt '
                                   f'{tong_thu:,.0f} đ. '.replace(',', '.') + 'Đề nghị trả về người lập để xem lại.')
            raise LoiThanhToan(f'Tổng nghĩa vụ hoàn {nghia_vu:,.0f} đ vượt tổng đã thu {tong_thu:,.0f} đ. '
                               .replace(',', '.') + 'Đề nghị trả về người lập để xem lại.')
        return d

    # UC21 A5: chỉ từ chối đề nghị Chờ duyệt, chưa thực hiện hoàn; ghi lý do (log – de_nghi không có cột lý do).
    def tuChoiHoanTien(self, deNghiId, lyDo):
        nv = self._keToan()
        ly_do = (lyDo or '').strip()
        if not ly_do:
            raise LoiThanhToan('Nhập lý do từ chối.')
        with transaction.atomic():
            order, d = self._layDeNghiKhoa(deNghiId)
            if d.trang_thai != 'CHO_DUYET':
                raise LoiThanhToan('Chỉ từ chối đề nghị đang Chờ duyệt (UC21 A5).')
            if d.nguoi_lap_id == nv.pk:
                raise LoiThanhToan('Người duyệt phải khác người lập đề nghị (UC21 A1).')
            d.trang_thai = 'TU_CHOI'
            d.nguoi_duyet = nv
            d.ngay_duyet = timezone.now()
            d.save(update_fields=['trang_thai', 'nguoi_duyet', 'ngay_duyet'])
            transaction.on_commit(lambda: log.info('UC21 A5 tu_choi de_nghi=%s nguoi=%s ly_do=%s', deNghiId, nv.pk,
                                                   ly_do))
        return d

    @staticmethod
    def _maHoan():
        return f'HT{timezone.localdate():%y%m%d}{secrets.token_hex(5).upper()}'

    # UC21 b3–5, A2–A4: mỗi lần thực hiện tạo một HOAN mới cho THU gốc mới nhất còn được hoàn.
    def thucHienHoan(self, deNghiId, *, maThamChieu='', chungTu=None):
        import uuid
        from django.conf import settings
        from django.db import IntegrityError
        nv = self._keToan()
        thong_tin = self.xemDeNghiHoan(deNghiId)
        goc_xem = thong_tin['goc_tiep']
        thu_cong = goc_xem is not None and goc_xem['thu'].phuong_thuc != 'ONLINE'
        duong_dan = None
        ma = (maThamChieu or '').strip()
        if thu_cong:
            # b4: thu gốc chuyển khoản/tiền mặt -> Kế toán chuyển tiền ngoài hệ thống, nhập mã tham chiếu và chứng từ.
            if not ma:
                raise LoiThanhToan('Nhập mã tham chiếu chuyển tiền hoàn.')
            du_lieu_tep, duoi = self._kiemChungTu(chungTu)
            thu_muc = settings.THU_MUC_CHUNG_TU
            thu_muc.mkdir(parents=True, exist_ok=True)
            ten_tep = f'{uuid.uuid4().hex}{duoi}'
            duong_dan = thu_muc / ten_tep
            duong_dan.write_bytes(du_lieu_tep)
        try:
            with transaction.atomic():
                order, d = self._layDeNghiKhoa(deNghiId)
                if d.trang_thai != 'DA_DUYET':
                    raise LoiThanhToan('Chỉ thực hiện hoàn cho đề nghị Đã duyệt.')
                if GiaoDichThanhToan.objects.filter(loai='HOAN', de_nghi_hoan_tien=d,
                                                    trang_thai__in=['KHOI_TAO', 'CHO_XAC_MINH']).exists():
                    # A3, TC15: chưa đối soát xong thì không được hoàn lại.
                    raise LoiThanhToan('Có giao dịch hoàn đang chờ xác minh. Chờ đối soát xác nhận chưa hoàn rồi mới '
                                       'thử lại.')
                con = d.so_tien - self.daHoanTheoDeNghi(d)  # (a), A4: lần thử lại chỉ phần chưa hoàn.
                if con <= 0:
                    raise LoiThanhToan('Đề nghị không còn phần được hoàn.')
                cac_goc = list(self._thuCuaDon(order).select_for_update(of=('self',)))
                goc = next((g for g in cac_goc if g.so_tien - self.daHoanTheoGoc(g) > 0), None)  # Mới nhất trước.
                if goc is None:
                    raise LoiThanhToan('Không còn khoản thu gốc nào được hoàn.')
                if (goc.phuong_thuc != 'ONLINE') != thu_cong:
                    raise LoiThanhToan('Khoản thu gốc đã thay đổi. Tải lại trang rồi thử lại.')
                x = min(con, goc.so_tien - self.daHoanTheoGoc(goc))
                # Kiểm riêng (a) và (b) trước khi ghi HOAN số tiền x.
                if self.daHoanTheoDeNghi(d) + x > d.so_tien or self.daHoanTheoGoc(goc) + x > goc.so_tien:
                    raise LoiThanhToan('Số tiền hoàn vượt giới hạn của đề nghị hoặc khoản thu gốc.')
                if thu_cong:
                    if GiaoDichThanhToan.objects.filter(ma_tham_chieu=ma).exists():
                        raise LoiThanhToan('Mã tham chiếu đã tồn tại.')  # BR13.
                    hoan = GiaoDichThanhToan.objects.create(
                        ma_tham_chieu=ma, loai='HOAN', phuong_thuc=goc.phuong_thuc, so_tien=x, trang_thai='THANH_CONG',
                        de_nghi_hoan_tien=d, giao_dich_goc=goc, chung_tu=f'chung_tu/{ten_tep}', nguoi_xac_nhan=nv,
                        thoi_diem=timezone.now())
                    self._sauHoanThanhCong(d, order)
                else:
                    # b3: phần thu online gửi yêu cầu hoàn tới cổng; HOAN Khởi tạo ghi trước, gọi cổng sau commit.
                    hoan = GiaoDichThanhToan.objects.create(
                        ma_tham_chieu=self._maHoan(), loai='HOAN', phuong_thuc='ONLINE', so_tien=x,
                        trang_thai='KHOI_TAO', de_nghi_hoan_tien=d, giao_dich_goc=goc, nguoi_xac_nhan=nv,
                        thoi_diem=timezone.now())
                transaction.on_commit(lambda: log.info('UC21 thuc_hien_hoan de_nghi=%s hoan=%s so_tien=%s goc=%s',
                                                       deNghiId, hoan.ma_tham_chieu, hoan.so_tien,
                                                       hoan.giao_dich_goc.ma_tham_chieu))
        except IntegrityError:
            if duong_dan:
                duong_dan.unlink(missing_ok=True)
            raise LoiThanhToan('Mã tham chiếu đã tồn tại.') from None
        except BaseException:
            if duong_dan:
                duong_dan.unlink(missing_ok=True)
            raise
        if hoan.trang_thai == 'KHOI_TAO':
            ket_qua = self.adapter.yeuCauHoanTien(hoan.ma_tham_chieu, hoan.giao_dich_goc.ma_tham_chieu, hoan.so_tien)
            if ket_qua is None:
                self._hoanKhongNhanKetQua(hoan)  # A3, TC15.
            else:
                self.xuLyKetQuaHoan(hoan.ma_tham_chieu, ket_qua['so_tien'], ket_qua['chu_ky'],
                                    ketQua=ket_qua['ket_qua'])
            hoan.refresh_from_db()
        return hoan

    def _hoanKhongNhanKetQua(self, hoan):
        # UC21 A3: lỗi kết nối, quá thời gian -> HOAN Chờ xác minh; tác vụ đối soát hỏi lại cổng.
        from m6_hau_ban_hang.models import DeNghiHoanTien
        with transaction.atomic():
            order, _ = self._layDeNghiKhoa(hoan.de_nghi_hoan_tien_id)
            hoan = GiaoDichThanhToan.objects.select_for_update().get(pk=hoan.pk)
            if hoan.trang_thai == 'KHOI_TAO':
                hoan.capNhat('CHO_XAC_MINH')
                ma = hoan.ma_tham_chieu
                transaction.on_commit(lambda: log.warning('UC21 A3 cho_xac_minh ma_tham_chieu=%s', ma))

    # UC21 b3, b5, A2, A3: xử lý kết quả hoàn của cổng (ngay khi gọi hoặc khi đối soát), chống ghi trùng.
    def xuLyKetQuaHoan(self, maThamChieu, soTien, chuKy, *, ketQua):
        so_tien_chuoi = str(soTien or '')
        try:
            so_tien = Decimal(so_tien_chuoi)
        except InvalidOperation:
            so_tien = None
        hoan = GiaoDichThanhToan.objects.filter(ma_tham_chieu=maThamChieu, loai='HOAN').first()
        if hoan is None:
            raise LoiThanhToan('Không tìm thấy giao dịch hoàn.', ma='khong_tim_thay')
        if hoan.trang_thai == 'THANH_CONG':
            return self._ketQua(hoan, lap_lai=True)
        with transaction.atomic():
            order, d = self._layDeNghiKhoa(hoan.de_nghi_hoan_tien_id)
            hoan = GiaoDichThanhToan.objects.select_for_update().get(pk=hoan.pk)
            if hoan.trang_thai == 'THANH_CONG':
                return self._ketQua(hoan, lap_lai=True)
            if hoan.trang_thai not in ('KHOI_TAO', 'CHO_XAC_MINH'):
                raise LoiThanhToan('Giao dịch hoàn đã kết thúc hoặc đang chờ Kế toán đối soát.', ma='ket_thuc')
            chu_ky_dung = hoan.xacMinh(chuKy, soTien=so_tien_chuoi, ketQua=ketQua)
            if chu_ky_dung and ketQua == 'THAT_BAI':
                hoan.capNhat('THAT_BAI')  # A2 / A3 cổng xác nhận chưa hoàn: đề nghị giữ Đã duyệt, thử lại được.
            elif chu_ky_dung and ketQua == 'THANH_CONG' and so_tien == hoan.so_tien:
                hoan.capNhat('THANH_CONG')
                self._sauHoanThanhCong(d, order)
            elif hoan.trang_thai == 'KHOI_TAO':
                hoan.capNhat('CAN_DOI_SOAT')  # Sai chữ ký/số tiền: không ghi nhận, Kế toán kiểm tra (Hình 3.15).
            else:
                log.warning('UC21 cho_xac_minh_giu_nguyen ma_tham_chieu=%s', maThamChieu)
            trang_thai = hoan.trang_thai
            transaction.on_commit(lambda: log.info('UC21 ket_qua_hoan ma_tham_chieu=%s trang_thai=%s',
                                                   maThamChieu, trang_thai))
        return self._ketQua(hoan, sai_chu_ky=not chu_ky_dung)

    def _sauHoanThanhCong(self, d, order):
        # UC21 b5: đề nghị Đã hoàn khi Σ HOAN Thành công = số đề nghị; đơn trả trước Đã hoàn tiền khi hoàn toàn bộ
        # số đã thu, Đã hoàn một phần khi chưa (Bảng 4.17). Đề nghị gắn yêu cầu hủy/trả/đổi: xét yêu cầu Hoàn tất
        # (UC14 b7 (c)) trong cùng giao dịch – khóa đơn -> đề nghị -> yêu cầu.
        if self.daHoanTheoDeNghi(d, ('THANH_CONG',)) == d.so_tien:
            d.trang_thai = 'DA_HOAN'
            d.save(update_fields=['trang_thai'])
            if d.yeu_cau_huy_tra_id:
                from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
                HauBanHangCtrl.kiemTraHoanTat(d.yeu_cau_huy_tra_id)
        if order.hinh_thuc_tt == 'TRA_TRUOC':
            tong_hoan = self._tong(GiaoDichThanhToan.objects.filter(loai='HOAN', trang_thai='THANH_CONG',
                                                                    de_nghi_hoan_tien__don_hang=order))
            order.capNhatTT('DA_HOAN' if tong_hoan >= self._tong(self._thuCuaDon(order)) else 'DA_HOAN_MOT_PHAN')


    # ------------------------------------------------------------------ Lát 4.8: Cần đối soát (Hình 3.15, UC08 A4, Q3)
    def _khoaCanDoiSoat(self, gdId):
        # Khóa theo docs/05: đối tượng (đơn / khoản phải thu; HOAN: đơn rồi đề nghị) -> giao dịch. Kiểm lại trạng thái
        # dưới khóa: bấm hai lần hoặc hai Kế toán cùng lúc thì thao tác sau dừng, không ghi lần hai.
        gd = GiaoDichThanhToan.objects.get(pk=gdId)
        if gd.loai == 'HOAN':
            order, d = self._layDeNghiKhoa(gd.de_nghi_hoan_tien_id)
            doi = (order, d)
        else:
            doi = self._khoaDoiTuong(gd)
        gd = GiaoDichThanhToan.objects.select_for_update().get(pk=gdId)
        if gd.trang_thai != 'CAN_DOI_SOAT':
            raise LoiThanhToan('Giao dịch không còn ở trạng thái Cần đối soát (đã được xử lý).', ma='da_xu_ly')
        return gd, doi

    # Hình 3.15 Cần đối soát -> Thành công "Kế toán xác nhận hợp lệ": chạy đúng nhánh thành công như khi cổng trả kết
    # quả đúng (THU: UC08 b6 / _ghiNhanThu; HOAN: UC21 b5 / _sauHoanThanhCong).
    def xacNhanDoiSoat(self, gdId):
        nv = self._keToan()
        with transaction.atomic():
            gd, doi = self._khoaCanDoiSoat(gdId)
            if gd.loai == 'THU' and self._vuotMuc(gd, doi):
                # BR13: đơn còn hiệu lực / khoản phải thu không nhận vượt số còn phải thu -> không xác nhận được.
                raise LoiThanhToan('Số tiền vượt số còn phải thu của đối tượng; không xác nhận được. Chọn Từ chối và '
                                   'ghi thu thủ công phần đúng.')
            gd.capNhat('THANH_CONG')
            gd.nguoi_xac_nhan = nv
            gd.save(update_fields=['nguoi_xac_nhan'])
            if gd.loai == 'HOAN':
                order, d = doi
                self._sauHoanThanhCong(d, order)
            else:
                self._ghiNhanThu(gd, doi, 'UC08 A4', nv)
            ma = gd.ma_tham_chieu
            transaction.on_commit(lambda: log.info('UC08 A4 doi_soat_xac_nhan ma_tham_chieu=%s nguoi=%s', ma, nv.pk))
        return gd

    # Hình 3.15 Cần đối soát -> Thất bại "Kế toán từ chối": không đổi đơn, khoản phải thu, đề nghị; lý do bắt buộc,
    # ghi nhật ký (giao_dich_thanh_toan không có cột lý do).
    def tuChoiDoiSoat(self, gdId, lyDo):
        nv = self._keToan()
        ly_do = (lyDo or '').strip()
        if not ly_do:
            raise LoiThanhToan('Nhập lý do từ chối.', ma='ly_do')
        with transaction.atomic():
            gd, _ = self._khoaCanDoiSoat(gdId)
            gd.capNhat('THAT_BAI')
            gd.nguoi_xac_nhan = nv
            gd.save(update_fields=['nguoi_xac_nhan'])
            ma = gd.ma_tham_chieu
            transaction.on_commit(lambda: log.info('UC08 A4 doi_soat_tu_choi ma_tham_chieu=%s nguoi=%s ly_do=%s', ma,
                                                   nv.pk, ly_do))
        return gd


class TaiChinhCongNoCtrl:
    """UC11, UC20 (docs/03 mục 3.5, docs/07 7.2: lớp điều khiển bổ sung). Chỉ đọc, không đổi số dư."""
    BO_LOC = (('', 'Tất cả'), ('sap_den_han', 'Sắp đến hạn'), ('qua_han', 'Quá hạn'))

    def __init__(self, nguoi_dung):
        self.nguoi_dung = nguoi_dung

    @staticmethod
    def _tongQuan(khach):
        # BR05, BR06, Bảng 5.14: hạn mức theo chính sách hiệu lực của hạng; dư nợ, cam kết, còn khả dụng dẫn xuất.
        hang, chinh_sach = khach.layHangVaChinhSach()
        han_muc = chinh_sach.han_muc if chinh_sach else Decimal(0)
        du_no, cam_ket = Decimal(khach.tinhDuNo()), Decimal(khach.tinhCamKet())
        return {'khach': khach, 'hang': hang, 'han_muc': han_muc, 'du_no': du_no, 'cam_ket': cam_ket,
                'con_kha_dung': han_muc - du_no - cam_ket}

    @staticmethod
    def _cacKhoan(khach, boLoc='', ky=None):
        # UC11 b2 / UC20 b2–3: khoản phải thu, khoản thu, điều chỉnh trả hàng; số ngày quá hạn. Không lưu cột.
        # UC20 b1 (lát 8): ky=(từ ngày, đến ngày) lọc theo ngày đến hạn trong kỳ. Sắp theo ngày đến hạn tăng dần.
        from django.db.models import Sum
        from .models import ButToanGhiNhan
        hom_nay = timezone.localdate()
        cac_khoan = []
        qs = KhoanPhaiThu.objects.filter(khach_hang=khach)
        if ky:
            qs = qs.filter(ngay_den_han__range=ky)
        for k in qs.select_related('don_hang').order_by('ngay_den_han', 'pk'):
            da_thu = GiaoDichThanhToan.objects.filter(khoan_phai_thu=k, loai='THU', trang_thai='THANH_CONG').aggregate(
                t=Sum('so_tien'))['t'] or Decimal(0)
            dieu_chinh = ButToanGhiNhan.objects.filter(don_hang=k.don_hang, loai='TRA_HANG').aggregate(
                t=Sum('giam_cong_no'))['t'] or Decimal(0)
            qua_han = k.quaHan(hom_nay)
            if boLoc == 'qua_han' and not qua_han:
                continue
            if boLoc == 'sap_den_han' and (k.so_du <= 0 or qua_han):
                continue
            cac_khoan.append({'khoan': k, 'da_thu': da_thu, 'dieu_chinh': dieu_chinh, 'qua_han': qua_han,
                              'so_ngay_qua_han': (hom_nay - k.ngay_den_han).days if qua_han else 0,
                              # UC20 A1: tổng thu (kèm điều chỉnh trả hàng) lớn hơn số phải thu -> cảnh báo.
                              'khong_khop': da_thu + dieu_chinh > k.so_tien_goc})
        return cac_khoan

    # UC11 b1–4: khách xác định từ phiên đăng nhập, chỉ dữ liệu của chính khách.
    def xemCongNoCaNhan(self):
        if vai_tro_cua(self.nguoi_dung) != 'KHACH_HANG':
            raise PermissionDenied
        khach = self.nguoi_dung.khach_hang
        data = self._tongQuan(khach)
        data['cac_khoan'] = self._cacKhoan(khach)
        data['lich_su_thu'] = list(GiaoDichThanhToan.objects.filter(
            khoan_phai_thu__khach_hang=khach, loai='THU', trang_thai='THANH_CONG').select_related(
            'khoan_phai_thu__don_hang').order_by('-thoi_diem', '-pk'))
        data['du_lieu_luc'] = timezone.now()
        return data

    def _keToan(self):
        if vai_tro_cua(self.nguoi_dung) != 'KE_TOAN':
            raise PermissionDenied  # UC20 tiên quyết: quyền tài chính.

    # TacVuDinhKy "chuyển nợ quá hạn" (Bảng 3.1, Hình 3.16; UC20): Chưa đến hạn -> Quá hạn khi qua ngày đến hạn mà
    # còn số dư. Một transaction mỗi khoản, kiểm lại dưới khóa (thu tiền đến trước thì dừng).
    @staticmethod
    def chuyenNoQuaHan(khoanId, ngay):
        with transaction.atomic():
            k = KhoanPhaiThu.objects.select_for_update().get(pk=khoanId)
            if k.trang_thai != 'CHUA_DEN_HAN' or not k.quaHan(ngay):
                return False
            k.trang_thai = 'QUA_HAN'
            k.save(update_fields=['trang_thai'])
            ma = k.pk
            transaction.on_commit(lambda: log.info('UC20 chuyen_no_qua_han khoan=%s ngay=%s', ma, ngay))
        return True

    # UC20 b1–3: chọn khách và bộ lọc; tính dư nợ, cam kết, còn khả dụng, số ngày quá hạn.
    @staticmethod
    def kyCongNo(thang=None, nam=None):
        # UC20 b1 "chọn kỳ" (lát 8): tháng/năm như báo cáo UC23 -> (từ ngày, đến ngày, nhãn); không chọn năm -> None.
        from calendar import monthrange
        from datetime import date
        if not nam:
            return None
        if thang:
            return date(nam, thang, 1), date(nam, thang, monthrange(nam, thang)[1]), f'Tháng {thang:02d}/{nam}'
        return date(nam, 1, 1), date(nam, 12, 31), f'Năm {nam}'

    def theoDoiCongNo(self, khachId=None, boLoc='', thang=None, nam=None):
        from m1_tai_khoan.models import KhachHang
        self._keToan()
        if boLoc not in dict(self.BO_LOC):
            boLoc = ''
        ky = self.kyCongNo(thang, nam)
        cac_khach = list(KhachHang.objects.select_related('hang_khach_hang').order_by('ten_cua_hang', 'pk'))
        data = {'cac_khach': cac_khach, 'bo_loc': boLoc, 'cac_bo_loc': self.BO_LOC, 'du_lieu_luc': timezone.now(),
                'ky_nhan': ky[2] if ky else None}
        if khachId is None:
            data['tong_hop'] = [self._tongQuan(k) for k in cac_khach]
            return data
        khach = KhachHang.objects.get(pk=khachId)
        data.update(self._tongQuan(khach))
        data['cac_khoan'] = self._cacKhoan(khach, boLoc, ky[:2] if ky else None)
        return data

    # UC20 b4: xuất danh sách nhắc nợ (Excel, openpyxl) – chỉ các cột của bảng, các khoản còn số dư.
    def xuatNhacNo(self, khachId, boLoc='', thang=None, nam=None):
        from io import BytesIO
        from openpyxl import Workbook
        data = self.theoDoiCongNo(khachId, boLoc, thang, nam)
        wb = Workbook()
        ws = wb.active
        ws.title = 'Nhắc nợ'
        ws.append(['Đơn', 'Ngày ghi nhận', 'Ngày đến hạn', 'Số gốc', 'Đã thu', 'Số dư', 'Trạng thái',
                   'Số ngày quá hạn'])
        for r in data['cac_khoan']:
            k = r['khoan']
            if k.so_du <= 0:
                continue
            ws.append([k.don_hang.ma_don, k.ngay_ghi_nhan, k.ngay_den_han, int(k.so_tien_goc), int(r['da_thu']),
                       int(k.so_du), 'Quá hạn' if r['qua_han'] else k.get_trang_thai_display(),
                       r['so_ngay_qua_han']])
        for cot in ('B', 'C'):
            for o in ws[cot][1:]:
                o.number_format = 'DD/MM/YYYY'
        out = BytesIO()
        wb.save(out)
        log.info('UC20 xuat_nhac_no khach_id=%s nguoi_dung_id=%s', khachId, self.nguoi_dung.pk)
        return out.getvalue(), data['khach']

    # ------------------------------------------------------------------ UC22 (Bảng 2.26)
    # Ghi chú UC22: chi phí hao hụt (UC18) và hàng hỏng (UC17) do hệ thống tự ghi, Kế toán không sửa trực tiếp.
    # Dòng tự sinh nhận biết theo liên kết (Bảng 5.8: phieu_kiem_ke_id, phieu_nhap_id, yeu_cau_huy_tra_id), không theo
    # loại: b1 cho Kế toán chọn đủ sáu loại khi nhập tay (người soát chốt 08/12/2026).

    CHI_PHI_HE_THONG = 'Chi phí hao hụt, hàng hỏng do hệ thống ghi; Kế toán không sửa, hủy trực tiếp (UC22 ghi chú).'

    def _nhanVienKeToan(self):
        from m1_tai_khoan.models import NhanVien
        self._keToan()  # UC22 tiên quyết: quyền tài chính.
        return NhanVien.objects.get(pk=self.nguoi_dung.pk)

    @classmethod
    def coTheSuaChiPhi(cls, chiPhi):
        # UC22 b5: chỉ khoản chi nhập tay (không gắn phiếu kiểm kê, phiếu nhập, yêu cầu) được sửa hoặc hủy.
        return (chiPhi.phieu_kiem_ke_id is None and chiPhi.phieu_nhap_id is None
                and chiPhi.yeu_cau_huy_tra_id is None)

    @staticmethod
    def _kiemChiPhi(soTien, ngayPhatSinh):
        # UC22 b3, A1: số tiền lớn hơn 0 và ngày phát sinh không sau ngày hiện tại; sai thì báo lỗi, không lưu.
        if soTien is None or Decimal(soTien) <= 0:
            raise LoiThanhToan('Số tiền phải lớn hơn 0 (UC22 A1).', ma='so_tien')
        if ngayPhatSinh is None or ngayPhatSinh > timezone.localdate():
            raise LoiThanhToan('Ngày phát sinh không được sau ngày hiện tại (UC22 A1).', ma='ngay_phat_sinh')

    @staticmethod
    def _luuChungTu(chungTu):
        import uuid
        from django.conf import settings
        du_lieu_tep, duoi = ThanhToanCtrl._kiemChungTu(chungTu)  # Kiểm như UC19 b3.
        thu_muc = settings.THU_MUC_CHUNG_TU
        thu_muc.mkdir(parents=True, exist_ok=True)
        duong_dan = thu_muc / f'{uuid.uuid4().hex}{duoi}'
        duong_dan.write_bytes(du_lieu_tep)
        return duong_dan

    # UC22 kích hoạt: Kế toán mở tab Chi phí.
    def layDanhSachChiPhi(self):
        from .models import ChiPhi
        self._keToan()
        cac = ChiPhi.objects.select_related('nhan_vien').order_by('-ngay_phat_sinh', '-pk')
        return {'cac_chi_phi': [{'chi_phi': c, 'sua_duoc': self.coTheSuaChiPhi(c)} for c in cac],
                'du_lieu_luc': timezone.now()}

    def xemChiPhi(self, chiPhiId):
        from .models import ChiPhi
        self._keToan()
        c = ChiPhi.objects.select_related('nhan_vien').get(pk=chiPhiId)
        return {'chi_phi': c, 'sua_duoc': self.coTheSuaChiPhi(c)}

    # UC22 b1–4: lưu ChiPhi với loại, số tiền, ngày phát sinh, mô tả, chứng từ và người ghi.
    def ghiChiPhi(self, loaiChiPhi, soTien, ngayPhatSinh, moTa, chungTu):
        from .choices import LoaiChiPhi
        from .models import ChiPhi
        nv = self._nhanVienKeToan()
        if loaiChiPhi not in LoaiChiPhi.values:
            raise LoiThanhToan('Loại chi phí không hợp lệ.', ma='loai_chi_phi')
        self._kiemChiPhi(soTien, ngayPhatSinh)
        duong_dan = self._luuChungTu(chungTu)
        try:
            with transaction.atomic():
                c = ChiPhi.objects.create(loai_chi_phi=loaiChiPhi, so_tien=soTien, ngay_phat_sinh=ngayPhatSinh,
                                          mo_ta=(moTa or '').strip() or None, chung_tu=f'chung_tu/{duong_dan.name}',
                                          nhan_vien=nv)
                transaction.on_commit(lambda: log.info('UC22 ghi_chi_phi id=%s nguoi=%s loai=%s so_tien=%s ngay=%s',
                                                       c.pk, nv.pk, c.loai_chi_phi, c.so_tien, c.ngay_phat_sinh))
        except BaseException:
            duong_dan.unlink(missing_ok=True)
            raise
        return c

    # UC22 b5: sửa khoản chi nhập tay; lịch sử (người sửa, thời điểm, giá trị cũ) ghi nhật ký thao tác (file log),
    # không lưu trong 31 bảng nghiệp vụ.
    def suaChiPhi(self, chiPhiId, loaiChiPhi, soTien, ngayPhatSinh, moTa, chungTu=None):
        from .choices import LoaiChiPhi
        from .models import ChiPhi
        nv = self._nhanVienKeToan()
        duong_dan = None
        try:
            with transaction.atomic():
                c = ChiPhi.objects.select_for_update().get(pk=chiPhiId)
                if not self.coTheSuaChiPhi(c):
                    # Ghi chú UC22: kiểm ở Ctrl, không chỉ ẩn nút.
                    raise LoiThanhToan(self.CHI_PHI_HE_THONG, ma='he_thong')
                if loaiChiPhi not in LoaiChiPhi.values:
                    raise LoiThanhToan('Loại chi phí không hợp lệ.', ma='loai_chi_phi')
                self._kiemChiPhi(soTien, ngayPhatSinh)
                if chungTu:
                    duong_dan = self._luuChungTu(chungTu)
                cu = {'loai_chi_phi': c.loai_chi_phi, 'so_tien': str(c.so_tien),
                      'ngay_phat_sinh': c.ngay_phat_sinh.isoformat(), 'mo_ta': c.mo_ta, 'chung_tu': c.chung_tu}
                c.loai_chi_phi, c.so_tien, c.ngay_phat_sinh = loaiChiPhi, soTien, ngayPhatSinh
                c.mo_ta = (moTa or '').strip() or None
                if duong_dan:
                    c.chung_tu = f'chung_tu/{duong_dan.name}'
                c.save(update_fields=['loai_chi_phi', 'so_tien', 'ngay_phat_sinh', 'mo_ta', 'chung_tu'])
                moi = {'loai_chi_phi': c.loai_chi_phi, 'so_tien': str(c.so_tien),
                       'ngay_phat_sinh': c.ngay_phat_sinh.isoformat(), 'mo_ta': c.mo_ta, 'chung_tu': c.chung_tu}
                luc = timezone.now().isoformat(timespec='seconds')
                transaction.on_commit(lambda: log.info('UC22 sua_chi_phi id=%s nguoi_sua=%s thoi_diem=%s gia_tri_cu=%s '
                                                       'gia_tri_moi=%s', c.pk, nv.pk, luc, cu, moi))
        except BaseException:
            if duong_dan:
                duong_dan.unlink(missing_ok=True)
            raise
        return c

    # UC22 b5: hủy khoản chi nhập tay = xóa dòng chi_phi (bảng không có cột trạng thái); giá trị cũ ghi nhật ký thao tác
    # (logs/forme.log), không lưu trong 31 bảng nghiệp vụ. Ngoại lệ có căn cứ của quy tắc "không xóa cứng" (docs/07 7.6).
    def huyChiPhi(self, chiPhiId):
        from .models import ChiPhi
        nv = self._nhanVienKeToan()
        with transaction.atomic():
            c = ChiPhi.objects.select_for_update().get(pk=chiPhiId)
            if not self.coTheSuaChiPhi(c):
                raise LoiThanhToan(self.CHI_PHI_HE_THONG, ma='he_thong')
            cu = {'loai_chi_phi': c.loai_chi_phi, 'so_tien': str(c.so_tien),
                  'ngay_phat_sinh': c.ngay_phat_sinh.isoformat(), 'mo_ta': c.mo_ta, 'chung_tu': c.chung_tu,
                  'nhan_vien_id': c.nhan_vien_id}
            ma = c.pk
            c.delete()
            luc = timezone.now().isoformat(timespec='seconds')
            transaction.on_commit(lambda: log.info('UC22 huy_chi_phi id=%s nguoi_huy=%s thoi_diem=%s gia_tri_cu=%s',
                                                   ma, nv.pk, luc, cu))
        return ma
