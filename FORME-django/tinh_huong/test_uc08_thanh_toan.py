"""UC08 / Hình 3.12, 3.15, 3.16; BR08, BR13. Bảng PL.1:
TC09: Cổng thanh toán gửi cùng một kết quả hai lần -> Chỉ một khoản thu; trạng thái đơn không đổi lần hai.
TC10 (chuyển 6/10 triệu) đi qua ghi thu chuyển khoản UC19 A3, xem test_uc19_ghi_thu.py: UC08 b1 cố định số tiền
đơn trả trước = số còn phải thu nên cổng không tạo được khoản thu thiếu.
"""
import os
import re
import secrets
from datetime import timedelta
from decimal import Decimal
from html import unescape
from io import StringIO
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from django.contrib.messages import get_messages
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from m1_tai_khoan.models import KhachHang, NguoiDung
from m2_san_pham_gia_si.models import BienThe, HangKhachHang
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl
from m3_ban_hang.models import DonHang, GiuHang, LichSuTrangThaiDon
from m5_tai_chinh_cong_no.dieu_khien import DON, KHOAN_PHAI_THU, ThanhToanCtrl
from m5_tai_chinh_cong_no.models import GiaoDichThanhToan, KhoanPhaiThu
from tich_hop.cong_thanh_toan import CongThanhToanAdapter

KET_QUA = '/tich-hop/cong-thanh-toan/ket-qua'


class CoSoThanhToan(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        self.b = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.den = BienThe.objects.get(sku='AO-A-DEN-M')
        self.trang = BienThe.objects.get(sku='AO-A-TRANG-M')

    def dat_don(self, hinh_thuc='TRA_TRUOC', khach=None):
        # Ví dụ xuyên suốt: 50 Đen/M + 50 Trắng/M, B hạng Bạc -> tổng 10.820.000.
        khach = khach or self.b
        BanHangCtrl(khach).themGioHang(self.den.san_pham_id, {self.den.pk: 50, self.trang.pk: 50})
        dat = DatHangCtrl(khach)
        draft = dat.lapDonNhap(khach.pk, KhachHang.objects.get(pk=khach.pk).layThongTinNhanHang(), hinh_thuc)
        with self.captureOnCommitCallbacks(execute=True):
            return dat.xacNhanDat(draft)

    def khach_khac(self, key='khachkhac'):
        kh = KhachHang(ten_dang_nhap=key, ho_ten='Khách kiểm thử', ten_cua_hang=key, ma_khach_hang='KH-' + key,
                       dia_chi='Địa chỉ kiểm thử', hang_khach_hang=HangKhachHang.objects.get(ma_hang='BAC'),
                       trang_thai='HOAT_DONG', so_lan_sai=0, khoa_den=None, phai_doi_mat_khau=False, email=None,
                       so_dien_thoai=None, ma_so_thue=None, ngay_xet_hang=None)
        kh.set_unusable_password()
        kh.save()
        return kh

    def bat_dau_thanh_toan(self, order):
        # KH-05 "Thanh toán ngay" -> Hình 3.12 tt1–13: chuyển sang trang cổng giả lập.
        self.client.force_login(self.b)
        response = self.client.post(f'/thanh-toan/don/{order.ma_don}')
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/gia-lap/cong-thanh-toan?'))
        return parse_qs(urlparse(response.url).query)['maGD'][0], response.url

    def form_cong(self, url, nhan):
        # Lấy đúng form của một nút trên trang giả lập cổng, gửi như trình duyệt.
        html = self.client.get(url).content.decode()
        for f in re.findall(r'<form method="post" action="([^"]+)">(.*?)</form>', html):
            if f'>{nhan}<' in f[1]:
                return f[0], {k: unescape(v) for k, v in re.findall(r'name="(\w+)" value="([^"]*)"', f[1])}
        self.fail(f'Không thấy nút {nhan}')

    def gui_ket_qua(self, ma, so_tien, ket_qua='THANH_CONG', chu_ky=None, **them):
        return self.client.post(KET_QUA, {'ma_tham_chieu': ma, 'so_tien': str(so_tien), 'ket_qua': ket_qua,
                                          'chu_ky': chu_ky or CongThanhToanAdapter.kyDuLieu(ma, so_tien, ket_qua),
                                          **them})


class UC08Tests(CoSoThanhToan):
    def test_tc09_thanh_cong_hai_lan_mot_khoan_thu_bo_han_giu_san_sang_xuat(self):
        order = self.dat_don()
        self.assertEqual((order.trang_thai, order.trang_thai_tt), ('CHO_THANH_TOAN', 'CHUA_THU'))
        ma, url = self.bat_dau_thanh_toan(order)
        gd = GiaoDichThanhToan.objects.get(ma_tham_chieu=ma)
        # b1–2: số tiền = tổng − đã thu; giao dịch KHOI_TAO, ONLINE, gắn đúng đơn.
        self.assertEqual((gd.trang_thai, gd.phuong_thuc, gd.so_tien, gd.don_hang_id),
                         ('KHOI_TAO', 'ONLINE', Decimal(10820000), order.pk))
        action, data = self.form_cong(url, 'Thanh toán thành công')
        self.assertEqual((action, data['quay_lai']), (KET_QUA, '1'))
        self.client.logout()  # Cổng gửi máy-máy: không có phiên.
        data.pop('quay_lai')
        response = self.client.post(KET_QUA, data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual((response.json()['trang_thai'], response.json()['lap_lai']), ('THANH_CONG', False))
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.trang_thai_tt, order.han_giu_hang),
                         ('SAN_SANG_XUAT', 'DA_THU_DU', None))
        self.assertEqual(set(GiuHang.objects.filter(don_hang=order).values_list('trang_thai', 'het_han_luc')),
                         {('DANG_GIU', None)})
        so_lich_su = LichSuTrangThaiDon.objects.filter(don_hang=order).count()
        # TC09: cổng gửi lại cùng kết quả -> trả kết quả cũ, không tạo khoản thu thứ hai, đơn không đổi.
        again = self.client.post(KET_QUA, data)
        self.assertEqual((again.status_code, again.json()['lap_lai']), (200, True))
        self.assertEqual(GiaoDichThanhToan.objects.filter(don_hang=order, trang_thai='THANH_CONG').count(), 1)
        self.assertEqual(LichSuTrangThaiDon.objects.filter(don_hang=order).count(), so_lich_su)
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.trang_thai_tt), ('SAN_SANG_XUAT', 'DA_THU_DU'))

    def test_trang_gia_lap_du_nam_nut_va_quay_lai_trang_ket_qua(self):
        order = self.dat_don()
        ma, url = self.bat_dau_thanh_toan(order)
        html = self.client.get(url).content.decode()
        for nhan in ('Thanh toán thành công', 'Khách hủy / cổng từ chối', 'Không gửi kết quả',
                     'Gửi kết quả sai chữ ký hoặc sai số tiền', 'Gửi lại kết quả lần nữa'):
            self.assertIn(f'>{nhan}<', html)
        action, data = self.form_cong(url, 'Thanh toán thành công')
        response = self.client.post(action, data)
        # quay_lai=1, chữ ký hợp lệ -> 303 về đường cố định của chính giao dịch (Hình 3.12 tt38).
        self.assertEqual((response.status_code, response['Location']), (303, f'/thanh-toan/quay-ve?maGD={ma}'))
        page = self.client.get(response['Location'])
        self.assertContains(page, 'Thanh toán thành công.')
        self.assertContains(page, 'Sẵn sàng xuất kho')
        # Nút "Gửi lại kết quả lần nữa" (A3): vẫn về trang kết quả, không ghi lần hai.
        action, data = self.form_cong(url, 'Gửi lại kết quả lần nữa')
        self.assertEqual(self.client.post(action, {**data, 'next': 'https://vi-du.invalid/'})['Location'],
                         f'/thanh-toan/quay-ve?maGD={ma}')
        self.assertEqual(GiaoDichThanhToan.objects.filter(don_hang=order, trang_thai='THANH_CONG').count(), 1)
        self.assertEqual(self.client.get('/gia-lap/cong-thanh-toan?maGD=KHONG-CO').status_code, 404)

    def test_a1_khach_huy_that_bai_don_giu_nguyen_thu_lai_duoc(self):
        order = self.dat_don()
        ma, url = self.bat_dau_thanh_toan(order)
        action, data = self.form_cong(url, 'Khách hủy / cổng từ chối')
        response = self.client.post(action, data)
        self.assertEqual(response['Location'], f'/thanh-toan/quay-ve?maGD={ma}')
        self.assertEqual(GiaoDichThanhToan.objects.get(ma_tham_chieu=ma).trang_thai, 'THAT_BAI')
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.trang_thai_tt), ('CHO_THANH_TOAN', 'CHUA_THU'))
        self.assertContains(self.client.get(response['Location']), 'Thanh toán ngay')  # Thử lại trong hạn giữ.
        ma2, _ = self.bat_dau_thanh_toan(order)
        self.assertNotEqual(ma, ma2)
        self.assertEqual(self.gui_ket_qua(ma2, 10820000).json()['trang_thai'], 'THANH_CONG')
        # Kết quả đến sau cho giao dịch đã THAT_BAI (kết thúc, Hình 3.15) bị từ chối, không ghi gì.
        self.assertEqual(self.gui_ket_qua(ma, 10820000).status_code, 409)
        self.assertEqual(GiaoDichThanhToan.objects.get(ma_tham_chieu=ma).trang_thai, 'THAT_BAI')

    def test_a4_sai_chu_ky_va_sai_so_tien_can_doi_soat_khong_ghi_nhan(self):
        order = self.dat_don()
        ma, url = self.bat_dau_thanh_toan(order)
        response = self.gui_ket_qua(ma, 10820000, chu_ky='0' * 64, quay_lai='1')
        self.assertEqual(response.status_code, 403)  # Sai chữ ký: 403 JSON kể cả có quay_lai.
        self.assertEqual(response.json()['trang_thai'], 'CAN_DOI_SOAT')
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.trang_thai_tt), ('CHO_THANH_TOAN', 'CHUA_THU'))
        # Cần đối soát chỉ Kế toán quyết (lát 4.8, test_48): kết quả đúng chữ ký đến sau cũng không đổi.
        self.assertEqual(self.gui_ket_qua(ma, 10820000).status_code, 409)
        # Sai số tiền (nút trang giả lập, chữ ký đúng trên số tiền sai) -> CAN_DOI_SOAT, về trang kết quả.
        ma2, url2 = self.bat_dau_thanh_toan(order)
        action, data = self.form_cong(url2, 'Gửi kết quả sai chữ ký hoặc sai số tiền')
        self.assertEqual(data['so_tien'], '10819000')
        response = self.client.post(action, data)
        self.assertEqual(response['Location'], f'/thanh-toan/quay-ve?maGD={ma2}')
        self.assertContains(self.client.get(response['Location']), 'cần Kế toán kiểm tra')
        self.assertEqual(GiaoDichThanhToan.objects.get(ma_tham_chieu=ma2).trang_thai, 'CAN_DOI_SOAT')
        self.assertFalse(GiaoDichThanhToan.objects.filter(don_hang=order, trang_thai='THANH_CONG').exists())
        order.refresh_from_db()
        self.assertEqual(order.trang_thai_tt, 'CHUA_THU')
        self.assertEqual(self.gui_ket_qua('KHONG-CO-MA', 1).status_code, 404)

    def test_a2_khong_nhan_ket_qua_cho_xac_minh_roi_doi_soat(self):
        order = self.dat_don()
        ma, url = self.bat_dau_thanh_toan(order)
        response = self.client.post('/gia-lap/cong-thanh-toan/khong-gui-ket-qua', {'maGD': ma})
        self.assertRedirects(response, f'/thanh-toan/quay-ve?maGD={ma}', fetch_redirect_response=False)
        self.assertContains(self.client.get(response.url), 'Chưa nhận được kết quả')
        self.assertEqual(GiaoDichThanhToan.objects.get(ma_tham_chieu=ma).trang_thai, 'CHO_XAC_MINH')
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'CHO_THANH_TOAN')
        # Giao dịch khác: khách về trang kết quả mà không trả -> đối soát xác nhận chưa trả -> THAT_BAI.
        ma2, _ = self.bat_dau_thanh_toan(order)
        self.client.get(f'/thanh-toan/quay-ve?maGD={ma2}')
        self.assertEqual(GiaoDichThanhToan.objects.get(ma_tham_chieu=ma2).trang_thai, 'CHO_XAC_MINH')
        out = StringIO()
        call_command('tac_vu_dinh_ky', '--viec', 'doi_soat_cong', stdout=out)
        self.assertIn('doi_soat_cong: 2', out.getvalue())
        self.assertEqual(GiaoDichThanhToan.objects.get(ma_tham_chieu=ma).trang_thai, 'THANH_CONG')
        self.assertEqual(GiaoDichThanhToan.objects.get(ma_tham_chieu=ma2).trang_thai, 'THAT_BAI')
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.trang_thai_tt, order.han_giu_hang),
                         ('SAN_SANG_XUAT', 'DA_THU_DU', None))
        # Chạy lại: không còn giao dịch Chờ xác minh, không ghi thêm.
        out = StringIO()
        call_command('tac_vu_dinh_ky', stdout=out)
        self.assertIn('doi_soat_cong: 0', out.getvalue())

    def test_a2_khoi_tao_qua_thoi_gian_cho_tac_vu_chuyen_cho_xac_minh(self):
        # UC08 A2, Hình 3.15 Khởi tạo -> Chờ xác minh; BANSI["CHO_KET_QUA_PHUT"] (người soát chốt 30 phút).
        from django.conf import settings
        from django.test import override_settings
        from gia_lap.cong_thanh_toan import CongThanhToanGiaLap
        self.assertEqual(settings.BANSI['CHO_KET_QUA_PHUT'], timedelta(minutes=30))
        order = self.dat_don()
        ma_cu, _ = self.bat_dau_thanh_toan(order)    # Khách đã trả trên cổng, không quay về, kết quả không về.
        ma_bo, _ = self.bat_dau_thanh_toan(order)    # Khách bỏ dở, không trả.
        ma_moi, _ = self.bat_dau_thanh_toan(order)   # Mới tạo, chưa quá thời gian chờ.
        CongThanhToanGiaLap.danhDauDaTraKhongGuiKetQua(ma_cu)
        GiaoDichThanhToan.objects.filter(ma_tham_chieu__in=[ma_cu, ma_bo]).update(
            thoi_diem=timezone.now() - timedelta(minutes=31))
        out = StringIO()
        call_command('tac_vu_dinh_ky', '--viec', 'doi_soat_cong', stdout=out)
        self.assertIn('doi_soat_cong: 2', out.getvalue())
        trang_thai = dict(GiaoDichThanhToan.objects.filter(don_hang=order).values_list('ma_tham_chieu', 'trang_thai'))
        self.assertEqual((trang_thai[ma_cu], trang_thai[ma_bo], trang_thai[ma_moi]),
                         ('THANH_CONG', 'THAT_BAI', 'KHOI_TAO'))
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.trang_thai_tt), ('SAN_SANG_XUAT', 'DA_THU_DU'))
        # Rút ngắn thời gian chờ (biến môi trường khi demo): giao dịch mới cũng vào Chờ xác minh rồi được hỏi lại.
        with override_settings(BANSI={**settings.BANSI, 'CHO_KET_QUA_PHUT': timedelta(seconds=0)}):
            call_command('tac_vu_dinh_ky', '--viec', 'doi_soat_cong', stdout=StringIO())
        # Đơn đã thu đủ: kết quả "chưa trả" của cổng -> THAT_BAI, không ghi gì thêm.
        self.assertEqual(GiaoDichThanhToan.objects.get(ma_tham_chieu=ma_moi).trang_thai, 'THAT_BAI')
        self.assertEqual(GiaoDichThanhToan.objects.filter(don_hang=order, trang_thai='THANH_CONG').count(), 1)

    def test_a2_cho_xac_minh_nhan_sai_so_tien_giu_nguyen(self):
        # Người soát chốt: Hình 3.15 không có cạnh Chờ xác minh -> Cần đối soát; giữ nguyên, ghi log.
        order = self.dat_don()
        ma, _ = self.bat_dau_thanh_toan(order)
        self.client.get(f'/thanh-toan/quay-ve?maGD={ma}')
        self.assertEqual(GiaoDichThanhToan.objects.get(ma_tham_chieu=ma).trang_thai, 'CHO_XAC_MINH')
        with self.assertLogs('forme', 'WARNING') as nhat_ky:
            self.client.logout()
            self.assertEqual(self.gui_ket_qua(ma, 10819000).json()['trang_thai'], 'CHO_XAC_MINH')
            self.assertEqual(self.gui_ket_qua(ma, 10820000, chu_ky='0' * 64).status_code, 403)
        self.assertIn('cho_xac_minh_giu_nguyen', ' '.join(nhat_ky.output))
        self.assertEqual(GiaoDichThanhToan.objects.get(ma_tham_chieu=ma).trang_thai, 'CHO_XAC_MINH')
        order.refresh_from_db()
        self.assertEqual(order.trang_thai_tt, 'CHUA_THU')

    def test_br13_hai_giao_dich_cung_don_khong_thu_vuot(self):
        order = self.dat_don()
        ma1, _ = self.bat_dau_thanh_toan(order)
        ma2, _ = self.bat_dau_thanh_toan(order)  # Khách mở hai lần cổng trước khi có kết quả.
        self.assertEqual(self.gui_ket_qua(ma1, 10820000).json()['trang_thai'], 'THANH_CONG')
        response = self.gui_ket_qua(ma2, 10820000)
        self.assertEqual(response.json()['trang_thai'], 'CAN_DOI_SOAT')  # Vượt số còn phải thu: không ghi nhận.
        self.assertEqual(GiaoDichThanhToan.objects.filter(don_hang=order, trang_thai='THANH_CONG').count(), 1)
        self.client.force_login(self.b)
        response = self.client.post(f'/thanh-toan/don/{order.ma_don}', follow=True)
        self.assertContains(response, 'Đơn không ở trạng thái được thanh toán.')

    def test_tra_no_khoan_phai_thu_hai_lan_tat_toan(self):
        order = self.dat_don('MUA_CHIU')
        # Dàn dựng kết quả UC13 b7 (đã kiểm ở test_uc13): khoản phải thu 10.820.000, đến hạn +15 ngày.
        khoan = KhoanPhaiThu.tao(order, order.tong_thanh_toan, timezone.localdate() + timedelta(days=15),
                                 timezone.localdate())
        self.client.force_login(self.b)
        url = f'/thanh-toan/khoan-phai-thu/{khoan.pk}'
        response = self.client.post(url, {'so_tien': 10820001})
        self.assertIn('không vượt số dư 10.820.000', ' '.join(map(str, get_messages(response.wsgi_request))))
        self.assertFalse(GiaoDichThanhToan.objects.filter(khoan_phai_thu=khoan).exists())
        for so_tien, so_du, trang_thai in ((4000000, 6820000, 'CHUA_DEN_HAN'), (6820000, 0, 'TAT_TOAN')):
            response = self.client.post(url, {'so_tien': so_tien})
            ma = parse_qs(urlparse(response.url).query)['maGD'][0]
            action, data = self.form_cong(response.url, 'Thanh toán thành công')
            self.assertEqual(data['so_tien'], str(so_tien))
            self.assertEqual(self.client.post(action, data)['Location'], f'/thanh-toan/quay-ve?maGD={ma}')
            khoan.refresh_from_db()
            self.assertEqual((khoan.so_du, khoan.trang_thai), (so_du, trang_thai))
        self.assertEqual(GiaoDichThanhToan.objects.filter(khoan_phai_thu=khoan, trang_thai='THANH_CONG').count(), 2)
        response = self.client.post(url, {'so_tien': 1})
        self.assertIn('không vượt số dư 0', ' '.join(map(str, get_messages(response.wsgi_request))))

    def test_a6_don_da_huy_ghi_mot_lan_khong_khoi_phuc_a5_giu_lai_ban_ghi_moi(self):
        order = self.dat_don()
        ma, _ = self.bat_dau_thanh_toan(order)
        DonHang.objects.filter(pk=order.pk).update(trang_thai='DA_HUY')  # Dàn dựng UC10/UC12 (lát 4.4, 5.1).
        self.assertEqual(self.gui_ket_qua(ma, 10820000).json()['trang_thai'], 'THANH_CONG')
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.trang_thai_tt), ('DA_HUY', 'CHUA_THU'))
        self.assertEqual(self.gui_ket_qua(ma, 10820000).json()['lap_lai'], True)
        # A5 (lát 4.4, test đầy đủ ở test_uc12_ngoai_le): đơn Chờ thanh toán nhưng giữ hàng đã quá hạn (tác vụ chưa
        # chạy) -> thử giữ lại theo UC12 b4: bản ghi cũ giải phóng, tạo GiuHang MỚI hetHanLuc rỗng, Sẵn sàng xuất kho.
        order3 = self.dat_don()
        ma3, _ = self.bat_dau_thanh_toan(order3)
        GiuHang.objects.filter(don_hang=order3).update(het_han_luc=timezone.now() - timedelta(minutes=1))
        self.gui_ket_qua(ma3, 10820000)
        order3.refresh_from_db()
        self.assertEqual((order3.trang_thai, order3.trang_thai_tt), ('SAN_SANG_XUAT', 'DA_THU_DU'))
        self.assertEqual(GiuHang.objects.filter(don_hang=order3, trang_thai='DANG_GIU', het_han_luc=None).count(), 2)
        self.assertEqual(GiuHang.objects.filter(don_hang=order3, trang_thai='DA_GIAI_PHONG').count(), 2)

    def test_quyen_khach_khac_nv_kho_va_ctrl(self):
        from django.core.exceptions import PermissionDenied
        order = self.dat_don()
        khac = self.khach_khac()
        self.client.force_login(khac)
        self.assertEqual(self.client.post(f'/thanh-toan/don/{order.ma_don}').status_code, 403)
        with self.assertRaises(PermissionDenied):
            ThanhToanCtrl(khac).taoThanhToan((DON, order.pk))
        ma, _ = self.bat_dau_thanh_toan(order)
        self.client.force_login(khac)
        self.assertEqual(self.client.get(f'/thanh-toan/quay-ve?maGD={ma}').status_code, 403)
        kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.client.force_login(kho)
        self.assertEqual(self.client.post(f'/thanh-toan/don/{order.ma_don}').status_code, 403)
        with self.assertRaises(PermissionDenied):
            ThanhToanCtrl(kho).taoThanhToan((KHOAN_PHAI_THU, 1), 1)
        self.client.logout()
        self.assertEqual(self.client.get('/gia-lap/cong-thanh-toan?maGD=' + ma).status_code, 404)  # DEBUG tắt.
