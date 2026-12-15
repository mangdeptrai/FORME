"""CongThanhToanAdapter (RPN3 Bảng 3.1, Hình 4.3, Hình 3.12): ranh giới với Cổng thanh toán.

Lớp trừu tượng đúng tên RPN3; bản cài đặt giả lập ở gia_lap/cong_thanh_toan.py, chọn qua
settings.CONG_THANH_TOAN_ADAPTER (docs/06 mục 6.1, 6.2).
"""
import abc
import hashlib
import hmac

from django.conf import settings
from django.utils.module_loading import import_string


class CongThanhToanAdapter(abc.ABC):
    @abc.abstractmethod
    def yeuCauThanhToan(self, maGD, soTien):
        """Hình 3.12 tt9–10: gửi yêu cầu thanh toán sang cổng, trả urlTrangThanhToan."""

    @abc.abstractmethod
    def hoiKetQua(self, maThamChieu):
        """UC08 A2 (docs/06 mục 6.4 "Đối soát cổng"): hỏi lại cổng kết quả một giao dịch.

        Trả None khi cổng chưa có kết quả; ngược lại dict {'so_tien', 'ket_qua', 'chu_ky'} có chữ ký như tt15.
        """

    @abc.abstractmethod
    def yeuCauHoanTien(self, maGD, maGDGoc, soTien):
        """UC21 b3: gửi yêu cầu hoàn phần thu online tới cổng (docs/06 mục 6.2).

        Trả None khi không nhận được kết quả (A3, TC15); ngược lại dict {'so_tien', 'ket_qua', 'chu_ky'} có chữ ký
        như kết quả thanh toán (ket_qua THANH_CONG: đã hoàn; THAT_BAI: cổng từ chối – A2).
        """

    def taoYeuCau(self, giaoDich):
        # Hình 3.12 tt8 taoYeuCau(giaoDich) -> tt9 yeuCauThanhToan(maGD, soTien) -> tt11 url.
        return self.yeuCauThanhToan(giaoDich.ma_tham_chieu, giaoDich.so_tien)

    @staticmethod
    def chuoiSoTien(soTien):
        # Số tiền VND không lẻ (DECIMAL(15,0)); chuỗi ký thống nhất là số nguyên.
        return str(int(soTien))

    @staticmethod
    def kyDuLieu(maThamChieu, soTien, ketQua):
        # docs/06 mục 6.2: HMAC-SHA256 trên "maThamChieu|soTien|ketQua", khóa KHOA_KY_CONG_THANH_TOAN.
        khoa = settings.KHOA_KY_CONG_THANH_TOAN.encode('utf-8')
        du_lieu = f'{maThamChieu}|{soTien}|{ketQua}'.encode('utf-8')
        return hmac.new(khoa, du_lieu, hashlib.sha256).hexdigest()

    def nhanKetQua(self, maThamChieu, soTien, ketQua, chuKy):
        # Hình 3.12 tt15 ketQuaCoChuKy(maThamChieu, soTien, chuKy) -> tt16 xuLyKetQua(...).
        from m5_tai_chinh_cong_no.dieu_khien import ThanhToanCtrl
        return ThanhToanCtrl().xuLyKetQua(maThamChieu, soTien, chuKy, ketQua=ketQua)


def layAdapterCongThanhToan():
    return import_string(settings.CONG_THANH_TOAN_ADAPTER)()
