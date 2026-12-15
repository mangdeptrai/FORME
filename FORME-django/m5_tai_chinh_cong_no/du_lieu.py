"""Django Form kiểm dữ liệu nhập cơ bản cho M5; nghiệp vụ ở ThanhToanCtrl."""
from django import forms


class DuLieuTraNo(forms.Form):
    # UC08 b1 nhánh trả nợ: khách nhập số tiền; Ctrl kiểm 0 < soTien ≤ soDu (Hình 3.12 ghi chú).
    so_tien = forms.IntegerField(label='Số tiền', min_value=1)


class DuLieuGhiThu(forms.Form):
    # UC19 b2; nhãn theo Hình 6.8, "Ngày thu" lấy từ UC19 b2, nhãn đối tượng ghép từ UC19 b1.
    # Chỉ là ô chọn hiển thị: ThanhToanCtrl kiểm đối tượng và số tiền dưới khóa; không chặn ở form để UC19 A1
    # (mã tham chiếu đã ghi) vẫn được phát hiện khi đối tượng đã thu đủ và không còn trong danh sách.
    doi_tuong = forms.CharField(label='Đơn trả trước / khoản phải thu', max_length=40, widget=forms.Select)
    so_tien = forms.IntegerField(label='Số tiền', min_value=1)
    phuong_thuc = forms.ChoiceField(label='Phương thức', choices=(('CHUYEN_KHOAN', 'Chuyển khoản'),
                                                                   ('TIEN_MAT', 'Tiền mặt')))
    ngay_thu = forms.DateField(label='Ngày thu', widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    ma_tham_chieu = forms.CharField(label='Mã tham chiếu ngân hàng', max_length=50)
    chung_tu = forms.FileField(label='Chứng từ (ảnh JPEG, PNG, WebP hoặc PDF; tối đa 5 MiB)',
                               widget=forms.ClearableFileInput(attrs={'accept': 'image/jpeg,image/png,image/webp,application/pdf'}))

    def __init__(self, *args, cac_doi_tuong=(), **kwargs):
        super().__init__(*args, **kwargs)
        from apigateway.templatetags.forme import tien
        nhom = {}
        for d in cac_doi_tuong:
            nhan = d['don'].ma_don if d['con_lai'] is None else f"{d['don'].ma_don} · còn {tien(d['con_lai'])}"
            nhom.setdefault(d['loai'], []).append((d['ma'], nhan))
        self.fields['doi_tuong'].widget.choices = [('', '— Chọn —')] + list(nhom.items())


class DuLieuTuChoiHoan(forms.Form):
    # UC21 A5: ghi lý do từ chối.
    ly_do = forms.CharField(label='Lý do từ chối', max_length=200)


class DuLieuHoanThuCong(forms.Form):
    # UC21 b4: thu gốc chuyển khoản/tiền mặt -> mã tham chiếu và chứng từ chuyển tiền hoàn.
    ma_tham_chieu = forms.CharField(label='Mã tham chiếu chuyển tiền hoàn', max_length=50)
    chung_tu = forms.FileField(label='Chứng từ (ảnh JPEG, PNG, WebP hoặc PDF; tối đa 5 MiB)',
                               widget=forms.ClearableFileInput(attrs={'accept': 'image/jpeg,image/png,image/webp,application/pdf'}))


class DuLieuChiPhi(forms.Form):
    # UC22 b1–2; nhãn lấy từ UC22 b1–2 (Hình 6.8 chỉ có mục menu "Chi phí"). Kiểm nghiệp vụ (b3) ở Ctrl.
    loai_chi_phi = forms.ChoiceField(label='Loại chi phí', choices=())
    so_tien = forms.IntegerField(label='Số tiền')
    ngay_phat_sinh = forms.DateField(label='Ngày phát sinh',
                                     widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    mo_ta = forms.CharField(label='Mô tả', max_length=255, required=False)
    chung_tu = forms.FileField(label='Chứng từ (ảnh JPEG, PNG, WebP hoặc PDF; tối đa 5 MiB)',
                               widget=forms.ClearableFileInput(attrs={'accept': 'image/jpeg,image/png,image/webp,application/pdf'}))

    def __init__(self, *args, sua=False, **kwargs):
        super().__init__(*args, **kwargs)
        from .choices import LoaiChiPhi
        self.fields['loai_chi_phi'].choices = [('', '— Chọn —')] + list(LoaiChiPhi.choices)
        if sua:
            # UC22 b5: sửa không bắt buộc đính kèm lại chứng từ; để trống thì giữ chứng từ cũ.
            self.fields['chung_tu'].required = False
            self.fields['chung_tu'].label = 'Chứng từ mới (để trống thì giữ chứng từ cũ)'


class DuLieuKyCongNo(forms.Form):
    # UC20 b1 "chọn khách hàng hoặc kỳ" (lát 8): kỳ tháng/năm như báo cáo UC23; lọc khoản theo ngày đến hạn trong kỳ.
    # Bỏ trống năm = không lọc kỳ; bỏ trống tháng = cả năm. Nhãn "Kỳ", "Tháng", "Năm" lấy từ form báo cáo (UC23.4 b1).
    thang = forms.TypedChoiceField(label='Tháng', required=False, coerce=int, empty_value=None,
                                   choices=[('', 'Cả năm')] + [(i, f'Tháng {i:02d}') for i in range(1, 13)])
    nam = forms.IntegerField(label='Năm', required=False, min_value=2000, max_value=2100)

    def clean(self):
        data = super().clean()
        if data.get('thang') and not data.get('nam'):
            self.add_error('nam', 'Chọn năm của kỳ.')
        return data
