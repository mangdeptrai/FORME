from django.views.generic import TemplateView
from .quyen import VaiTroYeuCau


class FormTrangTam(VaiTroYeuCau, TemplateView):
    """Trang chủ tạm 0.4; các lát UC tương ứng sẽ thay view/template này."""
    template_name = 'trang_tam.html'


class FormTrangChu(TemplateView):
    """Trang khung kỹ thuật 0.1; không truy cập CSDL, phiên hay đăng nhập."""

    template_name = "trang_chu.html"
