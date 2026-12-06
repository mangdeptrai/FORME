"""Nạp dữ liệu mẫu rồi chạy các luồng chính qua API đúng như giao diện sẽ gọi."""
import json
from datetime import date

from django.core.management import call_command
from django.test import TestCase

from bansi.dieu_khien.kho import LuotDem
from bansi.models import DonHang, TonKho


class DuLieuMauTest(TestCase):
    def setUp(self):
        LuotDem.dat_lai()
        call_command("nap_du_lieu_mau", verbosity=0)

    def goi(self, ten, url, data=None, method="post"):
        self.client.logout()
        r = self.client.post("/api/dang-nhap", json.dumps({"ten_dang_nhap": ten, "mat_khau": "123456"}), content_type="application/json")
        self.assertEqual(r.status_code, 200, r.content)
        if method == "get":
            return self.client.get(url)
        return self.client.post(url, json.dumps(data or {}), content_type="application/json")

    def test_dang_nhap_sai_mat_khau_va_vai_tro(self):
        r = self.client.post("/api/dang-nhap", json.dumps({"ten_dang_nhap": "kho1", "mat_khau": "sai"}), content_type="application/json")
        self.assertEqual(r.status_code, 401)
        self.assertEqual(self.goi("kt1", "/api/toi", method="get").json()["vai_tro"], "KE_TOAN")
        self.assertEqual(self.goi("cus001", "/api/toi", method="get").json()["vai_tro"], "KHACH_HANG")

    def test_ton_kho_khop_file_tv1(self):
        ds = self.goi("kho1", "/api/kho/ton?tu_khoa=AK-KAKI", method="get").json()["dong"]
        self.assertEqual((ds[0]["ton_thuc_te"], ds[0]["ton_da_giu"]), (9, 9))   # AK-KAKI-L: tồn 9, đơn ORD202608002 giữ 9
        for t in TonKho.objects.all():   # tồn đã giữ luôn bằng tổng các bản ghi giữ hàng còn hiệu lực
            self.assertLessEqual(t.ton_da_giu, t.ton_thuc_te)

    def test_xuat_kho_don_ord202608002_thieu_hang_theo_file_tv1(self):
        d = DonHang.objects.get(ma_don="ORD202608002")
        r = self.goi("kho1", f"/api/kho/xuat/{d.pk}/xac-nhan", {"ds_quet": [{"sku": "AK-KAKI-L", "so_luong": 9}]}).json()
        self.assertFalse(r["da_xuat"])
        d.refresh_from_db()
        self.assertEqual((d.trang_thai, d.ly_do_ngoai_le), ("CHO_XU_LY_NGOAI_LE", "THIEU_HANG_KHI_XUAT"))

    def test_luong_xuat_kho_giao_hang_den_hoan_thanh(self):
        d = DonHang.objects.get(ma_don="DH-XK-001")
        self.goi("kho1", f"/api/kho/xuat/{d.pk}/chuan-bi")
        r = self.goi("kho1", f"/api/kho/xuat/{d.pk}/xac-nhan", {"ds_quet": [{"sku": "AT-TRANG-M", "so_luong": 40}, {"sku": "QJ-XANH-30", "so_luong": 10}]}).json()
        self.assertTrue(r["da_xuat"])
        van_don = self.goi("ban1", f"/api/giao-hang/{d.pk}/van-don", {"so_kien": 2}).json()
        self.goi("ban1", f"/api/giao-hang/{d.pk}/ban-giao")
        self.goi("ban1", "/api/giao-hang/cap-nhat-thu-cong", {"ma_van_don": van_don["ma_van_don"], "trang_thai": "THANH_CONG", "ly_do": "thử", "chung_tu": "x.pdf"})
        d.refresh_from_db()
        self.assertEqual(d.trang_thai, "HOAN_THANH")

    def test_man_giao_hang_ghi_nhan_thanh_toan_va_hoan_tien(self):
        self.assertEqual(len(self.goi("ban1", "/api/giao-hang", method="get").json()), 3)   # 2 đơn Đã xuất kho + 1 đơn Đang giao
        d = DonHang.objects.get(ma_don="ORD202609001")   # đơn CUS004 chờ thanh toán 2.280.000
        r = self.goi("kt1", "/api/thanh-toan/ghi-thu", {"loai": "DON_TRA_TRUOC", "id": d.pk, "so_tien": 2280000, "phuong_thuc": "CHUYEN_KHOAN", "ngay_thu": str(date.today()),
                                                         "ma_tham_chieu": "FT-THU-01", "chung_tu": "ct.pdf"}).json()
        self.assertEqual(r["giao_dich"]["trang_thai"], "THANH_CONG")
        d.refresh_from_db()
        self.assertEqual((d.trang_thai, d.trang_thai_tt), ("SAN_SANG_XUAT", "DA_THU_DU"))
        cho = self.goi("kt1", "/api/hoan-tien", method="get").json()
        self.assertEqual(len(cho), 1)
        duyet = self.goi("kt2", f"/api/hoan-tien/{cho[0]['id']}/duyet").json()   # kt2 khác người lập (ban1)
        self.assertEqual(duyet["trang_thai"], "DA_DUYET")
        hoan = self.goi("kt2", f"/api/hoan-tien/{cho[0]['id']}/thuc-hien", {"thu_cong": {}})
        self.assertEqual(hoan.status_code, 422)   # THU gốc là chuyển khoản: phải nhập mã tham chiếu và chứng từ của lần hoàn

    def test_nap_lai_can_co_xoa(self):
        from django.core.management.base import CommandError
        with self.assertRaises(CommandError):
            call_command("nap_du_lieu_mau", verbosity=0)
        call_command("nap_du_lieu_mau", "--xoa", verbosity=0)
        self.assertEqual(DonHang.objects.count(), 13)
