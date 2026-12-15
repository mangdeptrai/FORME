"""Mã và nhãn theo docs/08 mục 8.6; quyết định lát 0.2."""
from django.db import models


class LoaiGiaoDich(models.TextChoices):
    THU = 'THU', 'Thu'
    HOAN = 'HOAN', 'Hoàn'

class PhuongThucThanhToan(models.TextChoices):
    ONLINE = 'ONLINE', 'Trực tuyến'
    CHUYEN_KHOAN = 'CHUYEN_KHOAN', 'Chuyển khoản'
    TIEN_MAT = 'TIEN_MAT', 'Tiền mặt'

class TrangThaiGiaoDich(models.TextChoices):
    KHOI_TAO = 'KHOI_TAO', 'Khởi tạo'
    CHO_XAC_MINH = 'CHO_XAC_MINH', 'Chờ xác minh'
    CAN_DOI_SOAT = 'CAN_DOI_SOAT', 'Cần đối soát'
    THANH_CONG = 'THANH_CONG', 'Thành công'
    THAT_BAI = 'THAT_BAI', 'Thất bại'

class TrangThaiKhoanPhaiThu(models.TextChoices):
    CHUA_DEN_HAN = 'CHUA_DEN_HAN', 'Chưa đến hạn'
    QUA_HAN = 'QUA_HAN', 'Quá hạn'
    TAT_TOAN = 'TAT_TOAN', 'Tất toán'

class LoaiButToan(models.TextChoices):
    BAN_HANG = 'BAN_HANG', 'Bán hàng'
    TRA_HANG = 'TRA_HANG', 'Trả hàng'
    DOI_HANG = 'DOI_HANG', 'Đổi hàng'

class LoaiChiPhi(models.TextChoices):
    VAN_HANH = 'VAN_HANH', 'Vận hành'
    BAN_HANG = 'BAN_HANG', 'Bán hàng'
    VAN_CHUYEN = 'VAN_CHUYEN', 'Vận chuyển'
    HAO_HUT = 'HAO_HUT', 'Hao hụt'
    HANG_HONG = 'HANG_HONG', 'Hàng hỏng'
    KHAC = 'KHAC', 'Khác'
