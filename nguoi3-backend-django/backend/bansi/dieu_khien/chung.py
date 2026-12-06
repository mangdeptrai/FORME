"""Hàm dùng chung của các lớp điều khiển."""
import uuid

from ..loi import KhongCoQuyen
from ..models import NhanVien


def ma_moi(tien_to):
    """Số chứng từ tự sinh, tối đa 20 ký tự (cột ma_phieu VARCHAR(20))."""
    return f"{tien_to}-{uuid.uuid4().hex[:12].upper()}"


def yeu_cau_vai_tro(nhan_vien_id, *vai_tro):
    """Kiểm quyền ở tầng nghiệp vụ; trả về nhân viên nếu có một trong các vai trò cho phép."""
    nv = NhanVien.objects.filter(pk=nhan_vien_id).first()
    if nv is None or nv.vai_tro not in vai_tro:
        raise KhongCoQuyen("Vai trò hiện tại không được thực hiện thao tác này")
    return nv
