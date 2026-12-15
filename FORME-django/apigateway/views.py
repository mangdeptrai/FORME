from django.shortcuts import redirect
from django.views import View
from django.views.generic import TemplateView

from .quyen import VaiTroYeuCau


class FormTrangTam(VaiTroYeuCau, TemplateView):
    """Trang chủ tạm 0.4; các lát UC tương ứng sẽ thay view/template này."""
    template_name = 'trang_tam.html'


class FormTrangChu(View):
    """Đường dẫn gốc "/" (logo FORME): RPN3 không có màn hình trang chủ riêng; UC02 "cấp giao diện theo vai trò".

    Chưa đăng nhập -> KH-01 /dang-nhap; đã đăng nhập -> đúng trang đích FormDangNhap chuyển tới cho vai trò đó.
    """

    def get(self, request):
        if not request.user.is_authenticated:
            return redirect('dang_nhap')
        from m1_tai_khoan.views import trang_dich_theo_vai_tro
        return redirect(trang_dich_theo_vai_tro(request.user))
