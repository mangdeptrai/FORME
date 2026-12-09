"""TacVuDinhKy (RPN3 Bảng 3.1, docs/06 mục 6.4).

Lát 4.4 (Người 2) thêm việc "Hết hạn giữ hàng và tự hủy sau 72 giờ" (BR08, UC12 b1, A5).
Các việc khác (đối soát cổng 4.1, chuyển nợ quá hạn và xét hạng 4.7) do lát tương ứng thêm vào
cùng lớp này và cùng lệnh `tac_vu_dinh_ky`.

Mỗi đơn xử lý trong MỘT giao dịch riêng; khóa đơn rồi kiểm tra lại điều kiện, nên khi NV
(UC12) hoặc thanh toán (UC08) đến trước thì tác vụ dừng ở đơn đó (docs/06 6.4).
"""
import logging

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from m3_ban_hang.dieu_khien import giaiPhongGiuHangCuaDon, tongThuCuaDon
from m3_ban_hang.models import DonHang

nhat_ky = logging.getLogger('forme')


class TacVuDinhKy:
    def hetHanGiuHang(self, luc=None):
        """BR08, UC12 b1, A5: đơn trả trước Chờ thanh toán quá hạn giữ mà chưa thu đủ → ngoại lệ QUA_HAN_GIU."""
        luc = luc or timezone.now()
        cac_id = list(DonHang.objects.filter(trang_thai='CHO_THANH_TOAN', hinh_thuc_tt='TRA_TRUOC',
                                             han_giu_hang__lte=luc).exclude(trang_thai_tt='DA_THU_DU')
                      .values_list('pk', flat=True))
        so = 0
        for don_id in cac_id:
            with transaction.atomic():
                don = DonHang.objects.select_for_update().get(pk=don_id)
                if (don.trang_thai != 'CHO_THANH_TOAN' or don.trang_thai_tt == 'DA_THU_DU'
                        or don.han_giu_hang is None or don.han_giu_hang > luc):
                    continue  # thao tác khác đã đến trước
                giaiPhongGiuHangCuaDon(don)  # không lập khoản hoàn nào ở bước này
                don.ly_do_ngoai_le = 'QUA_HAN_GIU'
                don.ngay_vao_ngoai_le = luc  # bắt đầu đợt ngoại lệ 72 giờ mới
                don.save(update_fields=['ly_do_ngoai_le', 'ngay_vao_ngoai_le'])
                don.chuyenTrangThai('CHO_XU_LY_NGOAI_LE', 'BR08: hết hạn giữ hàng, chưa thu đủ – giải phóng hàng giữ')
                so += 1
            nhat_ky.info('TacVuDinhKy het_han_giu_hang: ma_don=%s -> CHO_XU_LY_NGOAI_LE', don.ma_don)
        return so

    def tuHuyQuaHanNgoaiLe(self, luc=None):
        """BR08, UC12 A5: đợt ngoại lệ QUA_HAN_GIU quá 72 giờ mà chưa thu đồng nào → tự hủy, không hoàn tiền.
        Đơn đã thu một phần hoặc thu đủ không tự hủy; NB-01 đánh dấu "Quá thời hạn" để nhắc NV."""
        luc = luc or timezone.now()
        moc = luc - settings.BANSI['THOI_HAN_NGOAI_LE']
        cac_id = list(DonHang.objects.filter(trang_thai='CHO_XU_LY_NGOAI_LE', ly_do_ngoai_le='QUA_HAN_GIU',
                                             ngay_vao_ngoai_le__lte=moc).values_list('pk', flat=True))
        so = 0
        for don_id in cac_id:
            with transaction.atomic():
                don = DonHang.objects.select_for_update().get(pk=don_id)
                if (don.trang_thai != 'CHO_XU_LY_NGOAI_LE' or don.ly_do_ngoai_le != 'QUA_HAN_GIU'
                        or don.ngay_vao_ngoai_le is None or don.ngay_vao_ngoai_le > moc or tongThuCuaDon(don) > 0):
                    continue
                giaiPhongGiuHangCuaDon(don)
                don.huy('BR08: hết thời hạn xử lý ngoại lệ, chưa thu đồng nào – hệ thống tự hủy')
                so += 1
            nhat_ky.info('TacVuDinhKy tu_huy: ma_don=%s -> DA_HUY', don.ma_don)
        return so

    def chayHetHanGiuHang(self, luc=None):
        # Việc thứ nhất của docs/06 6.4: gộp hết hạn giữ hàng và tự hủy 72 giờ.
        return {'het_han_giu_hang': self.hetHanGiuHang(luc), 'tu_huy': self.tuHuyQuaHanNgoaiLe(luc)}

    CAC_VIEC = {'het_han_giu_hang': 'chayHetHanGiuHang'}

    def chayMotLuot(self, viec=None, luc=None):
        ket_qua = {}
        for ten, phuong_thuc in self.CAC_VIEC.items():
            if viec in (None, ten):
                ket_qua[ten] = getattr(self, phuong_thuc)(luc)
        return ket_qua
