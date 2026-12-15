"""Lớp biên UC25: nhận form, gọi Ctrl, hiển thị; không truy vấn ORM."""
from django.contrib import messages
from django.http import Http404, HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.views import View
from django.utils import timezone

from apigateway.quyen import VaiTroYeuCau
from .dieu_khien import LoiDuLieuSanPham, SanPhamGiaSiCtrl, LoiBangGia, CanhBaoGiaTang
from .du_lieu import DuLieuSanPham, DuLieuDanhMuc, BoDuLieuBienThe, DuLieuBangGia, BoDuLieuBacGia
from .models import SanPham, DanhMuc, BienThe
from .du_lieu import DuLieuChinhSachHang, DuLieuDieuChinhHang


def gan_loi(form, loi):
    for field, errors in loi.items():
        for error in errors:
            form.add_error(field if field in form.fields else None, error)


class FormSanPham(VaiTroYeuCau, View):
    vai_tro = ('QUAN_TRI',)
    thao_tac = 'danh_sach'

    def _ctrl(self, request):
        return SanPhamGiaSiCtrl(request.user)

    def _trang(self, request, ctrl, form=None, danh_muc_id=None):
        data = ctrl.layTrangSanPham()
        for row in data['cac_danh_muc']:
            dm = row['doi_tuong']
            row['form'] = form if dm.pk == danh_muc_id else DuLieuDanhMuc(initial={
                'ma_danh_muc': dm.ma_danh_muc, 'ten_danh_muc': dm.ten_danh_muc,
                'trang_thai': dm.trang_thai}, prefix=f'dm-{dm.pk}')
        data['form_danh_muc'] = form if form is not None and danh_muc_id is None else DuLieuDanhMuc(prefix='dm-moi')
        data['man_hinh'] = 'Sản phẩm'
        return render(request, 'trangquantri/san_pham.html', data)

    def _form(self, request, ctrl, san_pham_id, form=None, bo=None):
        data = ctrl.layFormSanPham(san_pham_id)
        sp = data['san_pham']
        if form is None:
            initial = {key: getattr(sp, key) for key in ('ma_san_pham', 'ten_san_pham', 'danh_muc', 'mo_ta', 'trang_thai')} if sp else {'trang_thai': 'DANG_BAN'}
            form = DuLieuSanPham(initial=initial)
        if bo is None:
            bo = BoDuLieuBienThe(initial=[{key: getattr(bt, key) for key in ('id', 'sku', 'mau_sac', 'kich_thuoc', 'trang_thai')} for bt in data['cac_bien_the']], prefix='bt')
        data.update(form=form, bo=bo, man_hinh='Sản phẩm', hang_bien_the=list(zip(bo.forms, data['cac_bien_the'] + [None] * len(bo.forms))))
        return render(request, 'trangquantri/san_pham_form.html', data)

    def get(self, request, san_pham_id=None, **kwargs):
        # UC25 b1–3: hiển thị dữ liệu do Ctrl trả, không sửa tồn hay MOQ.
        if self.thao_tac not in ('danh_sach', 'them', 'sua'):
            return HttpResponseNotAllowed(['POST'])
        ctrl = self._ctrl(request)
        try:
            return self._trang(request, ctrl) if self.thao_tac == 'danh_sach' else self._form(request, ctrl, san_pham_id)
        except (SanPham.DoesNotExist, DanhMuc.DoesNotExist, BienThe.DoesNotExist):
            raise Http404 from None


    def post(self, request, san_pham_id=None, danh_muc_id=None, bien_the_id=None):
        ctrl = self._ctrl(request)
        try:
            if self.thao_tac == 'danh_muc':
                form = DuLieuDanhMuc(request.POST, prefix=f'dm-{danh_muc_id}' if danh_muc_id else 'dm-moi')
                if form.is_valid():
                    try:
                        ctrl.luuDanhMuc(form.cleaned_data, danh_muc_id)
                    except LoiDuLieuSanPham as exc:
                        gan_loi(form, exc.loi)
                    else:
                        messages.success(request, 'Đã lưu danh mục.')
                        return redirect('m2:san_pham')
                return self._trang(request, ctrl, form, danh_muc_id)
            if self.thao_tac in ('them', 'sua'):
                form = DuLieuSanPham(request.POST, request.FILES)
                bo = BoDuLieuBienThe(request.POST, prefix='bt')
                if 'goi_y_sku' in request.POST:
                    data = request.POST.copy()
                    for i, row in enumerate(bo.forms):
                        if not row['sku'].value() and row['mau_sac'].value() and row['kich_thuoc'].value():
                            data[f'bt-{i}-sku'] = ctrl.goiYSku(
                                request.POST.get('ma_san_pham', ''), row['mau_sac'].value(), row['kich_thuoc'].value())
                    return self._form(request, ctrl, san_pham_id, form, BoDuLieuBienThe(data, prefix='bt'))
                valid_form, valid_bo = form.is_valid(), bo.is_valid()
                if valid_form and valid_bo:
                    values = dict(form.cleaned_data)
                    image = values.pop('anh')
                    try:
                        sp = ctrl.luuSanPham(values, bo.cleaned_data, san_pham_id, anh=image)
                    except LoiDuLieuSanPham as exc:
                        gan_loi(form, exc.loi)
                        for i, errors in exc.bien_the.items():
                            gan_loi(bo.forms[i], errors)
                    except OSError:
                        form.add_error('anh', 'Không lưu được ảnh; dữ liệu đã được hoàn tác. Vui lòng thử lại.')
                    else:
                        messages.success(request, 'Đã lưu sản phẩm và biến thể.')
                        return redirect('m2:sua_san_pham', san_pham_id=sp.pk)
                return self._form(request, ctrl, san_pham_id, form, bo)
            # UC25 A2: chỉ POST có CSRF; nút bị ẩn không thay thế kiểm tra Ctrl.
            try:
                if self.thao_tac == 'xoa_san_pham':
                    ctrl.xoaSanPham(san_pham_id)
                elif self.thao_tac == 'xoa_bien_the':
                    ctrl.xoaBienThe(bien_the_id)
                elif self.thao_tac == 'xoa_danh_muc':
                    ctrl.xoaDanhMuc(danh_muc_id)
                elif self.thao_tac == 'ngung_san_pham':
                    ctrl.ngungBan(san_pham_id=san_pham_id)
                elif self.thao_tac == 'ngung_bien_the':
                    ctrl.ngungBan(bien_the_id=bien_the_id)
                else:
                    raise Http404
            except LoiDuLieuSanPham as exc:
                for errors in exc.loi.values():
                    for error in errors:
                        messages.error(request, error)
            else:
                messages.success(request, 'Đã thực hiện thao tác.')
            return redirect('m2:sua_san_pham', san_pham_id=san_pham_id) if san_pham_id and self.thao_tac != 'xoa_san_pham' else redirect('m2:san_pham')
        except (SanPham.DoesNotExist, DanhMuc.DoesNotExist, BienThe.DoesNotExist):
            raise Http404 from None


class FormBangGia(VaiTroYeuCau, View):
    """UC26: form và kết quả do Ctrl trả; không truy vấn hay quyết định nghiệp vụ."""
    vai_tro = ('QUAN_TRI',)

    def _render(self, request, ctrl, san_pham_id, form=None, bo=None, canh_bao=None):
        data = ctrl.layBangGia(san_pham_id)
        current = data['phien_ban_hien_hanh']
        data.update({
            'form': form if form is not None else DuLieuBangGia(initial={
                'moq': current['moq'] if current else data['san_pham'].moq,
                'ngay_hieu_luc': timezone.localdate()}),
            'bo': bo if bo is not None else BoDuLieuBacGia(prefix='gia'),
            'canh_bao': canh_bao, 'man_hinh': 'Bảng giá', 'tab_hien_tai': 'bang_gia',
        })
        return render(request, 'trangquantri/bang_gia.html', data)

    def get(self, request, san_pham_id=None):
        ctrl = SanPhamGiaSiCtrl(request.user)
        if san_pham_id is None:
            return render(request, 'trangquantri/bang_gia_danh_sach.html', {
                'cac_san_pham': ctrl.layDanhSachBangGia(), 'man_hinh': 'Bảng giá', 'tab_hien_tai': 'bang_gia'})
        try:
            return self._render(request, ctrl, san_pham_id)
        except SanPham.DoesNotExist:
            raise Http404 from None

    def post(self, request, san_pham_id=None):
        if san_pham_id is None:
            return HttpResponseNotAllowed(['GET'])
        ctrl = SanPhamGiaSiCtrl(request.user)
        form, bo = DuLieuBangGia(request.POST), BoDuLieuBacGia(request.POST, prefix='gia')
        if 'them_bac' in request.POST:
            # Chỉ thêm ô nhập trên giao diện; UC26 không giới hạn bốn bậc mặc định.
            data = request.POST.copy()
            data['gia-TOTAL_FORMS'] = str(min(bo.total_form_count() + 1, bo.max_num))
            try:
                return self._render(request, ctrl, san_pham_id, form, BoDuLieuBacGia(data, prefix='gia'))
            except SanPham.DoesNotExist:
                raise Http404 from None
        canh_bao = None
        valid_form, valid_bo = form.is_valid(), bo.is_valid()
        try:
            if valid_form and valid_bo:
                try:
                    ctrl.taoPhienBanBangGia(san_pham_id, cac_bac=bo.cleaned_data, **form.cleaned_data)
                except CanhBaoGiaTang as exc:
                    canh_bao = str(exc)
                    for i in exc.cac_dong:
                        bo.forms[i].canh_bao = 'Đơn giá bậc này lớn hơn bậc thấp trước đó.'
                except LoiBangGia as exc:
                    gan_loi(form, exc.loi)
                    for i, errors in exc.bac_gia.items():
                        gan_loi(bo.forms[i], errors)
                else:
                    messages.success(request, 'Đã lưu phiên bản bảng giá mới.')
                    return redirect('m2:bang_gia', san_pham_id=san_pham_id)
            return self._render(request, ctrl, san_pham_id, form, bo, canh_bao)
        except SanPham.DoesNotExist:
            raise Http404 from None


class FormChinhSachHang(VaiTroYeuCau, View):
    """UC27 b1–5/A1/A2: lớp biên, mọi quyết định ở Ctrl."""
    vai_tro = ('QUAN_TRI',)
    thao_tac = 'chinh_sach'

    def _render(self, request, ctrl, form=None, manual=None):
        rows = ctrl.layChinhSachHang()
        for row in rows:
            policy = row['chinh_sach']
            initial = {name: getattr(policy, name) for name in
                       ('nguong_tu', 'ty_le_chiet_khau', 'han_muc', 'so_ngay_no')} if policy else {}
            initial.update(hang=row['hang'], ngay_hieu_luc=timezone.localdate())
            row['form'] = form if form is not None and str(form['hang'].value()) == str(row['hang'].pk) else DuLieuChinhSachHang(initial=initial, prefix=f"cs-{row['hang'].pk}")
        return render(request, 'trangquantri/chinh_sach_hang.html', {
            'cac_hang': rows, 'form_dieu_chinh': manual if manual is not None else DuLieuDieuChinhHang(),
            'man_hinh': 'Chính sách hạng'})

    def get(self, request):
        ctrl = SanPhamGiaSiCtrl(request.user)
        if self.thao_tac == 'dieu_chinh':
            return HttpResponseNotAllowed(['POST'])
        if self.thao_tac == 'lich_su':
            return render(request, 'trangquantri/lich_su_hang.html', {
                'lich_su': ctrl.layLichSuXetHang(), 'man_hinh': 'Lịch sử xét hạng'})
        return self._render(request, ctrl)

    def post(self, request):
        ctrl = SanPhamGiaSiCtrl(request.user)
        if self.thao_tac == 'lich_su':
            return HttpResponseNotAllowed(['GET'])
        if self.thao_tac == 'dieu_chinh':
            form = DuLieuDieuChinhHang(request.POST)
            if form.is_valid():
                try:
                    ctrl.dieuChinhHangThuCong(form.cleaned_data['khach_hang'].pk,
                        form.cleaned_data['hang_moi'].pk, form.cleaned_data['ly_do'])
                except LoiDuLieuSanPham as exc:
                    gan_loi(form, exc.loi)
                else:
                    messages.success(request, 'Đã điều chỉnh hạng và ghi lịch sử xét hạng.')
                    return redirect('m2:chinh_sach_hang')
            return self._render(request, ctrl, manual=form)
        rank_id = request.POST.get('hang_id', '')
        if not rank_id.isdecimal():
            raise Http404
        form = DuLieuChinhSachHang(request.POST, prefix=f'cs-{rank_id}')
        if form.is_valid():
            try:
                result = ctrl.taoPhienBanChinhSach(form.cleaned_data)
            except LoiDuLieuSanPham as exc:
                gan_loi(form, exc.loi)
            else:
                messages.success(request, 'Đã lưu phiên bản chính sách hạng mới.')
                if result['hang_kem']:
                    messages.success(request, f"Đã tạo kèm phiên bản hạng {result['hang_kem']} để giữ ngưỡng liên tục")
                return redirect('m2:chinh_sach_hang')
        return self._render(request, ctrl, form=form)
