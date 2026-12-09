"""Lớp biên M3 (Người 2): nhận form, gọi Ctrl, trả template. Không truy vấn ORM ra quyết định nghiệp vụ."""
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.urls import NoReverseMatch, reverse
from django.views import View

from apigateway.quyen import VaiTroYeuCau
from m2_san_pham_gia_si.models import BienThe, SanPham
from .dieu_khien import (BanHangCtrl, DatHangCtrl, DonNhap, LoiDuLieu, LoiHanMuc, LoiMOQ, LoiNghiepVu,
                         LoiThieuTon, LoiTongThayDoi)
from .du_lieu import DuLieuDatHang, DuLieuHenKiemTra, DuLieuLyDo, DuLieuSoTien, DuLieuTimSanPham
from .models import DonHang, DongGioHang

KHOA_DON_NHAP = 'uc07_don_nhap'


def gan_loi(form, loi):
    for truong, cac_loi in loi.items():
        for thong_bao in cac_loi:
            form.add_error(truong if truong in form.fields else None, thong_bao)


def bao_loi(request, loi):
    for cac_loi in loi.values():
        for thong_bao in cac_loi:
            messages.error(request, thong_bao)


def co_duong_dan(ten, **kwargs):
    # UC08 (lát 4.1) chưa có thì nút "Thanh toán ngay" hiện mờ, không link 404.
    try:
        return reverse(ten, kwargs=kwargs)
    except NoReverseMatch:
        return None


class FormDanhSachSanPham(VaiTroYeuCau, View):
    """KH-02 – UC04."""
    vai_tro = ('KHACH_HANG',)

    def get(self, request):
        form = DuLieuTimSanPham(request.GET or None)
        loc = form.cleaned_data if form.is_bound and form.is_valid() else {}
        data = BanHangCtrl(request.user).timSanPham(
            tu_khoa=(loc.get('tu_khoa') or '').strip(), danh_muc_id=loc.get('danh_muc'), mau=loc.get('mau') or '',
            kich_thuoc=loc.get('kich_thuoc') or '', gia_tu=loc.get('gia_tu'), gia_den=loc.get('gia_den'),
            sap_xep=loc.get('sap_xep') or 'ten', trang=request.GET.get('trang', 1))
        tham_so = request.GET.copy()
        tham_so.pop('trang', None)
        data.update(form=form, man_hinh='Sản phẩm', co_loc=bool(loc and any(loc.values())),
                    tham_so=tham_so.urlencode())
        return render(request, 'congkhachhang/kh02_san_pham.html', data)


class FormChiTietSanPham(VaiTroYeuCau, View):
    """KH-03 – UC05. POST chỉ tính lại tổng để hiển thị (không ghi CSDL)."""
    vai_tro = ('KHACH_HANG',)

    def _render(self, request, san_pham_id, so_luong=None):
        try:
            data = BanHangCtrl(request.user).xemChiTiet(san_pham_id, so_luong)
        except SanPham.DoesNotExist:
            raise Http404 from None
        except LoiNghiepVu as exc:  # UC05 A1
            messages.warning(request, str(exc))
            return redirect('m3:san_pham')
        data['man_hinh'] = data['san_pham'].ten_san_pham
        return render(request, 'congkhachhang/kh03_chi_tiet.html', data)

    def get(self, request, san_pham_id):
        return self._render(request, san_pham_id)

    def post(self, request, san_pham_id):
        so_luong = {}
        for khoa, gia_tri in request.POST.items():
            if khoa.startswith('sl_'):
                try:
                    so_luong[int(khoa[3:])] = max(int(gia_tri or 0), 0)
                except ValueError:
                    so_luong[int(khoa[3:])] = 0
        return self._render(request, san_pham_id, so_luong)


class FormGioHang(VaiTroYeuCau, View):
    """KH-04 – UC06: GET /gio-hang, POST /gio-hang/them|sua|xoa."""
    vai_tro = ('KHACH_HANG',)
    thao_tac = 'xem'

    def get(self, request):
        if self.thao_tac != 'xem':
            return HttpResponseNotAllowed(['POST'])
        data = BanHangCtrl(request.user).layGioHang()
        data['man_hinh'] = 'Giỏ hàng và đặt hàng'
        return render(request, 'congkhachhang/kh04_gio_hang.html', data)

    def post(self, request):
        ctrl = BanHangCtrl(request.user)
        try:
            if self.thao_tac == 'them':
                so = ctrl.themVaoGio({int(k[3:]): v for k, v in request.POST.items() if k.startswith('sl_') and k[3:].isdigit()})
                messages.success(request, f'Đã thêm {so} biến thể vào giỏ hàng.')
            elif self.thao_tac == 'sua':
                ctrl.suaGio(int(request.POST.get('bien_the_id', 0)), request.POST.get('so_luong', ''))
                messages.success(request, 'Đã cập nhật số lượng.')
            elif self.thao_tac == 'xoa':
                ctrl.xoaKhoiGio(int(request.POST.get('bien_the_id', 0)))
                messages.success(request, 'Đã xóa dòng khỏi giỏ.')
            else:
                raise Http404
        except LoiDuLieu as exc:  # UC06 A1: báo lỗi dòng, giỏ giữ nguyên
            bao_loi(request, exc.loi)
            if self.thao_tac == 'them' and request.POST.get('san_pham_id', '').isdigit():
                return redirect('m3:chi_tiet_san_pham', san_pham_id=int(request.POST['san_pham_id']))
        except (ValueError, BienThe.DoesNotExist, DongGioHang.DoesNotExist):
            messages.error(request, 'Dòng giỏ hàng không tồn tại.')
        return redirect('m3:gio_hang')


class FormDatHang(VaiTroYeuCau, View):
    """KH-04 – UC07, Hình 3.3: GET /dat-hang (tt 1–6), POST nhap (tt 7–21), xac-nhan (tt 22–45), chuyen-tra-truoc (tt 41–43)."""
    vai_tro = ('KHACH_HANG',)
    thao_tac = 'mo_form'

    def _trang(self, request, form=None, don_nhap=None, han_muc=None, status=200):
        ctrl = DatHangCtrl(request.user)
        data = BanHangCtrl(request.user).layGioHang()
        thong_tin = ctrl.moFormDatHang()
        if form is None:
            form = DuLieuDatHang(initial=dict(thong_tin['thong_tin_nhan'], hinh_thuc_tt='TRA_TRUOC'),
                                 mua_chiu_duoc=thong_tin['mua_chiu_duoc'])
        data.update(form=form, dat_hang=thong_tin, don_nhap=don_nhap, loi_han_muc=han_muc,
                    man_hinh='Giỏ hàng và đặt hàng', mo_form=True)
        return render(request, 'congkhachhang/kh04_gio_hang.html', data, status=status)

    def get(self, request):
        if self.thao_tac != 'mo_form':
            return HttpResponseNotAllowed(['POST'])
        request.session.pop(KHOA_DON_NHAP, None)
        return self._trang(request)

    def post(self, request):
        ctrl = DatHangCtrl(request.user)
        if self.thao_tac == 'nhap':
            thong_tin = ctrl.moFormDatHang()
            form = DuLieuDatHang(request.POST, mua_chiu_duoc=thong_tin['mua_chiu_duoc'])
            if not form.is_valid():
                return self._trang(request, form)
            try:
                don_nhap = ctrl.lapDonNhap(request.user.pk, form.cleaned_data, form.cleaned_data['hinh_thuc_tt'])
            except LoiMOQ as exc:  # A1, tt 15–16: báo tên sản phẩm và số còn thiếu, quay về giỏ
                messages.error(request, str(exc))
                return redirect('m3:gio_hang')
            except LoiDuLieu as exc:
                gan_loi(form, exc.loi)
                return self._trang(request, form)
            except LoiNghiepVu as exc:
                messages.error(request, str(exc))
                return redirect('m3:gio_hang')
            request.session[KHOA_DON_NHAP] = don_nhap.sangPhien()
            return self._trang(request, form, don_nhap)
        don_nhap = DonNhap.tuPhien(request.session.get(KHOA_DON_NHAP))
        if don_nhap is None:
            messages.warning(request, 'Phiên đặt hàng đã hết, vui lòng lập lại đơn.')
            return redirect('m3:dat_hang')
        try:
            if self.thao_tac == 'xac_nhan':
                don = ctrl.xacNhanDat(don_nhap)
            elif self.thao_tac == 'chuyen_tra_truoc':
                don = ctrl.xacNhanChuyenTraTruoc(don_nhap)
            else:
                raise Http404
        except LoiTongThayDoi as exc:  # tt 23a–23b
            request.session[KHOA_DON_NHAP] = exc.don_nhap.sangPhien()
            messages.warning(request, str(exc))
            return self._trang(request, None, exc.don_nhap)
        except LoiHanMuc as exc:  # A2, tt 41: hỏi chuyển sang trả trước
            return self._trang(request, None, don_nhap, {'ly_do': str(exc), 'con_lai': exc.han_muc_con_lai})
        except (LoiThieuTon, LoiMOQ, LoiNghiepVu) as exc:  # A3, tt 44: báo lỗi, quay về giỏ
            request.session.pop(KHOA_DON_NHAP, None)
            messages.error(request, str(exc))
            return redirect('m3:gio_hang')
        request.session.pop(KHOA_DON_NHAP, None)
        # tt 45: thông báo đặt hàng thành công; trả trước có nút "Thanh toán ngay" ở KH-05.
        messages.success(request, f'Đặt hàng thành công. Mã đơn {don.ma_don} – {don.get_trang_thai_display()}.')
        return redirect('m3:chi_tiet_don', ma_don=don.ma_don)


class FormDonHang(VaiTroYeuCau, View):
    """KH-05 – UC09: GET /don-hang, GET /don-hang/{maDon}."""
    vai_tro = ('KHACH_HANG',)

    def get(self, request, ma_don=None):
        ctrl = BanHangCtrl(request.user)
        if ma_don is None:
            trang_thai = request.GET.get('trang_thai') or None
            if trang_thai not in dict(DonHang._meta.get_field('trang_thai').choices):
                trang_thai = None
            return render(request, 'congkhachhang/kh05_don_hang.html', {
                'cac_don': ctrl.layDonCuaKhach(trang_thai), 'trang_thai_loc': trang_thai,
                'cac_trang_thai': DonHang._meta.get_field('trang_thai').choices, 'man_hinh': 'Đơn hàng của tôi'})
        try:
            data = ctrl.xemChiTietDon(ma_don)  # A1: đơn của khách khác → 403, đã ghi nhật ký (TC27)
        except DonHang.DoesNotExist:
            raise Http404 from None
        data.update(man_hinh=f'Đơn hàng {ma_don}', tab=request.GET.get('tab', 'chi_tiet'),
                    duong_dan_thanh_toan=co_duong_dan('thanh_toan_don', ma_don=ma_don))
        return render(request, 'congkhachhang/kh05_chi_tiet_don.html', data)


class FormDonNgoaiLe(VaiTroYeuCau, View):
    """NB-01 tab Đơn ngoại lệ – UC12; hộp thoại Lập đề nghị hoàn trên chi tiết đơn (Q2)."""
    vai_tro = ('BAN_HANG',)
    thao_tac = 'danh_sach'

    def get(self, request, ma_don=None):
        ctrl = DatHangCtrl(request.user)
        if self.thao_tac == 'danh_sach':
            data = ctrl.layDonNgoaiLe()
            data.update(man_hinh='Hàng đợi bán hàng – Đơn ngoại lệ', tab='ngoai_le')
            return render(request, 'trangquantri/nb01_ngoai_le.html', data)
        if self.thao_tac != 'chi_tiet':
            return HttpResponseNotAllowed(['POST'])
        return self._chiTiet(request, ma_don)

    def _chiTiet(self, request, ma_don, **forms):
        try:
            data = DatHangCtrl(request.user).xemDonNgoaiLe(ma_don)
        except DonHang.DoesNotExist:
            raise Http404 from None
        except LoiNghiepVu as exc:
            messages.warning(request, str(exc))
            return redirect('m3:ngoai_le')
        data.update(man_hinh=f'Đơn ngoại lệ {ma_don}', tab='ngoai_le',
                    form_huy=forms.get('form_huy') or DuLieuLyDo(),
                    form_hen=forms.get('form_hen') or DuLieuHenKiemTra(),
                    form_so_tien=forms.get('form_so_tien') or DuLieuSoTien(initial={'so_tien': data['co_the_de_nghi']}))
        return render(request, 'trangquantri/nb01_don_chi_tiet.html', data,
                      status=400 if any(forms.values()) else 200)

    def post(self, request, ma_don):
        ctrl = DatHangCtrl(request.user)
        try:
            if self.thao_tac == 'giu_lai':
                don = ctrl.giuLaiHang(ma_don)
                messages.success(request, f'Đã giữ lại hàng; đơn {don.ma_don} chuyển {don.get_trang_thai_display()}.')
                return redirect('m3:ngoai_le')
            if self.thao_tac == 'huy':
                form = DuLieuLyDo(request.POST)
                if not form.is_valid():
                    return self._chiTiet(request, ma_don, form_huy=form)
                kq = ctrl.huyDonNgoaiLe(ma_don, form.cleaned_data['ly_do'])
                messages.success(request, f'Đã hủy đơn {ma_don}.')
                if kq['da_thu'] > 0:
                    messages.warning(request, 'Đơn đã thu tiền: hãy lập đề nghị hoàn tiền để Kế toán duyệt (UC21).')
                    return redirect('m3:don_ngoai_le', ma_don=ma_don)
                return redirect('m3:ngoai_le')
            if self.thao_tac == 'hen_kiem_tra':
                form = DuLieuHenKiemTra(request.POST)
                if not form.is_valid():
                    return self._chiTiet(request, ma_don, form_hen=form)
                try:
                    ctrl.henKiemTraLai(ma_don, form.cleaned_data['ngay_hen'], form.cleaned_data['ghi_chu'])
                except LoiDuLieu as exc:
                    gan_loi(form, exc.loi)
                    return self._chiTiet(request, ma_don, form_hen=form)
                messages.success(request, 'Đã ghi ngày hẹn kiểm tra lại.')
            elif self.thao_tac == 'lap_de_nghi_hoan':
                form = DuLieuSoTien(request.POST)
                if not form.is_valid():
                    return self._chiTiet(request, ma_don, form_so_tien=form)
                try:
                    ctrl.lapDeNghiHoanTien(ma_don, form.cleaned_data['so_tien'])
                except LoiDuLieu as exc:
                    gan_loi(form, exc.loi)
                    return self._chiTiet(request, ma_don, form_so_tien=form)
                messages.success(request, 'Đã lập đề nghị hoàn tiền, chờ Kế toán duyệt.')
            else:
                raise Http404
        except DonHang.DoesNotExist:
            raise Http404 from None
        except LoiNghiepVu as exc:
            messages.error(request, str(exc))
        return redirect('m3:don_ngoai_le', ma_don=ma_don)
