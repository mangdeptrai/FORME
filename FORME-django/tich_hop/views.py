"""Điểm nhận cập nhật từ Đơn vị vận chuyển (UC13 b5, Hình 3.10 tt13). Không phải màn hình UC."""
import logging

from django.contrib import messages
from django.http import HttpResponseRedirect, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .van_chuyen import ChuKyKhongHopLe, layAdapterVanChuyen

log = logging.getLogger('forme')

# Đường quay lại cố định của trang giả lập (GIAO-VIEC 3.4 câu 4). Không nhận URL từ yêu cầu: tránh chuyển hướng mở.
DUONG_QUAY_LAI_VAN_CHUYEN = '/gia-lap/van-chuyen'


def _quayLaiGiaLap(request, muc, thong_bao):
    messages.add_message(request, muc, thong_bao)
    response = HttpResponseRedirect(DUONG_QUAY_LAI_VAN_CHUYEN)
    response.status_code = 303
    return response


@csrf_exempt  # Bên gửi là hệ thống ngoài, không có phiên/CSRF; thay bằng chữ ký HMAC. Chỉ dùng ở đây.
@require_POST
def webhookVanChuyen(request):
    from m3_ban_hang.choices import TrangThaiDonHang
    from m4_kho_giao_hang.choices import TrangThaiVanDon
    from m4_kho_giao_hang.dieu_khien import LoiGiaoHang
    ma, trang_thai, chu_ky = (request.POST.get(k, '') for k in ('ma_van_don', 'trang_thai', 'chu_ky'))
    quay_lai = request.POST.get('quay_lai') == '1'
    try:
        ket_qua = layAdapterVanChuyen().nhanCapNhat(ma, trang_thai, chu_ky)
    except ChuKyKhongHopLe:
        # Sai chữ ký: luôn trả 403 JSON, kể cả khi có quay_lai.
        log.warning('UC13 webhook sai_chu_ky ma_van_don=%s trang_thai=%s', ma, trang_thai)
        return JsonResponse({'loi': 'Sai chữ ký.'}, status=403)
    except LoiGiaoHang as exc:
        # UC13 A4: không đồng bộ được, giữ trạng thái gần nhất.
        log.warning('UC13 webhook tu_choi ma_van_don=%s trang_thai=%s ly_do=%s', ma, trang_thai, exc)
        if quay_lai:
            return _quayLaiGiaLap(request, messages.ERROR, f'Vận đơn {ma}: {exc}')
        return JsonResponse({'loi': str(exc)}, status=409)
    if quay_lai:
        van_don = TrangThaiVanDon(ket_qua['trang_thai_van_don']).label
        don = TrangThaiDonHang(ket_qua['trang_thai_don']).label
        lap = ' (sự kiện lặp, không ghi lần hai)' if ket_qua['lap_lai'] else ''
        return _quayLaiGiaLap(request, messages.SUCCESS,
                              f'Vận đơn {ma}: {van_don}; đơn {ket_qua["ma_don"]}: {don}{lap}.')
    return JsonResponse(ket_qua)


@csrf_exempt  # Cổng thanh toán là hệ thống ngoài; xác minh bằng chữ ký HMAC trong ThanhToanCtrl (tt17). Chỉ dùng ở đây.
@require_POST
def ketQuaCongThanhToan(request):
    """UC08 b4–5, Hình 3.12 tt15 ketQuaCoChuKy(maThamChieu, soTien, chuKy)."""
    from m5_tai_chinh_cong_no.dieu_khien import LoiThanhToan
    from .cong_thanh_toan import layAdapterCongThanhToan
    ma, so_tien, ket_qua, chu_ky = (request.POST.get(k, '') for k in ('ma_tham_chieu', 'so_tien', 'ket_qua', 'chu_ky'))
    quay_lai = request.POST.get('quay_lai') == '1'
    try:
        kq = layAdapterCongThanhToan().nhanKetQua(ma, so_tien, ket_qua, chu_ky)
    except LoiThanhToan as exc:
        log.warning('UC08 ket_qua_tu_choi ma_tham_chieu=%s ly_do=%s', ma, exc)
        if exc.ma == 'khong_tim_thay':
            return JsonResponse({'loi': str(exc)}, status=404)
        if quay_lai:  # Giao dịch có thật; về trang kết quả cố định của chính giao dịch đó.
            return _quayLai(_trangKetQua(ma))
        return JsonResponse({'loi': str(exc)}, status=409)
    if kq['sai_chu_ky']:
        # UC08 A4: đã chuyển CAN_DOI_SOAT; sai chữ ký luôn trả 403 JSON, kể cả khi có quay_lai.
        return JsonResponse(kq, status=403)
    if quay_lai:
        # Hình 3.12 tt38 chuyenKhachVeTrangKetQua: đường cố định dựng bằng reverse từ mã giao dịch đã xác minh,
        # không nhận URL từ yêu cầu (tránh chuyển hướng mở).
        return _quayLai(_trangKetQua(kq['ma_tham_chieu']))
    return JsonResponse(kq)


def _trangKetQua(ma):
    # Hình 3.12 tt38: đường cố định /thanh-toan/quay-ve (docs/03), tham số là mã giao dịch đã có trong CSDL.
    from urllib.parse import urlencode
    from django.urls import reverse
    return reverse('m5:ket_qua_thanh_toan') + '?' + urlencode({'maGD': ma})


def _quayLai(duong_dan):
    response = HttpResponseRedirect(duong_dan)
    response.status_code = 303
    return response
