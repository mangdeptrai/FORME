"""Backend phiên Django; đăng nhập do XacThucCtrl điều phối."""
from django.contrib.auth.backends import BaseBackend
from .models import NguoiDung


class XacThucTenEmailSdt(BaseBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if request is None:
            return None
        from .dieu_khien import LoiDangNhap, XacThucCtrl
        try:
            return XacThucCtrl(request).dangNhap(username or '', password or '')
        except LoiDangNhap:
            return None

    def get_user(self, user_id):
        try:
            user = NguoiDung.objects.get(pk=user_id)
        except NguoiDung.DoesNotExist:
            return None
        return user if user.is_active else None
