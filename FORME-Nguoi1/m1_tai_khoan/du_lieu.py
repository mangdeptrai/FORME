from django import forms
from django.core.validators import RegexValidator
from django.contrib.auth.password_validation import password_validators_help_texts
from .choices import VaiTroNhanVien, TrangThaiNguoiDung


class DuLieuDangNhap(forms.Form):
    ten_dang_nhap = forms.CharField(
        label='Tên đăng nhập', max_length=150,
        widget=forms.TextInput(attrs={
            'autocomplete': 'username',
            'placeholder': 'Tên đăng nhập, email hoặc số điện thoại',
        }),
    )

    mat_khau = forms.CharField(
        label='Mật khẩu', strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}),
    )


class DuLieuDangKy(forms.Form):
    ten_cua_hang = forms.CharField(label='Tên cửa hàng', max_length=150)
    ho_ten = forms.CharField(label='Họ tên người liên hệ', max_length=150)
    email = forms.EmailField(label='Email', max_length=150)
    so_dien_thoai = forms.CharField(label='Số điện thoại', max_length=20, validators=[
        RegexValidator(r'^\+?[0-9]+$', 'Số điện thoại chỉ gồm chữ số, có thể có dấu + ở đầu.')])
    dia_chi = forms.CharField(label='Địa chỉ', max_length=255)
    ma_so_thue = forms.CharField(label='Mã số thuế (không bắt buộc)', max_length=20, required=False)
    ten_dang_nhap = forms.CharField(label='Tên đăng nhập', max_length=100,
        widget=forms.TextInput(attrs={'autocomplete': 'username'}))
    mat_khau = forms.CharField(label='Mật khẩu', strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}))

    @property
    def huong_dan_mat_khau(self):
        return password_validators_help_texts()


class DuLieuDoiMatKhau(forms.Form):
    cu = forms.CharField(label='Mật khẩu cũ', strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}))
    moi = forms.CharField(label='Mật khẩu mới', strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}))
    nhap_lai = forms.CharField(label='Nhập lại mật khẩu mới', strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}))

    @property
    def huong_dan_mat_khau(self):
        return password_validators_help_texts()


class DuLieuNguoiDung(forms.Form):
    ten_dang_nhap = forms.CharField(label='Tên đăng nhập', max_length=100)
    ho_ten = forms.CharField(label='Họ tên', max_length=150)
    email = forms.EmailField(label='Email', max_length=150, required=False)
    so_dien_thoai = forms.CharField(label='Số điện thoại', max_length=20, required=False, validators=[
        RegexValidator(r'^\+?[0-9]+$', 'Số điện thoại chỉ gồm chữ số, có thể có dấu + ở đầu.')])
    vai_tro = forms.ChoiceField(label='Vai trò', choices=VaiTroNhanVien.choices, required=False)
    trang_thai = forms.ChoiceField(label='Trạng thái', choices=TrangThaiNguoiDung.choices)


class DuLieuLocNguoiDung(forms.Form):
    vai_tro = forms.ChoiceField(label='Vai trò', required=False,
        choices=[('', 'Tất cả'), ('KHACH_HANG', 'Khách hàng')] + list(VaiTroNhanVien.choices))
    trang_thai = forms.ChoiceField(label='Trạng thái', required=False,
        choices=[('', 'Tất cả')] + list(TrangThaiNguoiDung.choices))
