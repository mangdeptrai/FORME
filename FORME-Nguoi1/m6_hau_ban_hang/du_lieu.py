"""Form kỹ thuật UC10/UC14; kiểm nhập cơ bản, nghiệp vụ ở HauBanHangCtrl."""
from django import forms


class NhieuAnh(forms.ClearableFileInput):
    allow_multiple_selected = True


class TruongNhieuAnh(forms.FileField):
    widget = NhieuAnh

    def clean(self, data, initial=None):
        if isinstance(data, (list, tuple)):
            return [super(TruongNhieuAnh, self).clean(d, initial) for d in data if d]
        return [super().clean(data, initial)] if data else []


class DuLieuYeuCau(forms.Form):
    loai = forms.ChoiceField(label='Loại yêu cầu', choices=[('HUY', 'Hủy'), ('TRA', 'Trả'), ('DOI', 'Đổi')])
    ly_do = forms.CharField(label='Lý do', max_length=255, widget=forms.Textarea(attrs={'rows': 3}))
    anh = TruongNhieuAnh(label='Ảnh bằng chứng (trả, đổi)', required=False,
                         widget=NhieuAnh(attrs={'accept': 'image/jpeg,image/png,image/webp'}))
