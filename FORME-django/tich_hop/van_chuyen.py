"""VanChuyenAdapter (RPN3 Bảng 3.1, Hình 4.3, Hình 3.10): ranh giới với Đơn vị vận chuyển.

Lớp trừu tượng đúng tên RPN3; bản cài đặt giả lập nằm ở gia_lap/van_chuyen.py, chọn qua
settings.VAN_CHUYEN_ADAPTER (docs/06 mục 6.1, 6.3).
"""
import abc
import hashlib
import hmac

from django.conf import settings
from django.utils.module_loading import import_string


class LoiKetNoiVanChuyen(Exception):
    """UC13 A1: không kết nối được đơn vị vận chuyển khi tạo vận đơn."""


class ChuKyKhongHopLe(Exception):
    """UC13 b5: cập nhật không xác minh được chữ ký, không ghi gì."""


class VanChuyenAdapter(abc.ABC):
    ten_don_vi = ''

    @abc.abstractmethod
    def guiYeuCau(self, diaChi, nguoiNhan, soKien):
        """UC13 b2, Hình 3.10 tt3–6: gửi yêu cầu vận chuyển, trả maVanDon; lỗi kết nối -> LoiKetNoiVanChuyen."""

    @staticmethod
    def kyDuLieu(maVanDon, trangThai):
        # docs/06 mục 6.3: HMAC-SHA256 trên "maVanDon|trangThai", khóa KHOA_KY_VAN_CHUYEN từ biến môi trường.
        khoa = settings.KHOA_KY_VAN_CHUYEN.encode('utf-8')
        return hmac.new(khoa, f'{maVanDon}|{trangThai}'.encode('utf-8'), hashlib.sha256).hexdigest()

    def nhanCapNhat(self, maVanDon, trangThai, chuKy):
        # UC13 b5, Hình 3.10 tt13 (cập nhật từ đơn vị vận chuyển) -> tt14 capNhatTrangThai.
        if not chuKy or not hmac.compare_digest(self.kyDuLieu(maVanDon, trangThai), chuKy):
            raise ChuKyKhongHopLe('Sai chữ ký cập nhật vận chuyển.')
        from m4_kho_giao_hang.dieu_khien import GiaoHangCtrl
        return GiaoHangCtrl().capNhatTrangThai(maVanDon, trangThai)


def layAdapterVanChuyen():
    return import_string(settings.VAN_CHUYEN_ADAPTER)()
