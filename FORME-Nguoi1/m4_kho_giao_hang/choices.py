"""Mã và nhãn theo docs/08 mục 8.6; quyết định lát 0.2."""
from django.db import models


class LoaiPhieuNhap(models.TextChoices):
    THANH_PHAM = 'THANH_PHAM', 'Thành phẩm'
    HOAN_NHAP = 'HOAN_NHAP', 'Hoàn nhập'
    HANG_TRA = 'HANG_TRA', 'Hàng trả'
    DIEU_CHINH_TANG = 'DIEU_CHINH_TANG', 'Điều chỉnh tăng'

class TrangThaiPhieuNhap(models.TextChoices):
    NHAP = 'NHAP', 'Nháp'
    DA_XAC_NHAN = 'DA_XAC_NHAN', 'Đã xác nhận'

class LoaiPhieuXuat(models.TextChoices):
    BAN_HANG = 'BAN_HANG', 'Bán hàng'
    DOI_HANG = 'DOI_HANG', 'Đổi hàng'
    DIEU_CHINH_GIAM = 'DIEU_CHINH_GIAM', 'Điều chỉnh giảm'

class TrangThaiPhieuXuat(models.TextChoices):
    NHAP = 'NHAP', 'Nháp'
    DA_XAC_NHAN = 'DA_XAC_NHAN', 'Đã xác nhận'

class TrangThaiKiemKe(models.TextChoices):
    NHAP = 'NHAP', 'Nháp'
    CHO_DUYET = 'CHO_DUYET', 'Chờ duyệt'
    DA_DUYET = 'DA_DUYET', 'Đã duyệt'
    TU_CHOI = 'TU_CHOI', 'Từ chối'

class TrangThaiVanDon(models.TextChoices):
    DA_TAO = 'DA_TAO', 'Đã tạo'
    DANG_GIAO = 'DANG_GIAO', 'Đang giao'
    GIAO_LAI = 'GIAO_LAI', 'Giao không thành công, giao lại'
    HOAN_HANG = 'HOAN_HANG', 'Hoàn hàng'
    THANH_CONG = 'THANH_CONG', 'Giao thành công'
