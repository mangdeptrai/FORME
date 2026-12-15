"""Bản giả lập VanChuyenAdapter (docs/06 mục 6.3). Không phải chức năng hệ thống, không thuộc 29 UC.

Phía "hãng vận chuyển" sinh mã vận đơn duy nhất. Nút "Lỗi kết nối khi tạo vận đơn" trên trang
/gia-lap/van-chuyen bật cờ trong cache của tiến trình: lần tạo vận đơn kế tiếp báo lỗi kết nối (A1),
rồi cờ tự tắt.
"""
import secrets

from django.core.cache import cache
from django.utils import timezone

from tich_hop.van_chuyen import LoiKetNoiVanChuyen, VanChuyenAdapter

KHOA_LOI_KET_NOI = 'gia_lap_van_chuyen_loi_ket_noi'


class VanChuyenGiaLap(VanChuyenAdapter):
    ten_don_vi = 'Vận chuyển giả lập'

    def guiYeuCau(self, diaChi, nguoiNhan, soKien):
        # Hình 3.10 tt4–5: yêu cầu vận chuyển -> mã vận đơn.
        if cache.get(KHOA_LOI_KET_NOI):
            cache.delete(KHOA_LOI_KET_NOI)
            raise LoiKetNoiVanChuyen('Không kết nối được đơn vị vận chuyển.')
        return f'GL{timezone.localdate():%y%m%d}{secrets.token_hex(4).upper()}'

    @staticmethod
    def batLoiKetNoi():
        cache.set(KHOA_LOI_KET_NOI, True, timeout=None)
