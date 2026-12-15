"""Lớp biên M6: FormYeuCauHuyTra (UC10, KH-05 hộp thoại), FormXetDuyetYeuCau (UC14, NB-01 tab Yêu cầu)."""
from django.contrib import messages
from django.http import Http404, HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.views import View

from apigateway.quyen import VaiTroYeuCau
from .dieu_khien import HauBanHangCtrl, LoiHauBanHang
from .du_lieu import (DuLieuDeNghiHoanYeuCau, DuLieuDuyetDoi, DuLieuTuChoiYeuCau, DuLieuYeuCauDoi, DuLieuYeuCauHuy,
                      DuLieuYeuCauTra)
from .models import YeuCauHuyTra


class FormYeuCauHuyTra(VaiTroYeuCau, View):
    """KH-05 hộp thoại "Gửi yêu cầu hủy, trả, đổi" (Bảng 6.3) – trang riêng vì không dùng JavaScript."""
    vai_tro = ('KHACH_HANG',)

    def _hienThi(self, request, maDon, form=None, form_tra=None, form_doi=None, loi=None, loai=None, status=200):
        from m3_ban_hang.models import DonHang
        try:
            data = HauBanHangCtrl(request.user).moFormYeuCau(maDon)  # UC10 b1.
        except DonHang.DoesNotExist:
            raise Http404 from None
        # UC10 b2: khách chọn loại yêu cầu (Trả hoặc Đổi) qua tham số ?loai=DOI, không dùng JavaScript.
        loai = loai or ('DOI' if request.GET.get('loai') == 'DOI' and data['cho_doi'] else 'TRA')
        form_tra = form_tra or DuLieuYeuCauTra(cac_dong=data['cac_dong_tra'])
        form_doi = form_doi or DuLieuYeuCauDoi(cac_dong=data['cac_dong_doi'])
        data.update(form=form or DuLieuYeuCauHuy(), form_tra=form_tra, form_doi=form_doi, loi=loi, loai_chon=loai,
                    cac_dong_tra_form=[{**r, 'o': form_tra[f"so_luong_{r['dong'].pk}"]} for r in data['cac_dong_tra']],
                    cac_dong_doi_form=[{**r, 'o': form_doi[f"so_luong_{r['dong'].pk}"],
                                        'chon': form_doi[f"bien_the_doi_{r['dong'].pk}"]} for r in data['cac_dong_doi']],
                    man_hinh=(f'Yêu cầu {"đổi" if loai == "DOI" else "trả"} hàng đơn {maDon}' if data['cho_tra']
                              else f'Yêu cầu hủy đơn {maDon}'))
        return render(request, 'congkhachhang/kh05_yeu_cau.html', data, status=status)

    def get(self, request, maDon):
        return self._hienThi(request, maDon)

    def _postTra(self, request, maDon):
        # UC10 b2–5 với Trả.
        from m3_ban_hang.models import DonHang
        ctrl = HauBanHangCtrl(request.user)
        try:
            cac_dong = ctrl.moFormYeuCau(maDon)['cac_dong_tra']
        except DonHang.DoesNotExist:
            raise Http404 from None
        form = DuLieuYeuCauTra(request.POST, request.FILES, cac_dong=cac_dong)
        if not form.is_valid():
            return self._hienThi(request, maDon, form_tra=form)
        try:
            yc, lap = ctrl.guiYeuCau(maDon, 'TRA', form.cleaned_data['ly_do'], form.cacDong(),
                                     form.cleaned_data['anh'])
        except LoiHauBanHang as exc:
            return self._hienThi(request, maDon, form_tra=form, loi=str(exc))  # UC10 A1.
        if lap:
            messages.info(request, f'Đã có yêu cầu trả {yc.ma_yeu_cau} ({yc.get_trang_thai_display()}).')  # A2.
        else:
            messages.success(request, f'Đã gửi yêu cầu trả {yc.ma_yeu_cau}, chờ nhân viên bán hàng duyệt.')
        return redirect('m3:chi_tiet_don', maDon=maDon)

    def _postDoi(self, request, maDon):
        # UC10 b2–5 với Đổi.
        from m3_ban_hang.models import DonHang
        ctrl = HauBanHangCtrl(request.user)
        try:
            cac_dong = ctrl.moFormYeuCau(maDon)['cac_dong_doi']
        except DonHang.DoesNotExist:
            raise Http404 from None
        form = DuLieuYeuCauDoi(request.POST, request.FILES, cac_dong=cac_dong)
        if not form.is_valid():
            return self._hienThi(request, maDon, form_doi=form, loai='DOI')
        try:
            yc, lap = ctrl.guiYeuCau(maDon, 'DOI', form.cleaned_data['ly_do'], form.cacDong(),
                                     form.cleaned_data['anh'], form.cacDoi())
        except LoiHauBanHang as exc:
            return self._hienThi(request, maDon, form_doi=form, loi=str(exc), loai='DOI')  # UC10 A1.
        if lap:
            messages.info(request, f'Đã có yêu cầu đổi {yc.ma_yeu_cau} ({yc.get_trang_thai_display()}).')  # A2.
        else:
            messages.success(request, f'Đã gửi yêu cầu đổi {yc.ma_yeu_cau}, chờ nhân viên bán hàng duyệt.')
        return redirect('m3:chi_tiet_don', maDon=maDon)

    def post(self, request, maDon):
        from m3_ban_hang.models import DonHang
        if request.POST.get('loai') == 'TRA':
            return self._postTra(request, maDon)
        if request.POST.get('loai') == 'DOI':
            return self._postDoi(request, maDon)
        form = DuLieuYeuCauHuy(request.POST)
        if not form.is_valid():
            return self._hienThi(request, maDon, form=form)
        try:
            yc, lap = HauBanHangCtrl(request.user).guiYeuCau(maDon, 'HUY', form.cleaned_data['ly_do'])  # UC10 b2–5.
        except DonHang.DoesNotExist:
            raise Http404 from None
        except LoiHauBanHang as exc:
            return self._hienThi(request, maDon, form=form, loi=str(exc))  # UC10 A1.
        if lap:
            messages.info(request, f'Đơn đã có yêu cầu hủy {yc.ma_yeu_cau} ({yc.get_trang_thai_display()}).')  # A2.
        else:
            messages.success(request, f'Đã gửi yêu cầu hủy {yc.ma_yeu_cau}, chờ nhân viên bán hàng duyệt.')
        return redirect('m3:chi_tiet_don', maDon=maDon)


class FormAnhBangChung(VaiTroYeuCau, View):
    """Kỹ thuật cho FormXetDuyetYeuCau (UC14 b1): phục vụ ảnh bằng chứng (lưu ngoài MEDIA_ROOT) cho NV bán hàng."""
    vai_tro = ('BAN_HANG',)

    def get(self, request, maYeuCau, tenTep):
        from django.http import FileResponse
        try:
            duong_dan = HauBanHangCtrl(request.user).layAnhBangChung(maYeuCau, tenTep)
        except YeuCauHuyTra.DoesNotExist:
            raise Http404 from None
        if duong_dan is None:
            raise Http404
        return FileResponse(open(duong_dan, 'rb'))


class FormXetDuyetYeuCau(VaiTroYeuCau, View):
    """NB-01 tab "Yêu cầu hủy/trả/đổi" – UC14 (hộp thoại Duyệt, Từ chối, Lập đề nghị hoàn – Bảng 6.3)."""
    vai_tro = ('BAN_HANG',)
    thao_tac = ''

    def _hienThi(self, request, maYeuCau=None, loi=None, form_tu_choi=None, form_hoan=None, form_duyet=None,
                 ket_noi=False, status=200):
        ctrl = HauBanHangCtrl(request.user)
        if maYeuCau is None:
            data = ctrl.layDanhSachYeuCau()
            data.update(man_hinh='Hàng đợi bán hàng – Yêu cầu hủy/trả/đổi', tab_ban_hang='yeu_cau', loi=loi)
            return render(request, 'ban_hang/yeu_cau.html', data, status=status)
        try:
            data = ctrl.xemYeuCau(maYeuCau)  # UC14 b1.
        except YeuCauHuyTra.DoesNotExist:
            raise Http404 from None
        from m4_kho_giao_hang.du_lieu import DuLieuVanDonThuCong
        form_duyet = form_duyet or DuLieuDuyetDoi(cac_dong=data['cac_dong'])
        data.update(man_hinh=f'Yêu cầu {maYeuCau}', tab_ban_hang='yeu_cau', loi=loi, form_duyet=form_duyet,
                    cac_dong_duyet=[{'d': d, 'o': form_duyet[f'duyet_{d.pk}']} for d in data['cac_dong']],
                    ket_noi=ket_noi, form_van_don=DuLieuVanDonThuCong(),
                    form_tu_choi=form_tu_choi or DuLieuTuChoiYeuCau(),
                    form_hoan=form_hoan or DuLieuDeNghiHoanYeuCau(initial={'so_tien': data['con_duoc_de_nghi'] or None}))
        return render(request, 'ban_hang/chi_tiet_yeu_cau.html', data, status=status)

    def get(self, request, maYeuCau=None):
        if self.thao_tac:
            return HttpResponseNotAllowed(['POST'])
        return self._hienThi(request, maYeuCau)

    def post(self, request, maYeuCau=None):
        ctrl = HauBanHangCtrl(request.user)
        try:
            if self.thao_tac == 'duyet':
                so_luong_duyet = None
                if any(k.startswith('duyet_') for k in request.POST):
                    # UC14 A3 duyệt một phần (chỉ Đổi): kiểm dữ liệu nhập cơ bản.
                    form = DuLieuDuyetDoi(request.POST, cac_dong=ctrl.xemYeuCau(maYeuCau)['cac_dong'])
                    if not form.is_valid():
                        return self._hienThi(request, maYeuCau, form_duyet=form)
                    so_luong_duyet = form.soLuongDuyet()
                kq = ctrl.duyetYeuCau(maYeuCau, so_luong_duyet)  # UC14 b2–6.
                yc, don = kq['yc'], kq['don']
                if yc.loai == 'TRA':
                    messages.success(request, f'Đã duyệt yêu cầu {maYeuCau}: đã tạo lệnh nhận hàng trả cho kho.')
                elif yc.loai == 'DOI':
                    messages.success(request, f'Đã duyệt yêu cầu {maYeuCau}: đã giữ hàng thay thế và tạo lệnh nhận '
                                              f'hàng đổi cho kho.')
                elif yc.trang_thai == 'CHO_HOAN_TIEN':
                    messages.success(request, f'Đã duyệt yêu cầu {maYeuCau}: đơn {don.ma_don} đã hủy; đã lập đề nghị '
                                              f'hoàn tiền, chờ Kế toán duyệt.')
                elif yc.trang_thai == 'HOAN_TAT':
                    messages.success(request, f'Đã duyệt yêu cầu {maYeuCau}: đơn {don.ma_don} đã hủy.')
                else:
                    messages.success(request, f'Đã duyệt yêu cầu {maYeuCau}: đã tạo lệnh nhận hàng cho kho.')
            elif self.thao_tac == 'tu_choi':
                form = DuLieuTuChoiYeuCau(request.POST)
                if not form.is_valid():
                    return self._hienThi(request, maYeuCau, form_tu_choi=form)
                ctrl.tuChoiYeuCau(maYeuCau, form.cleaned_data['ly_do'])  # UC14 A1.
                messages.success(request, f'Đã từ chối yêu cầu {maYeuCau}.')
            elif self.thao_tac == 'lap_de_nghi_hoan':
                form = DuLieuDeNghiHoanYeuCau(request.POST)
                if not form.is_valid():
                    return self._hienThi(request, maYeuCau, form_hoan=form)
                try:
                    ctrl.lapDeNghiHoanTien(maYeuCau, form.cleaned_data['so_tien'])
                except LoiHauBanHang as exc:
                    form.add_error('so_tien', str(exc))
                    return self._hienThi(request, maYeuCau, form_hoan=form)
                messages.success(request, f'Đã lập đề nghị hoàn tiền cho yêu cầu {maYeuCau}; chờ Kế toán duyệt.')
            elif self.thao_tac == 'chuyen_sang_tra':
                yc = ctrl.chuyenSangTra(maYeuCau)  # UC14 A3.
                messages.success(request, f'Khách đồng ý chuyển sang trả: yêu cầu {maYeuCau} xử lý như trả hàng; '
                                          f'đã giải phóng hàng thay thế ({yc.get_trang_thai_display()}).')
            elif self.thao_tac == 'tao_van_don_doi':
                from m4_kho_giao_hang.dieu_khien import GiaoHangCtrl, LoiGiaoHang
                try:
                    van_don = GiaoHangCtrl(request.user).taoVanDonDoi(
                        maYeuCau, request.POST.get('ma_van_don') if 'ma_van_don' in request.POST else None)
                except LoiGiaoHang as exc:
                    return self._hienThi(request, maYeuCau, loi=str(exc), ket_noi=exc.ket_noi)  # UC13 A1.
                messages.success(request, f'Đã tạo vận đơn đổi {van_don.ma_van_don}.')
            elif self.thao_tac == 'ban_giao_doi':
                from m4_kho_giao_hang.dieu_khien import GiaoHangCtrl, LoiGiaoHang
                try:
                    van_don = GiaoHangCtrl(request.user).banGiaoDoi(maYeuCau)
                except LoiGiaoHang as exc:
                    return self._hienThi(request, maYeuCau, loi=str(exc))
                messages.success(request, f'Đã bàn giao hàng đổi, vận đơn {van_don.ma_van_don}.')
            elif self.thao_tac == 'dong_phan_thieu':
                kq = ctrl.dongPhanThieu(maYeuCau)  # UC14 A5.
                messages.success(request, f'Đã đóng phần thiếu yêu cầu {maYeuCau}; yêu cầu chuyển '
                                          f'{kq["yc"].get_trang_thai_display()}.')
            else:
                return HttpResponseNotAllowed(['GET'])
        except LoiHauBanHang as exc:
            return self._hienThi(request, maYeuCau, loi=str(exc))
        except YeuCauHuyTra.DoesNotExist:
            raise Http404 from None
        return redirect('m6:chi_tiet_yeu_cau', maYeuCau=maYeuCau)
