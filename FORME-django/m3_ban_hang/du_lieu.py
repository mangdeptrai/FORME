"""Đầu vào cơ bản UC04–UC06; nghiệp vụ ở BanHangCtrl."""
from django import forms


class DuLieuTimSanPham(forms.Form):
    tu_khoa = forms.CharField(label='Từ khóa', required=False, max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'Tìm theo tên hoặc mã sản phẩm...'}))
    danh_muc = forms.ChoiceField(label='Danh mục', required=False)
    mau = forms.ChoiceField(label='Màu', required=False)
    kich_thuoc = forms.ChoiceField(label='Kích thước', required=False)
    gia_tu = forms.DecimalField(label='Giá từ', required=False, min_value=0, max_digits=15, decimal_places=0)
    gia_den = forms.DecimalField(label='Giá đến', required=False, min_value=0, max_digits=15, decimal_places=0)
    sap_xep = forms.ChoiceField(label='Sắp xếp', required=False, choices=[('moi_nhat','Mới nhất')])
    trang = forms.IntegerField(required=False, min_value=1, widget=forms.HiddenInput)

    def __init__(self, *args, bo_loc, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['danh_muc'].choices = [('', 'Tất cả danh mục')] + bo_loc['danh_muc']
        for name in ('mau', 'kich_thuoc'):
            self.fields[name].choices = [('', 'Tất cả')] + [(v,v) for v in bo_loc[name]]

    def clean(self):
        values = super().clean()
        low, high = values.get('gia_tu'), values.get('gia_den')
        if low is not None and high is not None and low > high:
            self.add_error('gia_den', 'Giá đến phải lớn hơn hoặc bằng Giá từ.')
        return values


class DuLieuThemGio(forms.Form):
    san_pham_id = forms.IntegerField(widget=forms.HiddenInput, min_value=1)

    def __init__(self, *args, cac_o, **kwargs):
        super().__init__(*args, **kwargs)
        for cell in cac_o:
            if cell['chon_duoc']:
                self.fields[f"sl_{cell['id']}"] = forms.IntegerField(
                    label=f"{cell['mau_sac']} / {cell['kich_thuoc']}", required=False,
                    min_value=1, max_value=2147483647,
                    widget=forms.NumberInput(attrs={'placeholder': '0', 'inputmode': 'numeric'}))


class DuLieuSuaGio(forms.Form):
    dong_id = forms.IntegerField(min_value=1, widget=forms.HiddenInput)
    so_luong = forms.IntegerField(label='SL', min_value=1, max_value=2147483647)


class DuLieuXoaGio(forms.Form):
    dong_id = forms.IntegerField(min_value=1, widget=forms.HiddenInput)


class DuLieuDatHang(forms.Form):
    ten_nguoi_nhan = forms.CharField(label='Người nhận',max_length=150)
    sdt_nhan = forms.RegexField(label='Điện thoại',regex=r'^\+?[0-9]+$',max_length=20,
        error_messages={'invalid':'Số điện thoại chỉ gồm chữ số, có thể có dấu + ở đầu.'})
    dia_chi_nhan = forms.CharField(label='Địa chỉ nhận hàng',max_length=255)
    hinh_thuc_tt = forms.ChoiceField(label='Hình thức thanh toán',widget=forms.RadioSelect)

    def __init__(self,*args,cho_mua_chiu,so_ngay_no=0,**kwargs):
        super().__init__(*args,**kwargs)
        choices = [('TRA_TRUOC','Trả trước (giữ hàng 48 giờ)')]
        if cho_mua_chiu:
            choices.append(('MUA_CHIU',f'Mua chịu – thời hạn {so_ngay_no} ngày'))
        self.fields['hinh_thuc_tt'].choices = choices


class DuLieuLocDonHang(forms.Form):
    from .choices import TrangThaiDonHang
    trang_thai = forms.ChoiceField(label='Trạng thái',required=False,
        choices=[('', 'Tất cả trạng thái')]+list(TrangThaiDonHang.choices))


class DuLieuHenKiemTra(forms.Form):
    # UC12 A1: ngày hẹn kiểm tra lại trong thời hạn xử lý (Q6: ghi vào lich_su_trang_thai_don.ly_do).
    ngay_hen = forms.DateField(label='Ngày hẹn kiểm tra lại', widget=forms.DateInput(attrs={'type': 'date'}))


class DuLieuHuyDon(forms.Form):
    # UC12 b5–6: lịch sử lưu lý do, người xử lý.
    ly_do = forms.CharField(label='Lý do hủy', max_length=200)


class DuLieuDeNghiHoan(forms.Form):
    # Q2: hộp thoại "Lập đề nghị hoàn" trên chi tiết đơn ở NB-01; Ctrl kiểm nguồn và giới hạn (BR13).
    so_tien = forms.DecimalField(label='Số tiền đề nghị hoàn', min_value=1, max_digits=15, decimal_places=0)
    nguon_phat_sinh = forms.ChoiceField(label='Nguồn phát sinh')

    def __init__(self, *args, cac_nguon=(), **kwargs):
        super().__init__(*args, **kwargs)
        from m6_hau_ban_hang.choices import NguonDeNghiHoan
        nhan = dict(NguonDeNghiHoan.choices)
        self.fields['nguon_phat_sinh'].choices = [(m, nhan[m]) for m in cac_nguon]
