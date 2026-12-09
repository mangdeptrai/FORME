"""Django Form kiểm nhập cơ bản cho M3 (lớp kỹ thuật DuLieu*, docs/07 7.4); nghiệp vụ ở Ctrl."""
from django import forms


class DuLieuTimSanPham(forms.Form):
    # UC04 b2: từ khóa, danh mục, màu, kích thước, khoảng giá; b4: sắp xếp.
    tu_khoa = forms.CharField(label='Từ khóa', required=False, max_length=100)
    danh_muc = forms.TypedChoiceField(label='Danh mục', required=False, coerce=int, empty_value=None)
    mau = forms.CharField(label='Màu', required=False, max_length=30, widget=forms.TextInput(attrs={'list': 'ds-mau'}))
    kich_thuoc = forms.CharField(label='Kích thước', required=False, max_length=10,
                                 widget=forms.TextInput(attrs={'list': 'ds-size'}))
    gia_tu = forms.DecimalField(label='Giá từ', required=False, min_value=0, decimal_places=0)
    gia_den = forms.DecimalField(label='Giá đến', required=False, min_value=0, decimal_places=0)
    sap_xep = forms.ChoiceField(label='Sắp xếp', required=False, choices=[
        ('ten', 'Tên A–Z'), ('gia_tang', 'Giá tăng dần'), ('gia_giam', 'Giá giảm dần'), ('moi', 'Mới nhất')])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from m2_san_pham_gia_si.models import DanhMuc
        self.fields['danh_muc'].choices = [('', 'Tất cả')] + [
            (dm.pk, dm.ten_danh_muc) for dm in DanhMuc.objects.filter(trang_thai='DANG_DUNG').order_by('ten_danh_muc')]


class DuLieuDatHang(forms.Form):
    # UC07 b1–2: thông tin nhận hàng (mặc định theo hồ sơ) và hình thức thanh toán.
    ten_nguoi_nhan = forms.CharField(label='Người nhận', max_length=150)
    sdt_nhan = forms.CharField(label='Điện thoại', max_length=20)
    dia_chi_nhan = forms.CharField(label='Địa chỉ nhận hàng', max_length=255)
    hinh_thuc_tt = forms.ChoiceField(label='Hình thức thanh toán', widget=forms.RadioSelect,
                                     choices=[('TRA_TRUOC', 'Trả trước'), ('MUA_CHIU', 'Mua chịu')])

    def __init__(self, *args, mua_chiu_duoc=True, **kwargs):
        super().__init__(*args, **kwargs)
        if not mua_chiu_duoc:  # UC07 b1: ẩn Mua chịu khi hạn mức bằng 0
            self.fields['hinh_thuc_tt'].choices = [('TRA_TRUOC', 'Trả trước')]


class DuLieuLyDo(forms.Form):
    ly_do = forms.CharField(label='Lý do', max_length=255, widget=forms.Textarea(attrs={'rows': 2}))


class DuLieuHenKiemTra(forms.Form):
    # UC12 A1, Q6.
    ngay_hen = forms.DateField(label='Ngày hẹn kiểm tra lại', widget=forms.DateInput(attrs={'type': 'date'}))
    ghi_chu = forms.CharField(label='Ghi chú', max_length=150, required=False)


class DuLieuSoTien(forms.Form):
    so_tien = forms.DecimalField(label='Số tiền đề nghị hoàn', min_value=1, decimal_places=0, max_digits=15)
