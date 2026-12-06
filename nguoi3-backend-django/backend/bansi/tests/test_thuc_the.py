from datetime import date
from decimal import Decimal as D

from django.test import SimpleTestCase, TestCase

from bansi.loi import LoiNghiepVu
from bansi.models import DonHang, GiaoDichThanhToan, KhachHang, KhoanPhaiThu, TonKho
from bansi.tich_hop.chu_ky import ky


class LogicThucTheTest(SimpleTestCase):
    def test_br10_gia_von_binh_quan_sau_nhap(self):
        t = TonKho(ton_thuc_te=50, ton_da_giu=0, gia_von_binh_quan=D("60000.00"))
        self.assertEqual(t.nhap(100, D("70000")), D("66666.67"))   # (50×60000 + 100×70000) / 150
        self.assertEqual(t.ton_thuc_te, 150)

    def test_br10_nhap_vao_kho_rong_lay_gia_nhap(self):
        self.assertEqual(TonKho(ton_thuc_te=0, ton_da_giu=0, gia_von_binh_quan=D(0)).nhap(10, D("70000")), D("70000.00"))

    def test_br07_ton_kha_dung_va_giu(self):
        t = TonKho(ton_thuc_te=100, ton_da_giu=30)
        self.assertEqual(t.kha_dung, 70)
        self.assertTrue(t.giu(70))
        self.assertFalse(t.giu(1))
        self.assertEqual(t.ton_da_giu, 100)

    def test_xuat_giam_ca_ton_thuc_te_va_ton_da_giu(self):
        t = TonKho(ton_thuc_te=100, ton_da_giu=30, gia_von_binh_quan=D("70000"))
        self.assertEqual(t.xuat(20), D("70000"))
        self.assertEqual((t.ton_thuc_te, t.ton_da_giu), (80, 10))
        with self.assertRaises(LoiNghiepVu):
            t.xuat(11)

    def test_giao_dich_chi_chuyen_theo_hinh_315(self):
        g = GiaoDichThanhToan(ma_tham_chieu="M1", trang_thai="CAN_DOI_SOAT")
        with self.assertRaises(LoiNghiepVu):
            g.cap_nhat("CHO_XAC_MINH")

    def test_xac_minh_chu_ky_va_so_tien(self):
        g = GiaoDichThanhToan(ma_tham_chieu="ONL-1", so_tien=D("500000"))
        k = ky("k", "ONL-1", "500000", "THANH_CONG")
        self.assertTrue(g.xac_minh(k, "THANH_CONG", "k", D("500000")))
        self.assertFalse(g.xac_minh(k, "THANH_CONG", "k", D("500001")))   # sai số tiền
        self.assertFalse(g.xac_minh(k, "THAT_BAI", "k", D("500000")))     # chữ ký bao phủ kết quả
        self.assertFalse(g.xac_minh("x" + k, "THANH_CONG", "k", D("500000")))


class RangBuocCsdlTest(TestCase):
    """Ràng buộc CHECK/UNIQUE khai báo ở Meta của model (RPN3 Bảng 5.x)."""

    def test_tc14_khoan_phai_thu_chan_so_tien_vuot_so_du(self):
        kh = KhachHang.objects.create(username="k", ten_cua_hang="B")
        don = DonHang.objects.create(ma_don="D1", khach_hang=kh, hinh_thuc_tt="MUA_CHIU", trang_thai="HOAN_THANH", so_ngay_no=30)
        k = KhoanPhaiThu.tao(don, D("1000000"), date(2026, 11, 1))
        with self.assertRaises(LoiNghiepVu):
            k.ghi_thu(D("2000000"))
        k.refresh_from_db()
        self.assertEqual(k.so_du, 1000000)
        k.ghi_thu(D("1000000"))
        self.assertEqual((k.trang_thai, k.ngay_den_han), ("TAT_TOAN", date(2026, 12, 1)))

    def test_don_hang_chi_di_theo_bang_chuyen_hinh_35(self):
        kh = KhachHang.objects.create(username="k", ten_cua_hang="B")
        d = DonHang.objects.create(ma_don="D2", khach_hang=kh, hinh_thuc_tt="TRA_TRUOC", trang_thai="DA_XUAT")
        with self.assertRaises(LoiNghiepVu):
            d.chuyen_trang_thai("HOAN_THANH")
        d.chuyen_trang_thai("DANG_GIAO"); d.chuyen_trang_thai("DANG_GIAO"); d.chuyen_trang_thai("HOAN_THANH")
        with self.assertRaises(LoiNghiepVu):
            d.chuyen_trang_thai("DA_HUY")
        self.assertEqual(d.lich_su.count(), 3)
