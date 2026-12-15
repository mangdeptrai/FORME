from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.http import Http404, HttpResponseNotAllowed
from django.views import View

from apigateway.quyen import TRANG_CHU, vai_tro_cua
from .dieu_khien import LoiDangNhap, XacThucCtrl, TaiKhoanCtrl, LoiTaiKhoan
from .du_lieu import DuLieuDangNhap, DuLieuDangKy, DuLieuDoiMatKhau, DuLieuNguoiDung, DuLieuLocNguoiDung
from .models import NguoiDung
from apigateway.quyen import VaiTroYeuCau


def trang_dich_theo_vai_tro(nguoi_dung):
    # UC02 b5, Hình 3.1 tt 15–16: cấp giao diện theo vai trò (docs/03 mục 3.8); Q8(a) phải đổi mật khẩu trước.
    # Dùng chung cho FormDangNhap và trang gốc "/" (FormTrangChu) để chỉ có một bảng ánh xạ TRANG_CHU.
    if nguoi_dung.phai_doi_mat_khau:
        return 'doi_mat_khau'
    return TRANG_CHU.get(vai_tro_cua(nguoi_dung), 'dang_nhap')


class FormDangNhap(View):
    def get(self, request):
        # UC02 b1, Hình 3.1 tt 1–2.
        return render(request, 'congkhachhang/kh01_dang_nhap.html', {'du_lieu': DuLieuDangNhap()})

    def post(self, request):
        # UC02 b2, Hình 3.1 tt 3–4: chỉ nhận form và gọi Ctrl.
        du_lieu = DuLieuDangNhap(request.POST)
        if du_lieu.is_valid():
            try:
                nguoi_dung = XacThucCtrl(request).dangNhap(**du_lieu.cleaned_data)
            except LoiDangNhap as loi:
                du_lieu.add_error(None, str(loi))
            else:
                # Hình 3.1 tt 15–16: hiển thị kết quả theo vai trò.
                return redirect(trang_dich_theo_vai_tro(nguoi_dung))
        return render(request, 'congkhachhang/kh01_dang_nhap.html', {'du_lieu': du_lieu})


class FormDangXuat(View):
    http_method_names = ['post', 'options']

    def post(self, request):
        XacThucCtrl(request).dangXuat()
        return redirect('dang_nhap')


def gan_loi_tai_khoan(form, errors):
    for field, items in errors.items():
        for item in items:
            form.add_error(field if field in form.fields else None, item)


class FormDangKy(View):
    def get(self, request):
        # UC01 b1: đúng tám trường, không thêm trường ngoài đặc tả.
        return render(request, 'congkhachhang/dang_ky.html', {'form': DuLieuDangKy()})

    def post(self, request):
        form = DuLieuDangKy(request.POST)
        suggest = False
        if form.is_valid():
            try:
                TaiKhoanCtrl().dangKy(form.cleaned_data)
            except LoiTaiKhoan as exc:
                gan_loi_tai_khoan(form, exc.loi)
                suggest = exc.goi_y_dang_nhap
            else:
                # UC01 b5: đăng ký không tự đăng nhập.
                messages.success(request, 'Đăng ký thành công. Bạn có thể đăng nhập.')
                return redirect('dang_nhap')
        return render(request, 'congkhachhang/dang_ky.html', {'form': form, 'goi_y_dang_nhap': suggest})


class FormDoiMatKhau(LoginRequiredMixin, View):
    def _render(self, request, form):
        data = XacThucCtrl(request).layFormDoiMatKhau()
        data.update(form_doi_mat_khau=form, mo_doi_mat_khau=True)
        return render(request, 'tai_khoan/doi_mat_khau.html', data)

    def get(self, request):
        # UC03 b1: hộp thoại trong layout khách hoặc nội bộ.
        return self._render(request, DuLieuDoiMatKhau())

    def post(self, request):
        form = DuLieuDoiMatKhau(request.POST)
        if form.is_valid():
            try:
                home = XacThucCtrl(request).doiMatKhau(**form.cleaned_data)
            except LoiTaiKhoan as exc:
                gan_loi_tai_khoan(form, exc.loi)
            else:
                messages.success(request, 'Đổi mật khẩu thành công.')
                return redirect(home)
        return self._render(request, form)


@method_decorator(never_cache, name='dispatch')
class FormNguoiDung(VaiTroYeuCau, View):
    vai_tro = ('QUAN_TRI',)
    thao_tac = 'danh_sach'

    def _render_form(self, request, ctrl, user_id, form=None, temporary=None):
        data = ctrl.layFormNguoiDung(user_id)
        if form is None:
            form = DuLieuNguoiDung(initial=data['initial'])
        if not data['la_nhan_vien']:
            form.fields.pop('vai_tro', None)
        data.update(form=form, mat_khau_tam=temporary, man_hinh='Người dùng', tab_hien_tai='nguoi_dung')
        return render(request, 'trangquantri/nguoi_dung_form.html', data)

    def get(self, request, nguoi_dung_id=None):
        ctrl = TaiKhoanCtrl(request.user)
        if self.thao_tac == 'khoa':
            return HttpResponseNotAllowed(['POST'])
        if self.thao_tac == 'danh_sach':
            form = DuLieuLocNguoiDung(request.GET)
            users = ctrl.layDanhSachNguoiDung(form.cleaned_data) if form.is_valid() else []
            return render(request, 'trangquantri/nguoi_dung.html', {
                'form_loc': form, 'cac_nguoi_dung': users, 'man_hinh': 'Người dùng', 'tab_hien_tai': 'nguoi_dung'})
        try:
            return self._render_form(request, ctrl, nguoi_dung_id)
        except NguoiDung.DoesNotExist:
            raise Http404 from None

    def post(self, request, nguoi_dung_id=None):
        if self.thao_tac == 'danh_sach':
            return HttpResponseNotAllowed(['GET'])
        ctrl = TaiKhoanCtrl(request.user)
        try:
            info = ctrl.layFormNguoiDung(nguoi_dung_id)
            if self.thao_tac == 'khoa':
                if request.POST.get('khoa') not in ('0', '1'):
                    raise Http404
                try:
                    result = ctrl.khoaTaiKhoan(nguoi_dung_id, request.POST['khoa'] == '1')
                except LoiTaiKhoan as exc:
                    form = DuLieuNguoiDung(info['initial'])
                    form.is_valid()
                    gan_loi_tai_khoan(form, exc.loi)
                    return self._render_form(request, ctrl, nguoi_dung_id, form)
            else:
                form = DuLieuNguoiDung(request.POST)
                if not info['la_nhan_vien']:
                    form.fields.pop('vai_tro', None)
                if not form.is_valid():
                    return self._render_form(request, ctrl, nguoi_dung_id, form)
                try:
                    result = ctrl.luuNhanVien(form.cleaned_data, nguoi_dung_id)
                except LoiTaiKhoan as exc:
                    gan_loi_tai_khoan(form, exc.loi)
                    return self._render_form(request, ctrl, nguoi_dung_id, form)
            if result['mat_khau_tam']:
                # Không PRG bằng session/messages: mật khẩu chỉ ở đúng response tạo này.
                return self._render_form(request, ctrl, result['nguoi_dung_id'], temporary=result['mat_khau_tam'])
            messages.success(request, 'Đã lưu tài khoản.')
            if result['trang_chu']:
                return redirect(result['trang_chu'])
            return redirect('nguoi_dung_sua', nguoi_dung_id=result['nguoi_dung_id'])
        except NguoiDung.DoesNotExist:
            raise Http404 from None
