"""Kiểm tra nhập cơ bản; quyết định UC25 nằm trong SanPhamGiaSiCtrl."""
from django import forms
from django.core.validators import RegexValidator
from .choices import TrangThaiDanhMuc, TrangThaiSanPham, TrangThaiBienThe
from .models import DanhMuc, HangKhachHang
from m1_tai_khoan.models import KhachHang


class DuLieuDanhMuc(forms.Form):
    ma_danh_muc = forms.CharField(label='Mã danh mục', max_length=20)
    ten_danh_muc = forms.CharField(label='Tên danh mục', max_length=100)
    trang_thai = forms.ChoiceField(label='Trạng thái', choices=TrangThaiDanhMuc.choices)


class DuLieuSanPham(forms.Form):
    ma_san_pham = forms.CharField(label='Mã sản phẩm', max_length=20, validators=[
        RegexValidator(r'^[A-Za-z0-9][A-Za-z0-9_-]*$', 'Mã chỉ gồm chữ Latin, số, dấu - hoặc _.')])
    ten_san_pham = forms.CharField(label='Tên sản phẩm', max_length=150)
    danh_muc = forms.ModelChoiceField(label='Danh mục', queryset=DanhMuc.objects.order_by('ma_danh_muc'))
    mo_ta = forms.CharField(label='Mô tả', required=False, widget=forms.Textarea(attrs={'rows': 3}))
    trang_thai = forms.ChoiceField(label='Trạng thái', choices=TrangThaiSanPham.choices)
    anh = forms.FileField(label='Ảnh sản phẩm (JPEG, PNG, WebP; tối đa 5 MiB)', required=False,
                          widget=forms.ClearableFileInput(attrs={'accept': 'image/jpeg,image/png,image/webp'}))


class DuLieuBienThe(forms.Form):
    id = forms.IntegerField(required=False, widget=forms.HiddenInput)
    mau_sac = forms.CharField(label='Màu', max_length=30)
    kich_thuoc = forms.CharField(label='Kích thước', max_length=10)
    sku = forms.CharField(label='SKU (có thể sửa)', max_length=30, required=False)
    trang_thai = forms.ChoiceField(label='Trạng thái', choices=TrangThaiBienThe.choices,
                                   initial=TrangThaiBienThe.DANG_BAN)


BoDuLieuBienThe = forms.formset_factory(DuLieuBienThe, extra=4, max_num=1000, validate_max=True)


class DuLieuBangGia(forms.Form):
    moq = forms.IntegerField(label='MOQ', min_value=1)
    ngay_hieu_luc = forms.DateField(label='Ngày hiệu lực', widget=forms.DateInput(
        format='%Y-%m-%d', attrs={'type': 'date'}), input_formats=['%Y-%m-%d'])
    xac_nhan_gia_tang = forms.BooleanField(required=False,
        label='Tôi xác nhận đơn giá bậc cao lớn hơn bậc thấp là có chủ đích.')


class DuLieuBacGia(forms.Form):
    so_luong_tu = forms.IntegerField(label='Số lượng từ', min_value=1)
    so_luong_den = forms.IntegerField(label='Đến (trống = vô hạn)', required=False, min_value=1)
    don_gia = forms.DecimalField(label='Đơn giá', max_digits=15, decimal_places=0)


BoDuLieuBacGia = forms.formset_factory(DuLieuBacGia, extra=4, max_num=1000, validate_max=True)


class DuLieuChinhSachHang(forms.Form):
    hang = forms.ModelChoiceField(label='Hạng', queryset=HangKhachHang.objects.order_by('pk'), widget=forms.HiddenInput)
    nguong_tu = forms.DecimalField(label='Ngưỡng từ', max_digits=15, decimal_places=0, min_value=0)
    ty_le_chiet_khau = forms.DecimalField(label='Chiết khấu (%)', max_digits=5, decimal_places=2, min_value=0, max_value=100)
    han_muc = forms.DecimalField(label='Hạn mức', max_digits=15, decimal_places=0, min_value=0)
    so_ngay_no = forms.IntegerField(label='Thời hạn nợ (ngày)', min_value=0)
    ngay_hieu_luc = forms.DateField(label='Hiệu lực từ', widget=forms.DateInput(
        format='%Y-%m-%d', attrs={'type': 'date'}), input_formats=['%Y-%m-%d'])


class DuLieuDieuChinhHang(forms.Form):
    khach_hang = forms.ModelChoiceField(label='Khách hàng', queryset=KhachHang.objects.order_by('ma_khach_hang'))
    hang_moi = forms.ModelChoiceField(label='Hạng mới', queryset=HangKhachHang.objects.order_by('pk'))
    ly_do = forms.CharField(label='Lý do điều chỉnh', max_length=255, widget=forms.Textarea(attrs={'rows': 2}))
