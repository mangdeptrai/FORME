"""Lớp biên M5: FormThanhToan (UC08)."""
from django.contrib import messages
from django.http import Http404, HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views import View

from apigateway.quyen import VaiTroYeuCau
from .dieu_khien import DON, KHOAN_PHAI_THU, LoiThanhToan, ThanhToanCtrl
from .du_lieu import DuLieuKyCongNo, DuLieuTraNo
from .models import GiaoDichThanhToan, KhoanPhaiThu


class FormThanhToan(VaiTroYeuCau, View):
    """KH-05 "Thanh toán ngay", trang Công nợ "Trả nợ" – UC08, Hình 3.12 (FormThanhToan)."""
    vai_tro = ('KHACH_HANG',)
    thao_tac = ''

    def get(self, request, **kwargs):
        if self.thao_tac != 'ket_qua':
            return HttpResponseNotAllowed(['POST'])
        try:
            data = ThanhToanCtrl(request.user).layKetQua(request.GET.get('maGD', ''))  # tt39–42.
        except GiaoDichThanhToan.DoesNotExist:
            raise Http404 from None
        data['man_hinh'] = 'Kết quả thanh toán'
        return render(request, 'congkhachhang/ket_qua_thanh_toan.html', data)  # tt43.

    def post(self, request, maDon=None, khoanId=None, **kwargs):
        from m3_ban_hang.models import DonHang
        ctrl = ThanhToanCtrl(request.user)
        try:
            if self.thao_tac == 'don':
                order = DonHang.objects.get(ma_don=maDon)
                quay_ve = redirect('m3:chi_tiet_don', maDon)
                url = ctrl.taoThanhToan((DON, order.pk))  # tt1–2 chonThanhToan -> taoThanhToan.
            elif self.thao_tac == 'tra_no':
                quay_ve = redirect('m5:cong_no_ca_nhan')
                form = DuLieuTraNo(request.POST)
                if not form.is_valid():
                    messages.error(request, 'Số tiền phải lớn hơn 0.')
                    return quay_ve
                url = ctrl.taoThanhToan((KHOAN_PHAI_THU, khoanId), form.cleaned_data['so_tien'])
            else:
                return HttpResponseNotAllowed(['GET'])
        except (DonHang.DoesNotExist, KhoanPhaiThu.DoesNotExist):
            raise Http404 from None
        except LoiThanhToan as exc:
            messages.error(request, str(exc))
            return quay_ve
        return redirect(url)  # tt13 chuyenSangTrangCong.


class FormGhiThu(VaiTroYeuCau, View):
    """NB-03 tab "Ghi nhận thu" – UC19, Hình 3.14a (FormGhiThu)."""
    vai_tro = ('KE_TOAN',)

    def _hienThi(self, request, form=None, ket_qua=None, loi=None, status=200):
        from django.utils import timezone
        from .du_lieu import DuLieuGhiThu
        ctrl = ThanhToanCtrl(request.user)
        tu_khoa = request.GET.get('q', '').strip()[:50]
        data = ctrl.layTrangGhiThu(tu_khoa)  # UC19 b1.
        if form is None:
            chon = request.GET.get('doi_tuong', '')
            form = DuLieuGhiThu(cac_doi_tuong=data['cac_doi_tuong'],
                                initial={'doi_tuong': chon, 'ngay_thu': timezone.localdate()})
        data.update(form=form, ket_qua=ket_qua, loi=loi, tu_khoa=tu_khoa, man_hinh='Ghi nhận thu')
        return render(request, 'tai_chinh/ghi_thu.html', data, status=status)

    def get(self, request):
        return self._hienThi(request)

    def post(self, request):
        from m3_ban_hang.models import DonHang
        from .du_lieu import DuLieuGhiThu
        ctrl = ThanhToanCtrl(request.user)
        form = DuLieuGhiThu(request.POST, request.FILES, cac_doi_tuong=ctrl.layTrangGhiThu()['cac_doi_tuong'])
        if not form.is_valid():
            return self._hienThi(request, form=form)  # UC19 A2: yêu cầu sửa, chưa ghi nhận.
        d = form.cleaned_data
        try:
            ket_qua = ctrl.ghiThu(ctrl.docMaDoiTuong(d['doi_tuong']), d['so_tien'], d['ma_tham_chieu'],
                                  phuongThuc=d['phuong_thuc'], ngayThu=d['ngay_thu'], chungTu=d['chung_tu'])
        except LoiThanhToan as exc:
            form.add_error('chung_tu' if exc.ma == 'chung_tu' else None, str(exc))
            return self._hienThi(request, form=form)
        except (DonHang.DoesNotExist, KhoanPhaiThu.DoesNotExist):
            raise Http404 from None
        if ket_qua['da_ghi']:
            return self._hienThi(request, form=form, ket_qua=ket_qua)  # UC19 A1: hiện giao dịch đã ghi.
        messages.success(request, f"Đã ghi nhận khoản thu {ket_qua['giao_dich'].ma_tham_chieu}.")
        return redirect('m5:ghi_thu')


class FormCongNoCaNhan(VaiTroYeuCau, View):
    """Trang Công nợ của khách – UC11 (docs/03 mục 3.5, FormCongNoCaNhan)."""
    vai_tro = ('KHACH_HANG',)

    def get(self, request):
        from .dieu_khien import TaiChinhCongNoCtrl
        data = TaiChinhCongNoCtrl(request.user).xemCongNoCaNhan()
        data['man_hinh'] = 'Công nợ'
        return render(request, 'congkhachhang/cong_no.html', data)


class FormCongNo(VaiTroYeuCau, View):
    """NB-03 "Công nợ khách hàng" – UC20, Hình 6.8 (FormCongNo)."""
    vai_tro = ('KE_TOAN',)
    thao_tac = ''

    def get(self, request, khachId=None):
        from django.http import HttpResponse
        from m1_tai_khoan.models import KhachHang
        from .dieu_khien import TaiChinhCongNoCtrl
        ctrl = TaiChinhCongNoCtrl(request.user)
        bo_loc = request.GET.get('loc', '')
        chon = request.GET.get('khach', '')
        form_ky = DuLieuKyCongNo(request.GET or None)
        ky = form_ky.cleaned_data if form_ky.is_valid() else {}  # Kỳ sai -> báo lỗi ở ô, không lọc kỳ.
        thang, nam = ky.get('thang'), ky.get('nam')
        if khachId is None and chon.isdigit():
            # Form chọn khách (GET) -> đường dẫn theo khachId, giữ bộ lọc và kỳ.
            from django.urls import reverse
            tham_so = request.GET.copy()
            tham_so.pop('khach', None)
            return redirect(reverse('m5:cong_no_khach', args=[int(chon)]) + (f'?{tham_so.urlencode()}' if tham_so else ''))
        try:
            if self.thao_tac == 'nhac_no':
                noi_dung, khach = ctrl.xuatNhacNo(khachId, bo_loc, thang, nam)
                response = HttpResponse(noi_dung, content_type='application/vnd.openxmlformats-officedocument.'
                                                                'spreadsheetml.sheet')
                response['Content-Disposition'] = f'attachment; filename="nhac-no-{khach.ma_khach_hang}.xlsx"'
                return response
            data = ctrl.theoDoiCongNo(khachId, bo_loc, thang, nam)
        except KhachHang.DoesNotExist:
            raise Http404 from None
        if khachId is None:
            data['man_hinh'] = 'Công nợ khách hàng'
        else:
            data['man_hinh'] = f"Công nợ khách hàng – {data['khach'].ten_cua_hang}"
        data['form_ky'] = form_ky if request.GET else DuLieuKyCongNo()
        data['tham_so'] = request.GET.urlencode()
        return render(request, 'tai_chinh/cong_no.html', data)


class FormHoanTien(VaiTroYeuCau, View):
    """NB-03 "Đề nghị hoàn tiền" – UC21 (FormHoanTien, Bảng 6.3 tab Tiền chờ hoàn – Đề nghị hoàn)."""
    vai_tro = ('KE_TOAN',)
    thao_tac = ''

    def _hienThi(self, request, deNghiId=None, loi=None, form_tu_choi=None, form_thu_cong=None):
        from m6_hau_ban_hang.models import DeNghiHoanTien
        from .du_lieu import DuLieuHoanThuCong, DuLieuTuChoiHoan
        ctrl = ThanhToanCtrl(request.user)
        if deNghiId is None:
            data = ctrl.layDanhSachHoanTien()
            data.update(man_hinh='Đề nghị hoàn tiền', loi=loi)
            return render(request, 'tai_chinh/hoan_tien.html', data)
        try:
            data = ctrl.xemDeNghiHoan(deNghiId)  # UC21 b1.
        except DeNghiHoanTien.DoesNotExist:
            raise Http404 from None
        data.update(man_hinh=f'Đề nghị hoàn tiền #{deNghiId}', loi=loi,
                    form_tu_choi=form_tu_choi or DuLieuTuChoiHoan(), form_thu_cong=form_thu_cong or DuLieuHoanThuCong())
        return render(request, 'tai_chinh/chi_tiet_hoan_tien.html', data)

    def get(self, request, deNghiId=None):
        if self.thao_tac:
            return HttpResponseNotAllowed(['POST'])
        return self._hienThi(request, deNghiId)

    def post(self, request, deNghiId=None):
        from m6_hau_ban_hang.models import DeNghiHoanTien
        from .du_lieu import DuLieuHoanThuCong, DuLieuTuChoiHoan
        ctrl = ThanhToanCtrl(request.user)
        try:
            if self.thao_tac == 'duyet':
                ctrl.duyetHoanTien(deNghiId)  # UC21 b2.
                messages.success(request, f'Đã duyệt đề nghị hoàn tiền #{deNghiId}.')
            elif self.thao_tac == 'tu_choi':
                form = DuLieuTuChoiHoan(request.POST)
                if not form.is_valid():
                    return self._hienThi(request, deNghiId, form_tu_choi=form)
                ctrl.tuChoiHoanTien(deNghiId, form.cleaned_data['ly_do'])  # UC21 A5.
                messages.success(request, f'Đã từ chối đề nghị hoàn tiền #{deNghiId}.')
            elif self.thao_tac == 'thuc_hien':
                form = None
                if 'ma_tham_chieu' in request.POST:
                    form = DuLieuHoanThuCong(request.POST, request.FILES)
                    if not form.is_valid():
                        return self._hienThi(request, deNghiId, form_thu_cong=form)
                try:
                    hoan = ctrl.thucHienHoan(deNghiId, maThamChieu=form.cleaned_data['ma_tham_chieu'] if form else '',
                                             chungTu=form.cleaned_data['chung_tu'] if form else None)  # UC21 b3–5.
                except LoiThanhToan as exc:
                    if form is not None and exc.ma == 'chung_tu':
                        form.add_error('chung_tu', str(exc))
                        return self._hienThi(request, deNghiId, form_thu_cong=form)
                    # Lỗi khác hiện ở thông báo chung: khung nhập có thể đã ẩn (đề nghị không còn Đã duyệt).
                    return self._hienThi(request, deNghiId, loi=str(exc), form_thu_cong=form)
                nhan = {'THANH_CONG': 'thành công', 'THAT_BAI': 'thất bại – cổng từ chối, có thể thử lại',
                        'CHO_XAC_MINH': 'chưa nhận được kết quả – chờ đối soát',
                        'CAN_DOI_SOAT': 'cần đối soát'}[hoan.trang_thai]
                (messages.success if hoan.trang_thai == 'THANH_CONG' else messages.warning)(
                    request, f'Giao dịch hoàn {hoan.ma_tham_chieu} {f"{hoan.so_tien:,.0f}".replace(",", ".")} đ: {nhan}.')
            else:
                return HttpResponseNotAllowed(['GET'])
        except LoiThanhToan as exc:
            return self._hienThi(request, deNghiId, loi=str(exc))
        except DeNghiHoanTien.DoesNotExist:
            raise Http404 from None
        return redirect('m5:chi_tiet_hoan_tien', deNghiId=deNghiId)


class FormChiPhi(VaiTroYeuCau, View):
    """NB-03 tab "Chi phí" – UC22 (Bảng 2.26; FormChiPhi, docs/07 7.2)."""
    vai_tro = ('KE_TOAN',)
    thao_tac = ''

    def _hienThi(self, request, form=None, chiPhiId=None, loi=None, huy=False):
        from .dieu_khien import TaiChinhCongNoCtrl
        from .du_lieu import DuLieuChiPhi
        from .models import ChiPhi
        ctrl = TaiChinhCongNoCtrl(request.user)
        if chiPhiId is None:
            data = ctrl.layDanhSachChiPhi()
            form = form or DuLieuChiPhi(initial={'ngay_phat_sinh': timezone.localdate()})
            data.update(form=form, loi=loi, man_hinh='Chi phí')
            return render(request, 'tai_chinh/chi_phi.html', data)
        try:
            data = ctrl.xemChiPhi(chiPhiId)
        except ChiPhi.DoesNotExist:
            raise Http404 from None
        c = data['chi_phi']
        if huy:
            # UC22 b5: bước xác nhận hủy bằng form POST.
            data.update(loi=loi, man_hinh=f'Hủy chi phí #{c.pk}')
            return render(request, 'tai_chinh/huy_chi_phi.html', data)
        form = form or DuLieuChiPhi(sua=True, initial={'loai_chi_phi': c.loai_chi_phi, 'so_tien': int(c.so_tien),
                                                       'ngay_phat_sinh': c.ngay_phat_sinh, 'mo_ta': c.mo_ta})
        data.update(form=form, loi=loi, man_hinh=f'Sửa chi phí #{c.pk}')
        return render(request, 'tai_chinh/sua_chi_phi.html', data)

    def get(self, request, chiPhiId=None):
        return self._hienThi(request, chiPhiId=chiPhiId, huy=self.thao_tac == 'huy')

    def post(self, request, chiPhiId=None):
        from .dieu_khien import TaiChinhCongNoCtrl
        from .du_lieu import DuLieuChiPhi
        from .models import ChiPhi
        ctrl = TaiChinhCongNoCtrl(request.user)
        if self.thao_tac == 'huy':
            try:
                ctrl.huyChiPhi(chiPhiId)  # UC22 b5.
            except ChiPhi.DoesNotExist:
                raise Http404 from None
            except LoiThanhToan as exc:
                return self._hienThi(request, chiPhiId=chiPhiId, loi=str(exc), huy=True)
            messages.success(request, f'Đã hủy chi phí #{chiPhiId}.')
            return redirect('m5:chi_phi')
        sua = self.thao_tac == 'sua'
        if sua:
            try:
                ctrl.xemChiPhi(chiPhiId)  # Quyền và tồn tại trước khi kiểm dữ liệu nhập.
            except ChiPhi.DoesNotExist:
                raise Http404 from None
        form = DuLieuChiPhi(request.POST, request.FILES, sua=sua)
        if not form.is_valid():
            return self._hienThi(request, form=form, chiPhiId=chiPhiId)  # UC22 A1: báo lỗi, không lưu.
        d = form.cleaned_data
        try:
            if sua:
                c = ctrl.suaChiPhi(chiPhiId, d['loai_chi_phi'], d['so_tien'], d['ngay_phat_sinh'], d['mo_ta'],
                                   d['chung_tu'])  # UC22 b5.
                messages.success(request, f'Đã sửa chi phí #{c.pk}.')
            else:
                c = ctrl.ghiChiPhi(d['loai_chi_phi'], d['so_tien'], d['ngay_phat_sinh'], d['mo_ta'],
                                   d['chung_tu'])  # UC22 b3–4.
                messages.success(request, f'Đã ghi chi phí #{c.pk}.')
        except LoiThanhToan as exc:
            truong = exc.ma if exc.ma in form.fields else None
            if exc.ma == 'he_thong':
                return self._hienThi(request, form=form, chiPhiId=chiPhiId, loi=str(exc))
            form.add_error(truong, str(exc))  # UC22 A1.
            return self._hienThi(request, form=form, chiPhiId=chiPhiId)
        return redirect('m5:chi_phi')



class FormDoiSoat(VaiTroYeuCau, View):
    """NB-03 "Ghi nhận thu" – danh sách Cần đối soát (Q3): Xác nhận / Từ chối (Hình 3.15, UC08 A4; lát 4.8)."""
    vai_tro = ('KE_TOAN',)
    thao_tac = ''

    def post(self, request, gdId):
        ctrl = ThanhToanCtrl(request.user)
        try:
            if self.thao_tac == 'xac_nhan':
                gd = ctrl.xacNhanDoiSoat(gdId)
                messages.success(request, f'Đã xác nhận giao dịch {gd.ma_tham_chieu} hợp lệ.')
            else:
                gd = ctrl.tuChoiDoiSoat(gdId, request.POST.get('ly_do', '')[:200])
                messages.success(request, f'Đã từ chối giao dịch {gd.ma_tham_chieu}.')
        except GiaoDichThanhToan.DoesNotExist:
            raise Http404 from None
        except LoiThanhToan as exc:
            messages.error(request, str(exc))
        return redirect('m5:ghi_thu')
