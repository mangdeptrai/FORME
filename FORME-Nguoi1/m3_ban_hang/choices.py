"""Mã và nhãn theo docs/08 mục 8.6; quyết định lát 0.2."""
from django.db import models


class HinhThucThanhToan(models.TextChoices):
    TRA_TRUOC = 'TRA_TRUOC', 'Trả trước'
    MUA_CHIU = 'MUA_CHIU', 'Mua chịu'

class TrangThaiDonHang(models.TextChoices):
    CHO_THANH_TOAN = 'CHO_THANH_TOAN', 'Chờ thanh toán'
    SAN_SANG_XUAT = 'SAN_SANG_XUAT', 'Sẵn sàng xuất kho'
    DANG_CHUAN_BI = 'DANG_CHUAN_BI', 'Đang chuẩn bị hàng'
    DA_XUAT = 'DA_XUAT', 'Đã xuất kho'
    DANG_GIAO = 'DANG_GIAO', 'Đang giao'
    HOAN_THANH = 'HOAN_THANH', 'Hoàn thành'
    GIAO_THAT_BAI = 'GIAO_THAT_BAI', 'Giao thất bại'
    CHO_XU_LY_NGOAI_LE = 'CHO_XU_LY_NGOAI_LE', 'Chờ xử lý ngoại lệ'
    DA_HUY = 'DA_HUY', 'Đã hủy'

class TrangThaiThanhToanDon(models.TextChoices):
    CHUA_THU = 'CHUA_THU', 'Chưa thu'
    THU_MOT_PHAN = 'THU_MOT_PHAN', 'Thu một phần'
    DA_THU_DU = 'DA_THU_DU', 'Đã thu đủ'
    DA_HOAN_MOT_PHAN = 'DA_HOAN_MOT_PHAN', 'Đã hoàn một phần'
    DA_HOAN = 'DA_HOAN', 'Đã hoàn tiền'

class LyDoNgoaiLe(models.TextChoices):
    QUA_HAN_GIU = 'QUA_HAN_GIU', 'Quá hạn giữ hàng'
    THIEU_HANG_KHI_XUAT = 'THIEU_HANG_KHI_XUAT', 'Thiếu hàng khi xuất'
    DA_TT_THIEU_HANG = 'DA_TT_THIEU_HANG', 'Đã thanh toán nhưng thiếu hàng'

class TrangThaiGiuHang(models.TextChoices):
    DANG_GIU = 'DANG_GIU', 'Đang giữ'
    DA_XUAT = 'DA_XUAT', 'Đã xuất'
    DA_GIAI_PHONG = 'DA_GIAI_PHONG', 'Đã giải phóng'
