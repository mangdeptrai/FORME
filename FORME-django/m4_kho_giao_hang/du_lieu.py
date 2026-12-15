"""Django Form kỹ thuật cho các lớp biên kho; không truy vấn nghiệp vụ."""
from decimal import Decimal
from django import forms


class DuLieuDongNhap(forms.Form):
    sku = forms.CharField(label='SKU', max_length=50)
    so_luong = forms.IntegerField(label='Số lượng', min_value=1, max_value=2147483647)
    gia_von_don_vi = forms.DecimalField(label='Giá vốn đơn vị', min_value=Decimal("0.01"),
                                      max_digits=15, decimal_places=2)


BoDuLieuNhapKho = forms.formset_factory(DuLieuDongNhap, extra=4, max_num=1000,
                                        validate_max=True, min_num=1, validate_min=True)


class DuLieuTraCuuTon(forms.Form):
    tu_khoa = forms.CharField(label='SKU hoặc tên sản phẩm', required=False, max_length=200)


class DuLieuDongQuet(forms.Form):
    sku = forms.CharField(label='SKU đã quét', max_length=50)
    so_luong = forms.IntegerField(label='Đã quét', min_value=0, max_value=2147483647)


class DuLieuQuetMa(forms.Form):
    # Hình 6.7: một ô "Quét mã vạch SKU…"; ô Số lượng (mặc định 1) bổ sung, ghi docs/07 7.6.
    sku = forms.CharField(label='SKU', max_length=50,
                          widget=forms.TextInput(attrs={'placeholder':'Quét mã vạch SKU…', 'autofocus':True}))
    so_luong = forms.IntegerField(label='Số lượng', min_value=1, max_value=2147483647, initial=1)


class DuLieuVanDonThuCong(forms.Form):
    # UC13 A1: nhập mã vận đơn thủ công khi lỗi kết nối.
    ma_van_don = forms.CharField(label='Mã vận đơn', max_length=40)


class DuLieuCapNhatThuCong(forms.Form):
    # UC13 A4: cập nhật thủ công kèm lý do và bằng chứng (đường dẫn/ghi chú).
    ma_van_don = forms.CharField(widget=forms.HiddenInput, max_length=40)
    trang_thai = forms.ChoiceField(label='Trạng thái giao', choices=[
        ('THANH_CONG', 'Giao thành công'), ('GIAO_LAI', 'Giao không thành công, giao lại'),
        ('HOAN_HANG', 'Hoàn hàng')])
    ly_do = forms.CharField(label='Lý do', max_length=150)
    bang_chung = forms.CharField(label='Bằng chứng', max_length=150,
                                 help_text='Đường dẫn chứng từ hoặc ghi chú bằng chứng.')


class DuLieuPhanLoai(forms.Form):
    # UC17 b2, A1: mỗi SKU của lệnh nhận ba số Đạt, Lỗi (hỏng với hàng hoàn), Không chấp nhận; hàng hoàn HOAN_NHAP chỉ
    # hai số Đạt, Lỗi (UC14 b4). Biên bản hàng hỏng lưu đường dẫn ở chi_phi.chung_tu; Ctrl bắt buộc khi hàng hoàn có
    # Lỗi (UC17 A1) và kiểm tổng không vượt số còn được nhận (b3).
    bien_ban = forms.FileField(label='Biên bản hàng hỏng (ảnh JPEG, PNG, WebP hoặc PDF; tối đa 5 MiB)', required=False)

    def __init__(self, *args, cac_dong=(), co_khong_nhan=True, **kwargs):
        super().__init__(*args, **kwargs)
        self.cac_ma = []
        cac_o = (('dat', 'Đạt'), ('loi', 'Lỗi'), ('khong', 'Không chấp nhận'))[:3 if co_khong_nhan else 2]
        for r in cac_dong:
            bt = r['dong_xuat'].bien_the_id
            self.cac_ma.append(bt)
            for ten, nhan in cac_o:
                self.fields[f'{ten}_{bt}'] = forms.IntegerField(label=nhan, min_value=0, max_value=2147483647,
                                                                initial=0, required=False)

    def phanLoai(self):
        # {bien_the_id: (dat, loi, khong_nhan)} cho KhoCtrl.xacNhanPhanLoai; ô trống coi là 0.
        d = self.cleaned_data
        return {bt: tuple(d.get(f'{ten}_{bt}') or 0 for ten in ('dat', 'loi', 'khong')) for bt in self.cac_ma}


class DuLieuLapKiemKe(forms.Form):
    # UC18 b1: phạm vi SKU của phiếu kiểm kê (bien_the_id); Ctrl kiểm A2 và SKU trùng phiếu chưa duyệt.
    bien_the = forms.TypedMultipleChoiceField(label='Phạm vi SKU', coerce=int)

    def __init__(self, *args, cac_ton=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['bien_the'].choices = [(t.bien_the_id, t.bien_the.sku) for t in cac_ton]
        self.fields['bien_the'].error_messages['required'] = 'Chọn ít nhất một SKU trong phạm vi kiểm kê.'


class DuLieuChotDem(forms.Form):
    # UC18 b2–3: tồn đếm thực tế từng SKU (CHECK ton_thuc_dem ≥ 0, Bảng chi_tiet_kiem_ke).
    def __init__(self, *args, cac_dong=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.cac_ma = []
        for r in cac_dong:
            bt = r['dong'].bien_the_id
            self.cac_ma.append(bt)
            self.fields[f'dem_{bt}'] = forms.IntegerField(label='Tồn đếm', min_value=0, max_value=2147483647,
                                                          error_messages={'required': 'Nhập tồn đếm.'})

    def soDem(self):
        return {bt: self.cleaned_data[f'dem_{bt}'] for bt in self.cac_ma}


class DuLieuTuChoiKiemKe(forms.Form):
    # UC18 A1: lý do từ chối trả về NV kho.
    ly_do = forms.CharField(label='Lý do từ chối', max_length=255, error_messages={'required': 'Nhập lý do từ chối.'})
