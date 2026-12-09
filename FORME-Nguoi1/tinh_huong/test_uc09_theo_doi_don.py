"""Lát 2.6: UC09 (KH-05) – TC27."""
from django.core.exceptions import PermissionDenied
from django.test import TestCase

from m3_ban_hang.dieu_khien import BanHangCtrl
from m3_ban_hang.models import DonHang
from .ho_tro_nguoi2 import dat_don, nap_mau, nguoi, tao_khach


class UC09Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        nap_mau()

    def setUp(self):
        self.b = nguoi('cuahangb')
        self.c = tao_khach('cuahangc')
        self.don_c = dat_don(self.c, {'AO-A-DEN-M': 50})

    def test_chi_thay_don_cua_minh_moi_nhat_truoc_loc_trang_thai(self):
        cac_don = BanHangCtrl(self.b).layDonCuaKhach()
        self.assertTrue(cac_don)
        self.assertTrue(all(d.khach_hang_id == self.b.pk for d in cac_don))
        self.assertNotIn(self.don_c, cac_don)
        self.assertEqual([d.ma_don for d in BanHangCtrl(self.b).layDonCuaKhach('SAN_SANG_XUAT')], ['DH-2611-0142'])

    def test_tc27_mo_don_khach_khac_tu_choi_va_ghi_nhat_ky(self):
        # TC27: "Từ chối truy cập và ghi nhật ký."
        with self.assertLogs('forme', level='WARNING') as log:
            with self.assertRaises(PermissionDenied):
                BanHangCtrl(self.b).xemChiTietDon(self.don_c.ma_don)
        self.assertIn(self.don_c.ma_don, log.output[0])
        self.client.force_login(self.b)
        with self.assertLogs('forme', level='WARNING'):
            self.assertEqual(self.client.get(f'/don-hang/{self.don_c.ma_don}').status_code, 403)

    def test_chi_tiet_du_muc_b3_va_nut_theo_trang_thai(self):
        # UC09 b3: dòng hàng, tiền, hình thức và trạng thái thanh toán, vận đơn, lịch sử, yêu cầu; b4 nút.
        self.client.force_login(self.c)
        response = self.client.get(f'/don-hang/{self.don_c.ma_don}')
        self.assertEqual(response.status_code, 200)
        for chuoi in ('Chờ thanh toán', 'Trả trước', 'Còn phải thu', 'Vận đơn', 'Thanh toán ngay', 'Yêu cầu hủy đơn'):
            self.assertContains(response, chuoi)
        self.assertContains(self.client.get(f'/don-hang/{self.don_c.ma_don}?tab=lich_su'), 'UC07: tạo đơn')
        self.client.force_login(self.b)
        response = self.client.get('/don-hang/DH-2610-0110')
        self.assertContains(response, 'Yêu cầu trả hàng')
        self.assertNotContains(response, 'Yêu cầu hủy đơn')
        self.assertEqual(self.client.get('/don-hang/KHONG-CO').status_code, 404)
        self.assertEqual(DonHang.objects.filter(ma_don=self.don_c.ma_don).count(), 1)
