"""Django Form cho FormBaoCao (UC23 b1, UC23.4 b1): chỉ kiểm dữ liệu nhập cơ bản; nghiệp vụ ở BaoCaoCtrl."""
from django import forms
from django.utils import timezone

from .dieu_khien import NHOM_DOANH_THU


def _hom_nay():
    return timezone.localdate()


def _dau_thang():
    return timezone.localdate().replace(day=1)


class DuLieuBaoCaoDoanhThu(forms.Form):
    # UC23.1: kỳ (từ ngày – đến ngày) và cách tổng hợp (ngày, tháng, hạng khách, sản phẩm, danh mục).
    tu_ngay = forms.DateField(label='Từ ngày', initial=_dau_thang, widget=forms.DateInput(attrs={'type': 'date'}))
    den_ngay = forms.DateField(label='Đến ngày', initial=_hom_nay, widget=forms.DateInput(attrs={'type': 'date'}))
    nhom = forms.ChoiceField(label='Xem theo', choices=list(NHOM_DOANH_THU.items()), initial='ngay')
    danh_muc = forms.TypedChoiceField(label='Danh mục', coerce=int, required=False, empty_value=None)

    def __init__(self, *args, cac_danh_muc=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['danh_muc'].choices = [('', 'Tất cả')] + [(d.pk, d.ten_danh_muc) for d in cac_danh_muc]


class DuLieuBaoCaoCongNo(forms.Form):
    # UC23.2: ngày chốt D và khách hàng (tùy chọn).
    ngay_chot = forms.DateField(label='Ngày chốt', initial=_hom_nay, widget=forms.DateInput(attrs={'type': 'date'}))
    khach_hang = forms.TypedChoiceField(label='Khách hàng', coerce=int, required=False, empty_value=None)

    def __init__(self, *args, cac_khach=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['khach_hang'].choices = [('', 'Tất cả')] + [(k.pk, k.ten_cua_hang) for k in cac_khach]


class DuLieuBaoCaoTonKho(forms.Form):
    # UC23.3: ngày chốt D và danh mục (tùy chọn).
    ngay_chot = forms.DateField(label='Ngày chốt', initial=_hom_nay, widget=forms.DateInput(attrs={'type': 'date'}))
    danh_muc = forms.TypedChoiceField(label='Danh mục', coerce=int, required=False, empty_value=None)

    def __init__(self, *args, cac_danh_muc=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['danh_muc'].choices = [('', 'Tất cả')] + [(d.pk, d.ten_danh_muc) for d in cac_danh_muc]


class DuLieuBaoCaoKetQua(forms.Form):
    # UC23.4 b1: kỳ tháng, quý, năm; lọc theo khách hàng hoặc danh mục (A3).
    loai_ky = forms.ChoiceField(label='Kỳ', choices=[('thang', 'Tháng'), ('quy', 'Quý'), ('nam', 'Năm')],
                                initial='thang')
    so_ky = forms.IntegerField(label='Tháng / quý', min_value=1, max_value=12, required=False,
                               initial=lambda: timezone.localdate().month)
    nam = forms.IntegerField(label='Năm', min_value=2000, max_value=2100, initial=lambda: timezone.localdate().year)
    khach_hang = forms.TypedChoiceField(label='Khách hàng', coerce=int, required=False, empty_value=None)
    danh_muc = forms.TypedChoiceField(label='Danh mục', coerce=int, required=False, empty_value=None)

    def __init__(self, *args, cac_khach=(), cac_danh_muc=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['khach_hang'].choices = [('', 'Tất cả')] + [(k.pk, k.ten_cua_hang) for k in cac_khach]
        self.fields['danh_muc'].choices = [('', 'Tất cả')] + [(d.pk, d.ten_danh_muc) for d in cac_danh_muc]


class DuLieuDashboard(forms.Form):
    # UC24 b1: người dùng chọn kỳ (mặc định tháng hiện tại).
    loai_ky = forms.ChoiceField(label='Kỳ', choices=[('thang', 'Tháng'), ('quy', 'Quý'), ('nam', 'Năm')],
                                initial='thang')
    so_ky = forms.IntegerField(label='Tháng / quý', min_value=1, max_value=12, required=False,
                               initial=lambda: timezone.localdate().month)
    nam = forms.IntegerField(label='Năm', min_value=2000, max_value=2100, initial=lambda: timezone.localdate().year)
