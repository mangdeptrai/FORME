"""Form* chỉ nhận form, gọi KhoCtrl, hiển thị; không truy vấn ORM nghiệp vụ."""
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.views import View

from apigateway.quyen import VaiTroYeuCau
from .dieu_khien import KhoCtrl, LoiKho, GiaoHangCtrl, LoiGiaoHang
from .du_lieu import (BoDuLieuNhapKho, DuLieuTraCuuTon, DuLieuQuetMa, DuLieuVanDonThuCong,
                      DuLieuCapNhatThuCong, DuLieuPhanLoai, DuLieuLapKiemKe, DuLieuChotDem, DuLieuTuChoiKiemKe)
from .models import PhieuNhap, PhieuKiemKe
from m2_san_pham_gia_si.models import BienThe
from m3_ban_hang.models import DonHang


class FormNhapKho(VaiTroYeuCau, View):
    vai_tro = ('KHO',)
    thao_tac = ''

    def _hienThi(self, request, maPhieu=None, bo=None, loi=None):
        try:
            data = KhoCtrl(request.user).layTrangNhap(maPhieu)
        except PhieuNhap.DoesNotExist:
            raise Http404 from None
        data.update(bo=bo if bo is not None else BoDuLieuNhapKho(prefix='dong'), loi=loi,
                    man_hinh='Nhập thành phẩm', tab_kho='nhap')
        return render(request, 'kho/nhap_thanh_pham.html', data)

    def get(self, request, maPhieu=None):
        if self.thao_tac:
            return HttpResponseNotAllowed(['POST'])
        return self._hienThi(request, maPhieu)

    def post(self, request, maPhieu=None):
        ctrl = KhoCtrl(request.user)
        if self.thao_tac == 'tao':
            phieu = ctrl.taoPhieuNhap()
            return redirect('m4:phieu_nhap', maPhieu=phieu.ma_phieu)
        if self.thao_tac != 'xac_nhan':
            return HttpResponseNotAllowed(['GET'])
        bo = BoDuLieuNhapKho(request.POST, prefix='dong')
        if request.POST.get('thao_tac') == 'them_dong':
            data = request.POST.copy()
            if bo.management_form.is_valid():
                data['dong-TOTAL_FORMS'] = min(1000, bo.total_form_count()+1)
            return self._hienThi(request, maPhieu, BoDuLieuNhapKho(data, prefix='dong'))
        if bo.is_valid():
            try:
                ctrl.xacNhanNhapKho(maPhieu, [f.cleaned_data for f in bo.forms])
                messages.success(request, 'Đã xác nhận nhập kho.')
                return redirect('m4:phieu_nhap', maPhieu=maPhieu)
            except LoiKho as exc:
                for index, fields in exc.dong.items():
                    for field, errors in fields.items():
                        for error in errors:
                            bo.forms[index].add_error(field, error)
                return self._hienThi(request, maPhieu, bo, str(exc))
            except PhieuNhap.DoesNotExist:
                raise Http404 from None
        return self._hienThi(request, maPhieu, bo)


class FormTraCuuTon(VaiTroYeuCau, View):
    vai_tro = ('KHO', 'BAN_HANG')

    def get(self, request, sku=None):
        form = DuLieuTraCuuTon(request.GET)
        data = {'cac_sku':[]}
        if form.is_valid():
            try:
                data = KhoCtrl(request.user).traCuuTon(form.cleaned_data['tu_khoa'], sku)
            except BienThe.DoesNotExist:
                raise Http404 from None
        data.update(form=form, man_hinh='Tra cứu tồn kho', tab_kho='ton')
        return render(request, 'kho/tra_cuu_ton.html', data)


class FormXuatKho(VaiTroYeuCau, View):
    vai_tro = ('KHO',)
    thao_tac = ''

    @staticmethod
    def _khoaQuet(donId):
        return f'uc16_quet_{donId}'

    def _dsQuet(self, request, donId):
        # Danh sách đã quét giữ trong session phía máy chủ (không localStorage, không JS).
        return request.session.get(self._khoaQuet(donId), [])

    def _hienThi(self, request, donId=None, form_quet=None, loi=None, loi_quet=None):
        dsQuet = self._dsQuet(request, donId) if donId is not None else None
        try:
            data = KhoCtrl(request.user).layTrangXuat(donId, dsQuet)
        except DonHang.DoesNotExist:
            raise Http404 from None
        data.update(form_quet=form_quet or DuLieuQuetMa(), loi=loi, loi_quet=loi_quet,
                    man_hinh='Xuất kho theo đơn', tab_kho='xuat')
        return render(request,'kho/xuat_kho.html',data)

    def get(self, request, donId=None):
        if self.thao_tac:
            return HttpResponseNotAllowed(['POST'])
        return self._hienThi(request, donId)

    def post(self, request, donId=None):
        ctrl = KhoCtrl(request.user)
        try:
            if self.thao_tac == 'bat_dau':
                ctrl.batDauChuanBi(donId)  # UC16 b1, Hình3.9 tt2–4.
                return redirect('m4:chi_tiet_xuat',donId=donId)
            if self.thao_tac == 'quet':
                # UC16 b2, Hình3.9 tt5: mỗi lần quét một POST, cộng dồn.
                form = DuLieuQuetMa(request.POST)
                if not form.is_valid():
                    return self._hienThi(request, donId, form_quet=form)
                try:
                    request.session[self._khoaQuet(donId)] = ctrl.quetSKU(
                        donId, self._dsQuet(request, donId), form.cleaned_data['sku'], form.cleaned_data['so_luong'])
                except LoiKho as exc:
                    return self._hienThi(request, donId, form_quet=form, loi_quet=str(exc))
                return redirect('m4:chi_tiet_xuat',donId=donId)
            if self.thao_tac != 'xac_nhan':
                return HttpResponseNotAllowed(['GET'])
            # UC16 b3, Hình3.9 tt6: Ctrl kiểm lại SKU/giữ/tồn dưới khóa.
            try:
                ctrl.xacNhanXuat(donId, self._dsQuet(request, donId),
                                 chi_bao_thieu=request.POST.get('thao_tac')=='bao_thieu')
            except LoiKho as exc:
                if exc.ngoai_le:
                    request.session.pop(self._khoaQuet(donId), None)  # A1 đã ghi; đơn rời DANG_CHUAN_BI.
                raise
            request.session.pop(self._khoaQuet(donId), None)
            messages.success(request,'Đã xác nhận xuất kho nguyên đơn.')
            return redirect('m4:chi_tiet_xuat',donId=donId)
        except LoiKho as exc:
            return self._hienThi(request,donId,loi=str(exc))
        except DonHang.DoesNotExist:
            raise Http404 from None


class FormGiaoHang(VaiTroYeuCau, View):
    """NB-01 tab Giao hàng – UC13, Hình 3.10 (FormGiaoHang)."""
    vai_tro = ('BAN_HANG',)
    thao_tac = ''

    def _hienThi(self, request, loi=None, don_thu_cong=None, form_thu_cong=None, form_cap_nhat=None, don_cap_nhat=None):
        data = GiaoHangCtrl(request.user).layTrangGiaoHang()
        for r in data['cac_don_dang_giao']:
            pk = r['don'].pk
            r['form'] = form_cap_nhat if don_cap_nhat == pk and form_cap_nhat is not None else DuLieuCapNhatThuCong(
                initial={'ma_van_don': r['van_don'].ma_van_don}, auto_id=f'id_%s_{pk}')
        data.update(loi=loi, don_thu_cong=don_thu_cong, form_thu_cong=form_thu_cong or DuLieuVanDonThuCong(),
                    form_cap_nhat=form_cap_nhat, don_cap_nhat=don_cap_nhat,
                    man_hinh='Hàng đợi bán hàng – Giao hàng', tab_ban_hang='giao_hang')
        return render(request, 'ban_hang/giao_hang.html', data)

    def get(self, request, donId=None):
        if self.thao_tac:
            return HttpResponseNotAllowed(['POST'])
        return self._hienThi(request)

    def post(self, request, donId=None):
        ctrl = GiaoHangCtrl(request.user)
        try:
            if self.thao_tac == 'tao_van_don':
                if 'ma_van_don' in request.POST:
                    form = DuLieuVanDonThuCong(request.POST)  # UC13 A1.
                    if not form.is_valid():
                        return self._hienThi(request, don_thu_cong=donId, form_thu_cong=form)
                    try:
                        van_don = ctrl.taoVanDonThuCong(donId, form.cleaned_data['ma_van_don'])
                    except LoiGiaoHang as exc:
                        return self._hienThi(request, loi=str(exc), don_thu_cong=donId, form_thu_cong=form)
                else:
                    van_don = ctrl.taoVanDon(donId)  # Hình 3.10 tt2.
                messages.success(request, f'Đã tạo vận đơn {van_don.ma_van_don}.')
            elif self.thao_tac == 'ban_giao':
                ctrl.banGiao(donId)  # Hình 3.10 tt10.
                messages.success(request, 'Đã xác nhận bàn giao. Đơn chuyển Đang giao.')
            elif self.thao_tac == 'cap_nhat_thu_cong':
                form = DuLieuCapNhatThuCong(request.POST)  # UC13 A4.
                if not form.is_valid():
                    return self._hienThi(request, form_cap_nhat=form, don_cap_nhat=donId)
                d = form.cleaned_data
                try:
                    ctrl.capNhatTrangThai(d['ma_van_don'], d['trang_thai'], lyDo=d['ly_do'],
                                          bangChung=d['bang_chung'], donId=donId)
                except LoiGiaoHang as exc:
                    return self._hienThi(request, loi=str(exc), form_cap_nhat=form, don_cap_nhat=donId)
                messages.success(request, 'Đã cập nhật trạng thái giao thủ công.')
            else:
                return HttpResponseNotAllowed(['GET'])
        except LoiGiaoHang as exc:
            return self._hienThi(request, loi=str(exc), don_thu_cong=donId if exc.ket_noi else None)
        except DonHang.DoesNotExist:
            raise Http404 from None
        return redirect('m4:giao_hang')


class FormNhanHangTra(VaiTroYeuCau, View):
    """NB-02 tab "Nhận hàng trả/hoàn" – UC17 (FormNhanHangTra, Hình 3.18a tt1–2)."""
    vai_tro = ('KHO',)

    def _hienThi(self, request, maPhieu=None, form=None, loi=None, status=200):
        try:
            data = KhoCtrl(request.user).layTrangNhanHang(maPhieu)  # UC17 b1.
        except PhieuNhap.DoesNotExist:
            raise Http404 from None
        if 'cac_dong' in data:
            co_khong_nhan = data['phieu'].loai != 'HOAN_NHAP'  # UC14 b4: hàng hoàn chỉ Đạt, Lỗi.
            data['form'] = form or DuLieuPhanLoai(cac_dong=data['cac_dong'], co_khong_nhan=co_khong_nhan)
            cac_ten = ('dat', 'loi', 'khong') if co_khong_nhan else ('dat', 'loi')
            data['cac_dong_form'] = [
                {**r, 'o': [data['form'][f'{ten}_{r["dong_xuat"].bien_the_id}'] for ten in cac_ten]}
                for r in data['cac_dong']]
            data['co_khong_nhan'] = co_khong_nhan
        data.update(loi=loi, man_hinh='Nhận hàng trả/hoàn', tab_kho='nhan_hang')
        return render(request, 'kho/nhan_hang.html', data, status=status)

    def get(self, request, maPhieu=None):
        return self._hienThi(request, maPhieu)

    def post(self, request, maPhieu=None):
        if maPhieu is None:
            return HttpResponseNotAllowed(['GET'])
        ctrl = KhoCtrl(request.user)
        try:
            trang = ctrl.layTrangNhanHang(maPhieu)
        except PhieuNhap.DoesNotExist:
            raise Http404 from None
        form = DuLieuPhanLoai(request.POST, request.FILES, cac_dong=trang.get('cac_dong', []),
                              co_khong_nhan=trang['phieu'].loai != 'HOAN_NHAP')
        if not form.is_valid():
            return self._hienThi(request, maPhieu, form=form)
        try:
            kq = ctrl.xacNhanPhanLoai(maPhieu, form.phanLoai(), form.cleaned_data.get('bien_ban'))  # tt2.
        except LoiKho as exc:
            chi_tiet = '; '.join(exc.dong.values()) if exc.dong else ''
            return self._hienThi(request, maPhieu, form=form, loi=f'{exc} {chi_tiet}'.strip())
        if kq['lap_lai']:
            messages.info(request, f'Phiếu {maPhieu} đã xác nhận trước đó; giữ kết quả cũ.')
        elif kq['lenh_tiep'] is not None:
            messages.success(request, f'Đã xác nhận phiếu {maPhieu}. Còn hàng chưa nhận: đã tạo lệnh nhận tiếp '
                                      f'{kq["lenh_tiep"].ma_phieu}.')
        elif kq['yc'] is not None and kq['yc'].loai == 'TRA':
            yc = kq['yc']
            messages.success(request, f'Đã xác nhận phiếu {maPhieu}. Đã nhận đủ hàng trả; yêu cầu {yc.ma_yeu_cau} '
                                      f'chuyển {yc.get_trang_thai_display()}.')
        else:
            messages.success(request, f'Đã xác nhận phiếu {maPhieu}. Đã nhận và xử lý đủ hàng; đơn '
                                      f'{kq["don"].ma_don} chuyển {kq["don"].get_trang_thai_display()}.')
        return redirect('m4:nhan_hang_phieu', maPhieu=maPhieu)


class FormKiemKe(VaiTroYeuCau, View):
    # UC18, Bảng 6.3 "tab Kiểm kê": NV kho lập phiếu (b1–2), hủy lượt đếm (b3), chốt số đếm và gửi duyệt (b3);
    # Kế toán xem phiếu, Duyệt (b4–5) hoặc Từ chối kèm lý do (A1). Mọi kiểm tra nghiệp vụ ở KhoCtrl.
    vai_tro = ('KHO', 'KE_TOAN')
    thao_tac = ''

    def _hienThi(self, request, maPhieu=None, form_lap=None, form_dem=None, form_tu_choi=None, loi=None, status=200):
        ctrl = KhoCtrl(request.user)
        try:
            data = ctrl.layTrangKiemKe(maPhieu)
        except PhieuKiemKe.DoesNotExist:
            raise Http404 from None
        chon = [int(x) for x in request.GET.getlist('sku') if x.isdigit()]
        data.update(
            form_lap=form_lap or DuLieuLapKiemKe(initial={'bien_the': chon}, cac_ton=data.get('cac_ton', ())),
            form_dem=form_dem or (DuLieuChotDem(cac_dong=data['cac_dong']) if 'phieu' in data else None),
            form_tu_choi=form_tu_choi or DuLieuTuChoiKiemKe(), loi=loi, man_hinh='Kiểm kê', tab_kho='kiem_ke')
        if 'phieu' in data and data['form_dem'] is not None:
            for r in data['cac_dong']:
                r['o_dem'] = data['form_dem'][f"dem_{r['dong'].bien_the_id}"]
        return render(request, 'kho/kiem_ke.html', data, status=status)

    def get(self, request, maPhieu=None):
        if self.thao_tac:
            return HttpResponseNotAllowed(['POST'])
        return self._hienThi(request, maPhieu)

    def post(self, request, maPhieu=None):
        ctrl = KhoCtrl(request.user)
        ve = (lambda ma: redirect('m4:phieu_kiem_ke', maPhieu=ma))
        try:
            if not self.thao_tac:
                trang = ctrl.layTrangKiemKe()
                if not trang['la_kho']:
                    raise PermissionDenied  # UC18 b1: chỉ NV kho lập phiếu; Kế toán chỉ duyệt/từ chối.
                form = DuLieuLapKiemKe(request.POST, cac_ton=trang['cac_ton'])
                if not form.is_valid():
                    return self._hienThi(request, form_lap=form)
                try:
                    phieu = ctrl.lapPhieuKiemKe(form.cleaned_data['bien_the'])
                except LoiKho as exc:
                    return self._hienThi(request, form_lap=form, loi=str(exc))
                messages.success(request, f'Đã lập phiếu {phieu.ma_phieu} và chụp tồn sổ sách. Nhập, xuất của các '
                                          f'SKU này chờ đến khi chốt số đếm.')
                return ve(phieu.ma_phieu)
            if self.thao_tac == 'dem_lai':
                ctrl.demLai(maPhieu)
                messages.success(request, 'Đã hủy kết quả lượt đếm và chụp lại tồn sổ sách.')
                return ve(maPhieu)
            if self.thao_tac == 'chot_dem':
                form = DuLieuChotDem(request.POST, cac_dong=ctrl.layTrangKiemKe(maPhieu)['cac_dong'])
                if not form.is_valid():
                    return self._hienThi(request, maPhieu, form_dem=form)
                try:
                    ctrl.chotDem(maPhieu, form.soDem())
                except LoiKho as exc:
                    return self._hienThi(request, maPhieu, form_dem=form, loi=str(exc))
                messages.success(request, 'Đã chốt số đếm, SKU hoạt động lại; phiếu đã gửi Kế toán duyệt.')
                return ve(maPhieu)
            if self.thao_tac == 'duyet':
                ket_qua = ctrl.duyetKiemKe(maPhieu)
                if ket_qua['loi']:
                    messages.error(request, ket_qua['loi'])
                else:
                    messages.success(request, 'Đã duyệt phiếu kiểm kê và điều chỉnh tồn theo chênh lệch.')
                return ve(maPhieu)
            if self.thao_tac == 'tu_choi':
                form = DuLieuTuChoiKiemKe(request.POST)
                if not form.is_valid():
                    return self._hienThi(request, maPhieu, form_tu_choi=form)
                ctrl.tuChoiKiemKe(maPhieu, form.cleaned_data['ly_do'])
                messages.success(request, 'Đã từ chối; phiếu trả về NV kho để đếm lại.')
                return ve(maPhieu)
        except LoiKho as exc:
            return self._hienThi(request, maPhieu, loi=str(exc))
        except PhieuKiemKe.DoesNotExist:
            raise Http404 from None
        return HttpResponseNotAllowed(['GET'])
