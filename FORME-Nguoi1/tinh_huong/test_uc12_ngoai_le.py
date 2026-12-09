"""Lát 4.4: UC12, TacVuDinhKy (BR08) – TC12, TC13, TC33. UC08/UC19 được giả lập bằng ghi THU (lát 4.1, 4.2)."""
from datetime import timedelta
from decimal import Decimal

from django.core.management import call_command
from django.db import transaction
from django.test import TestCase
from django.utils import timezone
from io import StringIO

from m3_ban_hang.dieu_khien import DatHangCtrl, LoiNghiepVu, LoiThieuTon
from m3_ban_hang.models import DonHang, GiuHang
from m4_kho_giao_hang.models import TonKho
from m6_hau_ban_hang.models import DeNghiHoanTien
from tac_vu_dinh_ky.dieu_khien import TacVuDinhKy
from .ho_tro_nguoi2 import bt, dat_don, ghi_thu_gia_lap, nap_mau, nguoi


class UC12Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        nap_mau()

    def setUp(self):
        self.b = nguoi('cuahangb')
        self.nv = DatHangCtrl(nguoi('banhang'))
        self.don = dat_don(self.b, {'AO-A-DEN-M': 50}, 'TRA_TRUOC')  # 6.000.000 − 180.000 + 150.000

    def het_han(self, don=None):
        don = don or self.don
        DonHang.objects.filter(pk=don.pk).update(han_giu_hang=timezone.now() - timedelta(minutes=1))
        TacVuDinhKy().hetHanGiuHang()
        don.refresh_from_db()
        return don

    def thu_du(self, don):
        # Giả lập ThanhToanCtrl: ghi THU, đặt DA_THU_DU rồi gọi điểm nối xuLyThuDu trong cùng giao dịch.
        ghi_thu_gia_lap(don, don.tong_thanh_toan)
        with transaction.atomic():
            khoa = DonHang.objects.select_for_update().get(pk=don.pk)
            khoa.capNhatTT('DA_THU_DU')
            DatHangCtrl().xuLyThuDu(khoa)
        don.refresh_from_db()
        return don

    def test_b1_tac_vu_het_han_giai_phong_vao_ngoai_le(self):
        giu_truoc = TonKho.objects.get(bien_the=bt('AO-A-DEN-M')).ton_da_giu
        out = StringIO()
        DonHang.objects.filter(pk=self.don.pk).update(han_giu_hang=timezone.now() - timedelta(minutes=1))
        call_command('tac_vu_dinh_ky', '--viec', 'het_han_giu_hang', stdout=out)
        self.don.refresh_from_db()
        self.assertEqual((self.don.trang_thai, self.don.ly_do_ngoai_le), ('CHO_XU_LY_NGOAI_LE', 'QUA_HAN_GIU'))
        self.assertIsNotNone(self.don.ngay_vao_ngoai_le)
        self.assertEqual(GiuHang.objects.get(don_hang=self.don).trang_thai, 'DA_GIAI_PHONG')
        self.assertEqual(TonKho.objects.get(bien_the=bt('AO-A-DEN-M')).ton_da_giu, giu_truoc - 50)
        self.assertFalse(DeNghiHoanTien.objects.filter(don_hang=self.don).exists())

    def test_giu_lai_tao_ban_ghi_moi_va_a3_khong_giu_lai_lan_hai(self):
        self.het_han()
        cu = GiuHang.objects.get(don_hang=self.don)
        don = self.nv.giuLaiHang(self.don.ma_don)
        self.assertEqual((don.trang_thai, don.so_lan_giu_lai, don.ngay_vao_ngoai_le), ('CHO_THANH_TOAN', 1, None))
        moi = GiuHang.objects.get(don_hang=self.don, trang_thai='DANG_GIU')
        self.assertNotEqual(moi.pk, cu.pk)  # bản ghi mới, không kích hoạt lại lịch sử
        cu.refresh_from_db()
        self.assertEqual(cu.trang_thai, 'DA_GIAI_PHONG')
        self.het_han()  # A5: hết hạn giữ mới → đợt ngoại lệ mới
        with self.assertRaises(LoiNghiepVu):
            self.nv.giuLaiHang(self.don.ma_don)

    def test_a1_thieu_hang_hoan_tac_va_hen_kiem_tra(self):
        self.het_han()
        TonKho.objects.filter(bien_the=bt('AO-A-DEN-M')).update(ton_da_giu=350)
        with self.assertRaises(LoiThieuTon):
            self.nv.giuLaiHang(self.don.ma_don)
        self.don.refresh_from_db()
        self.assertEqual(self.don.trang_thai, 'CHO_XU_LY_NGOAI_LE')
        self.assertFalse(GiuHang.objects.filter(don_hang=self.don, trang_thai='DANG_GIU').exists())
        self.nv.henKiemTraLai(self.don.ma_don, timezone.localdate() + timedelta(days=1), 'chờ nhập lô mới')
        self.assertTrue(self.don.ref_lich_su_trang_thai_don_don_hang.filter(ly_do__contains='hẹn kiểm tra').exists())

    def test_tc12_thanh_toan_du_sau_qua_han_tao_ban_ghi_moi(self):
        # TC12: "Tạo bản ghi giữ hàng mới; đủ hàng thì đơn sẵn sàng xuất, thiếu hàng chuyển ngoại lệ."
        self.het_han()
        cu = GiuHang.objects.get(don_hang=self.don)
        don = self.thu_du(self.don)
        self.assertEqual(don.trang_thai, 'SAN_SANG_XUAT')
        moi = GiuHang.objects.get(don_hang=don, trang_thai='DANG_GIU')
        self.assertNotEqual(moi.pk, cu.pk)
        self.assertIsNone(moi.het_han_luc)

    def test_tc12_thieu_hang_o_lai_ngoai_le_da_tt(self):
        self.het_han()
        TonKho.objects.filter(bien_the=bt('AO-A-DEN-M')).update(ton_da_giu=350)
        don = self.thu_du(self.don)
        self.assertEqual((don.trang_thai, don.ly_do_ngoai_le), ('CHO_XU_LY_NGOAI_LE', 'DA_TT_THIEU_HANG'))
        self.assertFalse(GiuHang.objects.filter(don_hang=don, trang_thai='DANG_GIU').exists())

    def test_thu_du_trong_han_bo_han_giu(self):
        don = self.thu_du(self.don)
        self.assertEqual((don.trang_thai, don.han_giu_hang), ('SAN_SANG_XUAT', None))
        self.assertIsNone(GiuHang.objects.get(don_hang=don).het_han_luc)

    def test_a5_tu_huy_72_gio_chua_thu_dong_nao(self):
        self.het_han()
        DonHang.objects.filter(pk=self.don.pk).update(ngay_vao_ngoai_le=timezone.now() - timedelta(hours=73))
        self.assertEqual(TacVuDinhKy().tuHuyQuaHanNgoaiLe(), 1)
        self.don.refresh_from_db()
        self.assertEqual(self.don.trang_thai, 'DA_HUY')
        self.assertFalse(DeNghiHoanTien.objects.filter(don_hang=self.don).exists())

    def test_da_thu_mot_phan_khong_tu_huy(self):
        self.het_han()
        ghi_thu_gia_lap(self.don, 1000000)
        DonHang.objects.filter(pk=self.don.pk).update(ngay_vao_ngoai_le=timezone.now() - timedelta(hours=73))
        self.assertEqual(TacVuDinhKy().tuHuyQuaHanNgoaiLe(), 0)
        self.assertTrue(self.nv.layDonNgoaiLe()['cac_dong'][0]['qua_thoi_han'])

    def test_tc13_tc33_tien_ve_sau_huy_vao_tien_cho_hoan(self):
        # TC13/TC33: "Ghi THU một lần và đưa vào Tiền chờ hoàn; đơn vẫn Đã hủy, không giữ hàng mới."
        self.het_han()
        self.nv.huyDonNgoaiLe(self.don.ma_don, 'Khách không phản hồi')
        don = self.thu_du(self.don)
        self.assertEqual(don.trang_thai, 'DA_HUY')
        self.assertFalse(GiuHang.objects.filter(don_hang=don, trang_thai='DANG_GIU').exists())
        cho = self.nv.layTienChoHoan()
        self.assertEqual([(r['don'].ma_don, r['cho_hoan']) for r in cho], [(don.ma_don, don.tong_thanh_toan)])
        dn = self.nv.lapDeNghiHoanTien(don.ma_don, don.tong_thanh_toan)
        self.assertEqual((dn.nguon_phat_sinh, dn.trang_thai, dn.nguoi_lap.ten_dang_nhap), ('THU_SAU_HUY', 'CHO_DUYET', 'banhang'))
        self.assertEqual(self.nv.layTienChoHoan(), [])
        with self.assertRaises(LoiNghiepVu):  # không vượt Σ THU
            self.nv.lapDeNghiHoanTien(don.ma_don, Decimal(1))

    def test_http_nb01_va_quyen(self):
        self.het_han()
        self.client.force_login(nguoi('banhang'))
        response = self.client.get('/noi-bo/ban-hang/ngoai-le')
        self.assertContains(response, self.don.ma_don)
        self.assertContains(response, 'Quá hạn giữ hàng')
        response = self.client.post(f'/noi-bo/ban-hang/ngoai-le/{self.don.ma_don}/huy', {'ly_do': 'Khách hủy'})
        self.assertRedirects(response, '/noi-bo/ban-hang/ngoai-le')
        self.client.force_login(self.b)
        self.assertEqual(self.client.get('/noi-bo/ban-hang/ngoai-le').status_code, 403)
