"""Thông báo trong ứng dụng, đọc từ các sự kiện nghiệp vụ đã lưu."""
from django.db.models import Q
from django.shortcuts import render
from django.views import View

from apigateway.quyen import VaiTroYeuCau, vai_tro_cua
from m3_ban_hang.models import LichSuTrangThaiDon
from m6_hau_ban_hang.models import YeuCauHuyTra


class ThongBaoCtrl:
    def layThongBao(self, nguoi_dung, la_khach):
        lich_su = LichSuTrangThaiDon.objects.select_related('don_hang')
        yeu_cau = YeuCauHuyTra.objects.select_related('don_hang')
        qua_han = Q(trang_thai_moi='CHO_XU_LY_NGOAI_LE', ly_do__startswith='Quá hạn giữ hàng')
        if la_khach:
            lich_su = lich_su.filter(don_hang__khach_hang_id=nguoi_dung.pk).filter(
                qua_han | Q(trang_thai_moi='HOAN_THANH')
                | Q(trang_thai_cu='CHO_XU_LY_NGOAI_LE',
                    trang_thai_moi__in=('SAN_SANG_XUAT', 'CHO_THANH_TOAN', 'DA_HUY')))
            yeu_cau = yeu_cau.filter(don_hang__khach_hang_id=nguoi_dung.pk).exclude(trang_thai='CHO_DUYET')
        else:
            lich_su = lich_su.filter(qua_han, don_hang__trang_thai='CHO_XU_LY_NGOAI_LE')
            yeu_cau = yeu_cau.filter(trang_thai='CHO_DUYET')
        return (lich_su.order_by('-thoi_diem', '-pk')[:30],
                yeu_cau.order_by('-created_at', '-pk')[:30])


class FormThongBao(VaiTroYeuCau, View):
    vai_tro = ('KHACH_HANG', 'BAN_HANG')

    def get(self, request):
        la_khach = vai_tro_cua(request.user) == 'KHACH_HANG'
        lich_su, yeu_cau = ThongBaoCtrl().layThongBao(request.user, la_khach)
        return render(request, 'thanh_phan/thong_bao_nghiep_vu.html', {
            'layout': 'congkhachhang/layout.html' if la_khach else 'trangquantri/layout.html',
            'man_hinh': 'Thông báo', 'la_khach': la_khach, 'lich_su': lich_su, 'yeu_cau': yeu_cau,
        })
