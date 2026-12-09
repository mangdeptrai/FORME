"""Lớp biên M6 (Người 2): FormYeuCauHuyTra (UC10, KH-05 hộp thoại), FormXetDuyetYeuCau (UC14, NB-01 tab Yêu cầu)."""
from django.contrib import messages
from django.http import Http404, HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.views import View

from apigateway.quyen import VaiTroYeuCau
from m3_ban_hang.dieu_khien import LoiDuLieu, LoiNghiepVu
from m3_ban_hang.du_lieu import DuLieuLyDo, DuLieuSoTien
from m3_ban_hang.models import ChiTietDonHang, DonHang
from m3_ban_hang.views import gan_loi
from .dieu_khien import HauBanHangCtrl
from .du_lieu import DuLieuYeuCau
from .models import YeuCauHuyTra


class FormYeuCauHuyTra(VaiTroYeuCau, View):
    """UC10: GET form (dòng, số lượng tối đa, biến thể đổi), POST gửi yêu cầu."""
    vai_tro = ('KHACH_HANG',)

    def _trang(self, request, ma_don, form=None, loi_dong=None, status=200):
        try:
            data = HauBanHangCtrl(request.user).layFormYeuCau(ma_don)
        except DonHang.DoesNotExist:
            raise Http404 from None
        if not data['loai_hop_le']:
            messages.warning(request, 'Đơn hiện không đủ điều kiện gửi yêu cầu hủy, trả, đổi.')
            return redirect('m3:chi_tiet_don', ma_don=ma_don)
        if form is None:
            form = DuLieuYeuCau(initial={'loai': request.GET.get('loai') or data['loai_hop_le'][0]})
        form.fields['loai'].choices = [c for c in form.fields['loai'].choices if c[0] in data['loai_hop_le']]
        loi_dong = loi_dong or {}
        for row in data['cac_dong']:  # lỗi tại dòng (Bảng 6.1), giữ lại số đã nhập
            pk = row['dong'].pk
            row['loi'] = loi_dong.get(f'dong-{pk}', [])
            row['nhap_sl'] = request.POST.get(f'sl_{pk}', '') if request.method == 'POST' else ''
            row['nhap_doi'] = request.POST.get(f'doi_{pk}', '') if request.method == 'POST' else ''
        data.update(form=form, man_hinh=f'Yêu cầu hủy, trả, đổi – {ma_don}')
        return render(request, 'congkhachhang/kh05_yeu_cau.html', data, status=status)

    def get(self, request, ma_don):
        return self._trang(request, ma_don)

    def post(self, request, ma_don):
        form = DuLieuYeuCau(request.POST, request.FILES)
        if not form.is_valid():
            return self._trang(request, ma_don, form, status=400)
        cac_dong = []
        for khoa, gia_tri in request.POST.items():
            if khoa.startswith('sl_') and khoa[3:].isdigit() and gia_tri.strip() not in ('', '0'):
                cac_dong.append({'chi_tiet_id': int(khoa[3:]), 'so_luong': gia_tri,
                                 'bien_the_doi_id': request.POST.get(f'doi_{khoa[3:]}') or None})
        try:
            yc, gui_lap = HauBanHangCtrl(request.user).guiYeuCau(
                ma_don, form.cleaned_data['loai'], form.cleaned_data['ly_do'], cac_dong, form.cleaned_data['anh'])
        except (DonHang.DoesNotExist, ChiTietDonHang.DoesNotExist):
            raise Http404 from None
        except LoiDuLieu as exc:
            loi_dong = {k: v for k, v in exc.loi.items() if str(k).startswith('dong-')}
            gan_loi(form, {k: v for k, v in exc.loi.items() if k not in loi_dong})
            return self._trang(request, ma_don, form, loi_dong, status=400)
        except LoiNghiepVu as exc:  # A1: không đủ điều kiện, không tạo yêu cầu
            form.add_error(None, str(exc))
            return self._trang(request, ma_don, form, status=400)
        if gui_lap:
            messages.info(request, f'Yêu cầu đã được gửi trước đó: mã {yc.ma_yeu_cau}.')  # A2
        else:
            messages.success(request, f'Đã gửi yêu cầu {yc.ma_yeu_cau} – Chờ duyệt.')
        return redirect('m3:chi_tiet_don', ma_don=ma_don)


class FormXetDuyetYeuCau(VaiTroYeuCau, View):
    """NB-01 tab Yêu cầu hủy, trả, đổi – UC14."""
    vai_tro = ('BAN_HANG',)
    thao_tac = 'danh_sach'

    def get(self, request, ma_yeu_cau=None):
        ctrl = HauBanHangCtrl(request.user)
        if self.thao_tac == 'danh_sach':
            trang_thai = request.GET.get('trang_thai') or None
            if trang_thai not in dict(YeuCauHuyTra._meta.get_field('trang_thai').choices):
                trang_thai = None
            data = ctrl.layDanhSachYeuCau(trang_thai)
            data.update(man_hinh='Hàng đợi bán hàng – Yêu cầu hủy, trả, đổi', tab='yeu_cau', trang_thai_loc=trang_thai,
                        cac_trang_thai=YeuCauHuyTra._meta.get_field('trang_thai').choices)
            return render(request, 'trangquantri/nb01_yeu_cau.html', data)
        if self.thao_tac != 'chi_tiet':
            return HttpResponseNotAllowed(['POST'])
        return self._chiTiet(request, ma_yeu_cau)

    def _chiTiet(self, request, ma_yeu_cau, form_tu_choi=None, form_so_tien=None, status=200):
        try:
            data = HauBanHangCtrl(request.user).xemYeuCau(ma_yeu_cau)
        except YeuCauHuyTra.DoesNotExist:
            raise Http404 from None
        data.update(man_hinh=f'Yêu cầu {ma_yeu_cau}', tab='yeu_cau',
                    form_tu_choi=form_tu_choi or DuLieuLyDo(),
                    form_so_tien=form_so_tien or DuLieuSoTien(initial={'so_tien': data['con_phai_de_nghi']}))
        return render(request, 'trangquantri/nb01_yeu_cau_chi_tiet.html', data, status=status)

    def post(self, request, ma_yeu_cau):
        ctrl = HauBanHangCtrl(request.user)
        try:
            if self.thao_tac == 'duyet':
                duyet = {}
                for khoa, gia_tri in request.POST.items():
                    if khoa.startswith('duyet_') and khoa[6:].isdigit() and gia_tri.strip():
                        try:
                            duyet[int(khoa[6:])] = int(gia_tri)
                        except ValueError:
                            raise LoiDuLieu({khoa: ['Số lượng duyệt phải là số nguyên.']}) from None
                yc = ctrl.duyetYeuCau(ma_yeu_cau, duyet or None)
                messages.success(request, f'Đã duyệt; yêu cầu chuyển {yc.get_trang_thai_display()}.')
            elif self.thao_tac == 'tu_choi':
                form = DuLieuLyDo(request.POST)
                if not form.is_valid():
                    return self._chiTiet(request, ma_yeu_cau, form_tu_choi=form, status=400)
                ctrl.tuChoiYeuCau(ma_yeu_cau, form.cleaned_data['ly_do'])
                messages.success(request, 'Đã từ chối yêu cầu.')
            elif self.thao_tac == 'chuyen_sang_tra':
                ctrl.chuyenSangTra(ma_yeu_cau)
                messages.success(request, 'Đã chuyển yêu cầu đổi sang trả hàng, giải phóng hàng thay thế.')
            elif self.thao_tac == 'dong_phan_thieu':
                ctrl.dongPhanThieu(ma_yeu_cau)
                messages.success(request, 'Đã đóng phần thiếu và chốt phần đã kiểm nhận.')
            elif self.thao_tac == 'chot':
                kq = ctrl.chotYeuCau(ma_yeu_cau)
                messages.info(request, 'Đã chốt.' if kq.get('da_chot') else 'Chưa đủ điều kiện chốt: chưa nhận đủ hàng.')
            elif self.thao_tac == 'lap_de_nghi_hoan':
                form = DuLieuSoTien(request.POST)
                if not form.is_valid():
                    return self._chiTiet(request, ma_yeu_cau, form_so_tien=form, status=400)
                try:
                    ctrl.lapDeNghiHoanTien(ma_yeu_cau, form.cleaned_data['so_tien'])
                except LoiDuLieu as exc:
                    gan_loi(form, exc.loi)
                    return self._chiTiet(request, ma_yeu_cau, form_so_tien=form, status=400)
                messages.success(request, 'Đã lập đề nghị hoàn tiền, chờ Kế toán duyệt.')
            else:
                raise Http404
        except YeuCauHuyTra.DoesNotExist:
            raise Http404 from None
        except LoiDuLieu as exc:
            for cac_loi in exc.loi.values():
                for thong_bao in cac_loi:
                    messages.error(request, thong_bao)
        except LoiNghiepVu as exc:
            messages.error(request, str(exc))
        return redirect('m6:chi_tiet_yeu_cau', ma_yeu_cau=ma_yeu_cau)
