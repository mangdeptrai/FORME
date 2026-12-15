"""FormBaoCao (Report UI, Hình 3.21): nhận form, gọi BaoCaoCtrl, hiển thị hoặc trả tệp; không truy vấn ORM nghiệp vụ."""
from django.http import Http404, HttpResponse, QueryDict
from django.shortcuts import render
from django.views import View
from urllib.parse import urlencode

from apigateway.quyen import VaiTroYeuCau
from .dieu_khien import LOAI_BAO_CAO, BaoCaoCtrl, LoiBaoCao
from .du_lieu import DuLieuBaoCaoCongNo, DuLieuBaoCaoDoanhThu, DuLieuBaoCaoKetQua, DuLieuBaoCaoTonKho, DuLieuDashboard


class FormBaoCao(VaiTroYeuCau, View):
    vai_tro = ('KE_TOAN', 'QUAN_TRI')
    xuat = False
    dashboard = False  # UC24, NB-05 (lát 7.3): cùng lớp biên FormBaoCao theo docs/03.

    @staticmethod
    def _form(loai, data):
        from m1_tai_khoan.models import KhachHang
        from m2_san_pham_gia_si.models import DanhMuc
        # Danh sách chọn cho bộ lọc (chỉ đọc).
        dm = DanhMuc.objects.order_by('ten_danh_muc')
        kh = KhachHang.objects.order_by('ten_cua_hang')
        if loai == 'doanh-thu':
            return DuLieuBaoCaoDoanhThu(data, cac_danh_muc=dm)
        if loai == 'dashboard':
            return DuLieuDashboard(data)
        if loai == 'cong-no':
            return DuLieuBaoCaoCongNo(data, cac_khach=kh)
        if loai == 'ton-kho':
            return DuLieuBaoCaoTonKho(data, cac_danh_muc=dm)
        return DuLieuBaoCaoKetQua(data, cac_khach=kh, cac_danh_muc=dm)

    def get(self, request, loai=None):
        if self.dashboard:
            loai = 'dashboard'
        elif loai not in LOAI_BAO_CAO:
            raise Http404
        # Hình 3.21 tt1 yeuCauLapBaoCao: mở trang lần đầu dùng giá trị mặc định (kỳ hiện tại, ngày chốt hôm nay).
        # Tham số thiếu trên URL lấy giá trị mặc định của form.
        mau = self._form(loai, None)
        du_lieu = QueryDict(mutable=True)
        for k, f in mau.fields.items():
            if k in request.GET:
                du_lieu.setlist(k, request.GET.getlist(k))
            elif f.initial is not None:
                du_lieu[k] = f.initial() if callable(f.initial) else f.initial
        form = self._form(loai, du_lieu)
        ctrl, bao_cao, loi = BaoCaoCtrl(request.user), None, None
        if self.dashboard:
            chi_so, ghi_chu = None, None
            if form.is_valid():
                chi_so, ghi_chu = ctrl.dashboardTheoKy(
                    form.cleaned_data['loai_ky'], form.cleaned_data['nam'], form.cleaned_data.get('so_ky'))
            ky = {k: form.data.get(k) for k in ('loai_ky', 'so_ky', 'nam')}
            return render(request, 'bao_cao/dashboard.html', {
                'form': form, 'chi_so': chi_so, 'ghi_chu': ghi_chu, 'man_hinh': 'Dashboard',
                'chuoi_ky': urlencode({k: v for k, v in ky.items() if v not in (None, '')}),
                'ngay_chot': chi_so['ngay_chot'] if chi_so else None})
        if form.is_valid():
            try:
                if self.xuat:
                    # Hình 3.21 tt16–21: yeuCauXuatBaoCao(dinhDang) -> tệp tải về.
                    noi_dung, kieu, ten = ctrl.xuatBaoCao(loai, form.cleaned_data, request.GET.get('dinhDang'))
                    response = HttpResponse(noi_dung, content_type=kieu)
                    response['Content-Disposition'] = f'attachment; filename="{ten}"'
                    return response
                bao_cao = ctrl.lapBaoCao(loai, form.cleaned_data)  # tt2–12.
            except LoiBaoCao as exc:
                loi = str(exc)  # tt13–15 hienThiThongBaoLoi.
        if self.xuat and bao_cao is None:
            return render(request, 'bao_cao/bao_cao.html', {'form': form, 'loai': loai, 'loi': loi,
                          'tieu_de': LOAI_BAO_CAO[loai], 'man_hinh': LOAI_BAO_CAO[loai]}, status=400)
        return render(request, 'bao_cao/bao_cao.html', {
            'form': form, 'loai': loai, 'bao_cao': bao_cao, 'loi': loi, 'tieu_de': LOAI_BAO_CAO[loai],
            'man_hinh': LOAI_BAO_CAO[loai], 'cac_loai': LOAI_BAO_CAO.items(),
            'chuoi_tham_so': form.data.urlencode() if hasattr(form.data, 'urlencode') else ''})
