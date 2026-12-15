"""Trang giả lập Đơn vị vận chuyển (docs/06 mục 6.3). Đóng vai tác nhân ngoài, không thuộc 29 UC.

Chỉ mở khi DEBUG bật hoặc người dùng là nhân viên đã đăng nhập. Các nút trạng thái là form gửi thẳng
tới /tich-hop/van-chuyen/webhook với chữ ký HMAC thật, không gọi Ctrl.
"""
from django.conf import settings
from django.http import Http404
from django.shortcuts import redirect, render
from django.views import View

from apigateway.quyen import vai_tro_cua
from m4_kho_giao_hang.models import VanDon
from tich_hop.van_chuyen import VanChuyenAdapter
from .van_chuyen import VanChuyenGiaLap


def _duocMo(request):
    return settings.DEBUG or vai_tro_cua(request.user) in ('BAN_HANG', 'KHO', 'KE_TOAN', 'QUAN_TRI')


class TrangGiaLapVanChuyen(View):
    thao_tac = ''
    NUT = (('THANH_CONG', 'Giao thành công'), ('GIAO_LAI', 'Giao không thành công, giao lại'),
           ('HOAN_HANG', 'Hoàn hàng'), ('THANH_CONG', 'Gửi lại sự kiện giao thành công'))

    def dispatch(self, request, *args, **kwargs):
        if not _duocMo(request):
            raise Http404
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        cac_van_don = []
        for vd in VanDon.objects.select_related('don_hang').order_by('-pk'):
            cac_van_don.append({'van_don': vd, 'cac_nut': [
                {'trang_thai': tt, 'nhan': nhan, 'chu_ky': VanChuyenAdapter.kyDuLieu(vd.ma_van_don, tt)}
                for tt, nhan in self.NUT]})
        return render(request, 'gia_lap/van_chuyen.html', {'cac_van_don': cac_van_don,
                      'da_bat_loi': request.GET.get('da_bat_loi') == '1'})

    def post(self, request):
        if self.thao_tac != 'loi_ket_noi':
            raise Http404
        VanChuyenGiaLap.batLoiKetNoi()  # UC13 A1: lần tạo vận đơn kế tiếp báo lỗi kết nối.
        return redirect('/gia-lap/van-chuyen?da_bat_loi=1')


class TrangGiaLapCongThanhToan(View):
    """Trang giả lập Cổng thanh toán (docs/06 mục 6.2). Đóng vai tác nhân ngoài, không thuộc 29 UC.

    Các nút kết quả là form gửi thẳng tới /tich-hop/cong-thanh-toan/ket-qua với chữ ký HMAC thật, kèm
    quay_lai=1 để trình duyệt về trang kết quả (Hình 3.12 tt38). Không gọi Ctrl, không ghi CSDL.
    """
    thao_tac = ''

    def dispatch(self, request, *args, **kwargs):
        # Khách hàng cần mở trang này (tt13); vẫn chặn người chưa đăng nhập khi DEBUG tắt.
        if not (settings.DEBUG or vai_tro_cua(request.user)):
            raise Http404
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        from tich_hop.cong_thanh_toan import CongThanhToanAdapter
        from .cong_thanh_toan import CongThanhToanGiaLap
        ma = request.GET.get('maGD', '')
        yeu_cau = CongThanhToanGiaLap.layYeuCau(ma) if ma else None
        if yeu_cau is None:
            raise Http404
        so_tien = yeu_cau['so_tien']
        sai_so_tien = str(max(1, int(so_tien) - 1000))  # Nút A4: kết quả có chữ ký đúng nhưng sai số tiền.
        def nut(nhan, ket_qua, tien=so_tien):
            return {'nhan': nhan, 'ket_qua': ket_qua, 'so_tien': tien,
                    'chu_ky': CongThanhToanAdapter.kyDuLieu(ma, tien, ket_qua)}
        cac_nut = [nut('Thanh toán thành công', 'THANH_CONG'),
                   nut('Khách hủy / cổng từ chối', 'THAT_BAI')]
        nut_sau = [nut('Gửi kết quả sai chữ ký hoặc sai số tiền', 'THANH_CONG', sai_so_tien),
                   nut('Gửi lại kết quả lần nữa', 'THANH_CONG')]
        return render(request, 'gia_lap/cong_thanh_toan.html', {
            'ma_gd': ma, 'so_tien': int(so_tien), 'cac_nut': cac_nut, 'nut_sau': nut_sau,
            'da_tra': yeu_cau['da_tra']})

    def post(self, request):
        from tich_hop.views import _trangKetQua
        from .cong_thanh_toan import CongThanhToanGiaLap
        if self.thao_tac != 'khong_gui_ket_qua':
            raise Http404
        ma = request.POST.get('maGD', '')
        # UC08 A2: khách đã trả trên cổng nhưng kết quả không được gửi về; trình duyệt vẫn về trang kết quả.
        if not CongThanhToanGiaLap.danhDauDaTraKhongGuiKetQua(ma):
            raise Http404
        return redirect(_trangKetQua(ma))


class TrangGiaLapHoanTien(View):
    """Trang giả lập phía Cổng thanh toán cho hoàn tiền (docs/06 mục 6.2, UC21 b3, A2, A3). Không thuộc 29 UC.

    Chọn kết quả cho lần yêu cầu hoàn tiếp theo: thành công, từ chối, không phản hồi. Yêu cầu "không phản hồi" nằm
    trong danh sách; nút "Cổng đã hoàn" mô phỏng cổng thực ra đã chuyển tiền, để đối soát nhận Thành công.
    """
    def dispatch(self, request, *args, **kwargs):
        if not (settings.DEBUG or vai_tro_cua(request.user)):
            raise Http404
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        from .cong_thanh_toan import CHE_DO_HOAN, CongThanhToanGiaLap
        return render(request, 'gia_lap/hoan_tien.html', {
            'che_do': CongThanhToanGiaLap.cheDoHoan(), 'cac_che_do': CHE_DO_HOAN,
            'cho_xac_minh': CongThanhToanGiaLap.dsHoanChoXacMinh()})

    def post(self, request):
        from .cong_thanh_toan import CongThanhToanGiaLap
        if 'che_do' in request.POST:
            if not CongThanhToanGiaLap.datCheDoHoan(request.POST['che_do']):
                raise Http404
        elif not CongThanhToanGiaLap.danhDauDaHoan(request.POST.get('maGD', '')):
            raise Http404
        return redirect('gia_lap:hoan_tien')
