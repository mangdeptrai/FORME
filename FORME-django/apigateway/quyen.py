"""Kiểm tra khu vực và vai trò; không thay thế quyền nghiệp vụ trong Ctrl."""
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.conf import settings

TRANG_CHU = {
    'KHACH_HANG': '/san-pham',
    'BAN_HANG': '/noi-bo/ban-hang/ngoai-le',
    'KHO': '/noi-bo/kho/xuat-kho',
    'KE_TOAN': '/noi-bo/tai-chinh/cong-no',
    'QUAN_TRI': '/noi-bo/dashboard',
}


def vai_tro_cua(nguoi_dung):
    if not nguoi_dung.is_authenticated:
        return None
    if hasattr(nguoi_dung, 'nhan_vien'):
        return nguoi_dung.nhan_vien.vai_tro
    if hasattr(nguoi_dung, 'khach_hang'):
        return 'KHACH_HANG'
    return None


class VaiTroYeuCau:
    vai_tro = ()

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if vai_tro_cua(request.user) not in self.vai_tro:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


class BaoVeNoiBo:
    """Chặn theo tiền tố kể cả đường dẫn chưa có view; Bảng 6.1."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == '/noi-bo' or request.path.startswith('/noi-bo/'):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            role = vai_tro_cua(request.user)
            khu_vuc = {
                'ban-hang': ('BAN_HANG',), 'kho': ('KHO',), 'ton-kho': ('KHO', 'BAN_HANG'),
                'tai-chinh': ('KE_TOAN',), 'quan-tri': ('QUAN_TRI',),
                'dashboard': ('KE_TOAN', 'QUAN_TRI'), 'bao-cao': ('KE_TOAN', 'QUAN_TRI'),
            }
            parts = request.path.split('/')
            # Bảng 6.3: UC18 thuộc NB-02 tab Kiểm kê; Kế toán (tác nhân phụ duyệt) chỉ vào được tab này, các tab kho
            # khác vẫn chỉ NV kho (người soát chốt 6.2-dong câu 4).
            if request.path == '/noi-bo/kho/kiem-ke' or request.path.startswith('/noi-bo/kho/kiem-ke/'):
                if role not in ('KHO', 'KE_TOAN'):
                    raise PermissionDenied
            elif role not in khu_vuc.get(parts[2] if len(parts) > 2 else '', ()):
                raise PermissionDenied
        return self.get_response(request)


class BatBuocDoiMatKhau:
    """Q8(a): chặn trang ứng dụng trước quyền khu vực; cho đổi mật khẩu/đăng xuất và tài nguyên."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        paths = ('/doi-mat-khau', '/dang-xuat')
        assets = ('/' + settings.STATIC_URL.strip('/') + '/', '/' + settings.MEDIA_URL.strip('/') + '/')
        if (request.user.is_authenticated and request.user.phai_doi_mat_khau
                and request.path not in paths and not request.path.startswith(assets)):
            return redirect('doi_mat_khau')
        return self.get_response(request)
