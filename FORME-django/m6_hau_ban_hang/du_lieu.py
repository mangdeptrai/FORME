"""Lớp form kỹ thuật M6 (docs/07 bảng "Lớp bổ sung"): kiểm dữ liệu nhập cơ bản; nghiệp vụ ở HauBanHangCtrl."""
from django import forms


class DuLieuYeuCauHuy(forms.Form):
    # UC10 b3: với Hủy, khách nhập lý do; yêu cầu áp dụng cho toàn bộ đơn, không có dòng chi tiết.
    ly_do = forms.CharField(label='Lý do hủy', max_length=255)


class DuLieuTuChoiYeuCau(forms.Form):
    # UC14 A1, Hình 3.19 "ghi lý do từ chối".
    ly_do = forms.CharField(label='Lý do từ chối', max_length=200)


class DuLieuDeNghiHoanYeuCau(forms.Form):
    # Bảng 6.3 NB-01 tab Yêu cầu: hộp thoại "Lập đề nghị hoàn"; Ctrl kiểm nghĩa vụ còn lại.
    so_tien = forms.DecimalField(label='Số tiền đề nghị hoàn', min_value=1, max_digits=15, decimal_places=0)


class NhieuAnhInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class NhieuAnhField(forms.FileField):
    # Trường nhiều tệp theo tài liệu Django 5.2 ("Uploading multiple files"); Ctrl kiểm từng ảnh.
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('widget', NhieuAnhInput(attrs={'accept': 'image/jpeg,image/png,image/webp'}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single = super().clean
        if isinstance(data, (list, tuple)):
            return [single(d, initial) for d in data]
        return [single(data, initial)] if data else []


class DuLieuYeuCauTra(forms.Form):
    # UC10 b3 với Trả: chọn dòng, số lượng, lý do và ảnh bằng chứng (ít nhất một dòng). Ctrl kiểm thời hạn, số lượng.
    ly_do = forms.CharField(label='Lý do trả', max_length=255)
    anh = NhieuAnhField(label='Ảnh bằng chứng (JPEG, PNG, WebP; mỗi ảnh tối đa 5 MiB)', required=False)

    def __init__(self, *args, cac_dong=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.cac_ma = []
        for r in cac_dong:
            ma = r['dong'].pk
            self.cac_ma.append(ma)
            self.fields[f'so_luong_{ma}'] = forms.IntegerField(label='Số lượng trả', min_value=0,
                                                                max_value=2147483647, required=False)

    def cacDong(self):
        # {chi_tiet_don_hang_id: so_luong} các dòng có số lượng > 0.
        return {ma: self.cleaned_data.get(f'so_luong_{ma}') for ma in self.cac_ma
                if self.cleaned_data.get(f'so_luong_{ma}')}


class DuLieuYeuCauDoi(DuLieuYeuCauTra):
    # UC10 b3 với Đổi: như Trả, thêm biến thể mới cùng sản phẩm cho từng dòng. Ctrl kiểm biến thể, mỗi dòng đổi một lần.
    ly_do = forms.CharField(label='Lý do đổi', max_length=255)

    def __init__(self, *args, cac_dong=(), **kwargs):
        super().__init__(*args, cac_dong=cac_dong, **kwargs)
        for r in cac_dong:
            ma = r['dong'].pk
            self.fields[f'so_luong_{ma}'].label = 'Số lượng đổi'
            self.fields[f'bien_the_doi_{ma}'] = forms.TypedChoiceField(
                label='Biến thể mới', coerce=int, required=False, empty_value=None,
                choices=[('', '—')] + [(b.pk, f'{b.mau_sac} {b.kich_thuoc}') for b in r['cac_bien_the_doi']])

    def cacDoi(self):
        # {chi_tiet_don_hang_id: bien_the_doi_id} các dòng đã chọn biến thể mới.
        return {ma: self.cleaned_data.get(f'bien_the_doi_{ma}') for ma in self.cac_ma
                if self.cleaned_data.get(f'bien_the_doi_{ma}')}


class DuLieuDuyetDoi(forms.Form):
    # UC14 A3 duyệt một phần: số lượng duyệt đổi từng dòng (mặc định bằng số khách yêu cầu).
    def __init__(self, *args, cac_dong=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.cac_ma = []
        for d in cac_dong:
            self.cac_ma.append(d.pk)
            self.fields[f'duyet_{d.pk}'] = forms.IntegerField(label='Số lượng duyệt', min_value=1,
                                                               max_value=d.so_luong_yeu_cau, initial=d.so_luong_yeu_cau)

    def soLuongDuyet(self):
        return {ma: self.cleaned_data[f'duyet_{ma}'] for ma in self.cac_ma
                if self.cleaned_data.get(f'duyet_{ma}') is not None}
