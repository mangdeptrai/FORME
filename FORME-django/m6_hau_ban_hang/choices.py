"""Mã và nhãn theo docs/08 mục 8.6; quyết định lát 0.2."""
from django.db import models


class LoaiYeuCau(models.TextChoices):
    HUY = 'HUY', 'Hủy'
    TRA = 'TRA', 'Trả'
    DOI = 'DOI', 'Đổi'

class TrangThaiYeuCau(models.TextChoices):
    CHO_DUYET = 'CHO_DUYET', 'Chờ duyệt'
    DA_DUYET = 'DA_DUYET', 'Đã duyệt'
    CHO_NHAN_HANG = 'CHO_NHAN_HANG', 'Chờ nhận hàng'
    DA_KIEM_HANG = 'DA_KIEM_HANG', 'Đã kiểm hàng'
    DANG_GIAO_DOI = 'DANG_GIAO_DOI', 'Đang giao hàng đổi'
    CHO_HOAN_TIEN = 'CHO_HOAN_TIEN', 'Chờ hoàn tiền'
    HOAN_TAT = 'HOAN_TAT', 'Hoàn tất'
    TU_CHOI = 'TU_CHOI', 'Từ chối'

class TrangThaiDeNghiHoan(models.TextChoices):
    CHO_DUYET = 'CHO_DUYET', 'Chờ duyệt'
    DA_DUYET = 'DA_DUYET', 'Đã duyệt'
    DA_HOAN = 'DA_HOAN', 'Đã hoàn'
    TU_CHOI = 'TU_CHOI', 'Từ chối'

class NguonDeNghiHoan(models.TextChoices):
    NGOAI_LE = 'NGOAI_LE', 'Đơn ngoại lệ'
    GIAO_THAT_BAI = 'GIAO_THAT_BAI', 'Giao thất bại'
    HUY_DON = 'HUY_DON', 'Hủy đơn'
    TRA_HANG = 'TRA_HANG', 'Trả hàng'
    DOI_HANG = 'DOI_HANG', 'Đổi hàng'
    THU_SAU_HUY = 'THU_SAU_HUY', 'Thu sau hủy'
