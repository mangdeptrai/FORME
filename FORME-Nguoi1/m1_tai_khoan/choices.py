"""Mã và nhãn theo docs/08 mục 8.6; quyết định lát 0.2."""
from django.db import models


class TrangThaiNguoiDung(models.TextChoices):
    HOAT_DONG = 'HOAT_DONG', 'Hoạt động'
    BI_KHOA = 'BI_KHOA', 'Bị khóa'

class VaiTroNhanVien(models.TextChoices):
    BAN_HANG = 'BAN_HANG', 'NV bán hàng'
    KHO = 'KHO', 'NV kho'
    KE_TOAN = 'KE_TOAN', 'Kế toán'
    QUAN_TRI = 'QUAN_TRI', 'Quản trị viên'
