"""Mã và nhãn theo docs/08 mục 8.6; quyết định lát 0.2."""
from django.db import models


class TrangThaiSanPham(models.TextChoices):
    DANG_BAN = 'DANG_BAN', 'Đang bán'
    NGUNG_BAN = 'NGUNG_BAN', 'Ngừng bán'

class TrangThaiBienThe(models.TextChoices):
    DANG_BAN = 'DANG_BAN', 'Đang bán'
    NGUNG_BAN = 'NGUNG_BAN', 'Ngừng bán'

class TrangThaiDanhMuc(models.TextChoices):
    DANG_DUNG = 'DANG_DUNG', 'Đang dùng'
    NGUNG = 'NGUNG', 'Ngừng'
