"""Kịch bản UC13 và TC18 trên GiaoHangCtrl."""
from datetime import timedelta
from decimal import Decimal as D

from django.utils import timezone

from bansi.dieu_khien.giao_hang import GiaoHangCtrl
from bansi.loi import LoiNghiepVu
from bansi.models import ButToanGhiNhan, KhoanPhaiThu, PhieuNhap, PhieuXuat, VanDon
from bansi.tich_hop.van_chuyen import VanChuyenKhongPhanHoi
from .khung import NenTest


class KichBanGiaoHangTest(NenTest):
    def setUp(self):
        super().setUp()
        self.g = GiaoHangCtrl()
        self.ton(self.a, 30, 0)

    def don_da_xuat(self, ht):
        """Tiền hàng 11.000.000, chiết khấu 330.000, giá vốn 7.000.000 (BR14)."""
        d = self.don(ht, "DA_XUAT", 10670000, tien_chiet_khau=330000)
        d.tien_hang = 11000000; d.save()
        px = PhieuXuat.objects.create(ma_phieu="PX-1", loai="BAN_HANG", don_hang=d, nhan_vien=self.kho)
        px.them_dong(self.a, 100, D("70000.00")); px.xac_nhan()
        return d

    def giao_di(self, ht):
        d = self.don_da_xuat(ht)
        v = self.g.tao_van_don(d.pk, 1, self.ban.pk)
        self.g.ban_giao(d.pk, self.ban.pk)
        return d, v

    def tai(self, o):
        o.refresh_from_db()
        return o

    def test_uc13_tao_van_don_ban_giao(self):
        d = self.don_da_xuat("TRA_TRUOC")
        v = self.g.tao_van_don(d.pk, 2, self.ban.pk)
        self.assertEqual(v.trang_thai, "DA_TAO")
        self.assertTrue(v.ma_van_don.startswith("VC-"))
        with self.assertRaises(LoiNghiepVu):   # BR12: tối đa một vận đơn chính
            self.g.tao_van_don(d.pk, 1, self.ban.pk)
        self.g.ban_giao(d.pk, self.ban.pk)
        self.assertEqual((self.tai(d).trang_thai, self.tai(v).trang_thai), ("DANG_GIAO", "DA_BAN_GIAO"))
        self.g.ban_giao(d.pk, self.ban.pk)   # gọi lặp không đổi gì
        self.assertEqual(self.tai(d).trang_thai, "DANG_GIAO")

    def test_uc13_a1_don_vi_van_chuyen_khong_phan_hoi_nhap_ma_thu_cong(self):
        d = self.don_da_xuat("TRA_TRUOC")
        self.g.dich_vu.khong_phan_hoi = True
        with self.assertRaises(VanChuyenKhongPhanHoi):
            self.g.tao_van_don(d.pk, 1, self.ban.pk)
        self.assertFalse(VanDon.objects.exists())
        self.assertEqual(self.g.tao_van_don_thu_cong(d.pk, "GHN-777", "GHN", self.ban.pk).ma_van_don, "GHN-777")
        d2 = self.don("TRA_TRUOC", "DA_XUAT", 1)
        with self.assertRaises(LoiNghiepVu):   # mã đã dùng cho đơn khác
            self.g.tao_van_don_thu_cong(d2.pk, "GHN-777", "GHN", self.ban.pk)

    def test_tc18_giao_thanh_cong_hai_lan_mot_but_toan_mot_khoan_phai_thu(self):
        d, v = self.giao_di("MUA_CHIU")
        l1, l2 = self.g.cap_nhat_trang_thai(v.ma_van_don, "THANH_CONG"), self.g.cap_nhat_trang_thai(v.ma_van_don, "THANH_CONG")
        self.assertFalse(l1.da_xu_ly_truoc)
        self.assertTrue(l2.da_xu_ly_truoc)
        self.assertEqual(self.tai(d).trang_thai, "HOAN_THANH")
        bt = ButToanGhiNhan.objects.get()
        self.assertEqual((bt.loai, bt.doanh_thu, bt.chiet_khau, bt.gia_von, bt.hang_tra_lai), ("BAN_HANG", 11000000, 330000, 7000000, 0))
        k = KhoanPhaiThu.objects.get()
        self.assertEqual((k.so_tien_goc, k.so_du, k.trang_thai), (10670000, 10670000, "CHUA_DEN_HAN"))
        self.assertEqual(k.ngay_den_han, timezone.localdate() + timedelta(days=30))

    def test_tc18_don_tra_truoc_khong_sinh_khoan_phai_thu(self):
        d, v = self.giao_di("TRA_TRUOC")
        self.g.cap_nhat_trang_thai(v.ma_van_don, "THANH_CONG")
        self.assertEqual((ButToanGhiNhan.objects.count(), KhoanPhaiThu.objects.count()), (1, 0))

    def test_uc13_a2_giao_lai_tren_cung_van_don(self):
        d, v = self.giao_di("TRA_TRUOC")
        self.g.cap_nhat_trang_thai(v.ma_van_don, "GIAO_LAI")
        self.assertEqual(self.tai(d).trang_thai, "DANG_GIAO")
        self.g.cap_nhat_trang_thai(v.ma_van_don, "THANH_CONG")
        self.assertEqual(self.tai(d).trang_thai, "HOAN_THANH")

    def test_uc13_a3_hoan_hang_tao_lenh_nhan_hang_hoan_khong_co_but_toan(self):
        d, v = self.giao_di("TRA_TRUOC")
        kq = self.g.cap_nhat_trang_thai(v.ma_van_don, "HOAN_HANG")
        self.assertEqual(self.tai(d).trang_thai, "GIAO_THAT_BAI")
        lenh = kq.lenh_hoan_nhap
        self.assertEqual((lenh.loai, lenh.trang_thai), ("HOAN_NHAP", "NHAP"))
        self.assertEqual(lenh.phieu_xuat_goc, PhieuXuat.objects.get())
        ct = lenh.chi_tiet.get()
        self.assertEqual((ct.so_luong, ct.gia_von_don_vi), (100, D("70000.00")))
        self.assertFalse(ButToanGhiNhan.objects.exists())
        self.assertTrue(self.g.cap_nhat_trang_thai(v.ma_van_don, "HOAN_HANG").da_xu_ly_truoc)   # báo lặp không tạo lệnh thứ hai
        self.assertEqual(PhieuNhap.objects.count(), 1)

    def test_uc13_a4_cap_nhat_thu_cong_can_ly_do_va_chung_tu(self):
        d, v = self.giao_di("TRA_TRUOC")
        for ly_do, ct in [("", "bb.pdf"), ("mất kết nối", " ")]:
            with self.assertRaises(LoiNghiepVu):
                self.g.cap_nhat_thu_cong(v.ma_van_don, "THANH_CONG", ly_do, ct, self.ban.pk)
        self.assertEqual(self.tai(d).trang_thai, "DANG_GIAO")
        self.g.cap_nhat_thu_cong(v.ma_van_don, "THANH_CONG", "mất đồng bộ", "bb.pdf", self.ban.pk)
        self.assertEqual(self.tai(d).trang_thai, "HOAN_THANH")

    def test_uc13_van_don_chua_ban_giao_chua_co_ket_qua_giao(self):
        d = self.don_da_xuat("TRA_TRUOC")
        v = self.g.tao_van_don(d.pk, 1, self.ban.pk)
        with self.assertRaises(LoiNghiepVu):
            self.g.cap_nhat_trang_thai(v.ma_van_don, "THANH_CONG")
        self.assertEqual(self.tai(d).trang_thai, "DA_XUAT")
