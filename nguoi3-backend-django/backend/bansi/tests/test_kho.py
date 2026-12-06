"""Kịch bản TC16, TC17, TC19, TC20, TC21, TC34 và UC15, UC17, UC29 trên KhoCtrl."""
from decimal import Decimal as D

from bansi.dieu_khien.kho import KhoCtrl
from bansi.loi import KhongCoQuyen, LoiNghiepVu, SkuDangKiemKe
from bansi.models import (ChiPhi, ChiTietPhieuNhap, ChiTietYeuCau, GiuHang, PhieuNhap, PhieuXuat, TonKho, YeuCauHuyTra)
from .khung import NenTest


class KichBanKhoTest(NenTest):
    def setUp(self):
        super().setUp()
        self.k = KhoCtrl()
        self.ton_a, self.ton_b = self.ton(self.a, 50, 20), self.ton(self.b, 60, 30)

    def tai(self, o):
        o.refresh_from_db()
        return o

    # ---------------- UC15 ----------------
    def test_uc15_nhap_thanh_pham_tinh_lai_gia_von_binh_quan(self):
        self.ton_a.gia_von_binh_quan = D("60000.00"); self.ton_a.save()
        p = self.k.tao_phieu_nhap(self.kho.pk)
        self.assertEqual((p.loai, p.trang_thai), ("THANH_PHAM", "NHAP"))
        self.k.them_dong_nhap(p.pk, "A-DEN-M", 100, D("70000"))
        xn = self.k.xac_nhan_nhap_kho(p.pk, self.kho.pk)
        self.assertEqual(xn.trang_thai, "DA_XAC_NHAN")
        self.assertEqual(self.tai(self.ton_a).ton_thuc_te, 150)
        self.assertEqual(self.ton_a.gia_von_binh_quan, D("66666.67"))
        self.assertEqual(xn.chi_tiet.get().gia_von_binh_quan_sau, D("66666.67"))

    def test_uc15_a1_sku_chua_ton_tai_du_lieu_sai_va_quyen(self):
        p = self.k.tao_phieu_nhap(self.kho.pk)
        for sku, sl, gia in [("KHONG-CO", 1, 1), ("A-DEN-M", 0, 70000), ("A-DEN-M", 5, 0)]:
            with self.assertRaises(LoiNghiepVu):
                self.k.them_dong_nhap(p.pk, sku, sl, D(gia))
        with self.assertRaises(KhongCoQuyen):
            self.k.tao_phieu_nhap(self.ban.pk)   # chỉ NV kho

    def test_uc15_phieu_da_xac_nhan_khong_sua_va_khong_cong_ton_lan_hai(self):
        p = self.k.tao_phieu_nhap(self.kho.pk)
        self.k.them_dong_nhap(p.pk, "A-DEN-M", 10, D("70000"))
        self.k.xac_nhan_nhap_kho(p.pk, self.kho.pk); self.k.xac_nhan_nhap_kho(p.pk, self.kho.pk)
        self.assertEqual(self.tai(self.ton_a).ton_thuc_te, 60)
        with self.assertRaises(LoiNghiepVu):
            self.k.them_dong_nhap(p.pk, "A-DEN-M", 1, D("70000"))

    # ---------------- UC16 ----------------
    def test_tc16_quet_thieu_mot_sku_chan_xuat_nguyen_don_khong_tru_ton(self):
        d = self.don_san_sang()
        self.k.bat_dau_chuan_bi(d.pk, self.kho.pk)
        self.assertEqual(self.tai(d).trang_thai, "DANG_CHUAN_BI")
        kq = self.k.xac_nhan_xuat(d.pk, [{"sku": "A-DEN-M", "so_luong": 20}, {"sku": "A-DEN-L", "so_luong": 23}], self.kho.pk)
        self.assertFalse(kq.da_xuat)
        self.assertEqual(kq.sku_thieu_hoac_lech, ["A-DEN-L"])
        self.assertEqual((self.tai(self.ton_a).ton_thuc_te, self.ton_a.ton_da_giu), (50, 20))   # không trừ tồn SKU nào
        self.assertEqual((self.tai(self.ton_b).ton_thuc_te, self.ton_b.ton_da_giu), (60, 30))
        self.assertEqual((self.tai(d).trang_thai, d.ly_do_ngoai_le), ("CHO_XU_LY_NGOAI_LE", "THIEU_HANG_KHI_XUAT"))
        self.assertFalse(PhieuXuat.objects.exists())
        self.assertEqual(GiuHang.objects.filter(trang_thai="DANG_GIU").count(), 2)

    def test_tc17_xac_nhan_xuat_hai_lan_tra_phieu_da_co_khong_tru_ton_lan_hai(self):
        d = self.don_san_sang()
        self.k.bat_dau_chuan_bi(d.pk, self.kho.pk)
        quet = [{"sku": "A-DEN-M", "so_luong": 20}, {"sku": "A-DEN-L", "so_luong": 30}]
        l1, l2 = self.k.xac_nhan_xuat(d.pk, quet, self.kho.pk), self.k.xac_nhan_xuat(d.pk, quet, self.kho.pk)
        self.assertTrue(l1.da_xuat and not l1.phieu_da_co_truoc and l2.phieu_da_co_truoc)
        self.assertEqual(l1.phieu_xuat.pk, l2.phieu_xuat.pk)
        self.assertEqual(PhieuXuat.objects.count(), 1)
        self.assertEqual((self.tai(self.ton_a).ton_thuc_te, self.ton_a.ton_da_giu, self.tai(self.ton_b).ton_thuc_te, self.ton_b.ton_da_giu), (30, 0, 30, 0))
        self.assertEqual(self.tai(d).trang_thai, "DA_XUAT")
        self.assertEqual(self.tai(l1.phieu_xuat).tong_gia_von, 3500000)   # (20+30) × 70.000
        self.assertFalse(GiuHang.objects.filter(trang_thai="DANG_GIU").exists())

    def test_uc16_a2_don_bi_huy_trong_luc_chuan_bi(self):
        d = self.don_san_sang()
        self.k.bat_dau_chuan_bi(d.pk, self.kho.pk)
        d = self.tai(d); d.trang_thai = "DA_HUY"; d.save()
        with self.assertRaises(LoiNghiepVu):
            self.k.xac_nhan_xuat(d.pk, [{"sku": "A-DEN-M", "so_luong": 20}, {"sku": "A-DEN-L", "so_luong": 30}], self.kho.pk)
        self.assertEqual(self.tai(self.ton_a).ton_thuc_te, 50)

    # ---------------- UC17 ----------------
    def lenh_hoan_nhap(self, don, sl):
        px = PhieuXuat.objects.create(ma_phieu="PX-GOC", loai="BAN_HANG", don_hang=don, nhan_vien=self.kho, trang_thai="DA_XAC_NHAN")
        lenh = PhieuNhap.objects.create(ma_phieu="PN-LENH", loai="HOAN_NHAP", nhan_vien=self.kho, phieu_xuat_goc=px)
        ChiTietPhieuNhap.objects.create(phieu_nhap=lenh, bien_the=self.a, so_luong=sl, gia_von_don_vi=D("70000"), gia_von_binh_quan_sau=D("70000"))
        return lenh

    def test_uc17_nhan_hang_hoan_tung_dot_chi_phi_hang_hong_va_huy_don_khi_nhan_du(self):
        d = self.don("TRA_TRUOC", "GIAO_THAT_BAI", 700000)
        lenh = self.lenh_hoan_nhap(d, 10)
        d1 = self.k.xac_nhan_phan_loai(lenh.pk, [{"bien_the_id": self.a.pk, "dat": 6, "loi": 2, "khong_nhan": 0}], self.kho.pk, "bien-ban.pdf")
        self.assertEqual(self.tai(self.ton_a).ton_thuc_te, 56)   # 50 + 6 (phần Đạt)
        self.assertEqual(self.tai(lenh).trang_thai, "DA_XAC_NHAN")
        ct = lenh.chi_tiet.get()
        self.assertEqual((ct.so_luong, ct.so_luong_loi), (6, 2))
        self.assertIsNotNone(d1.lenh_nhan_tiep)   # còn 2 chưa nhận
        self.assertEqual(d1.lenh_nhan_tiep.chi_tiet.get().so_luong, 2)
        self.assertFalse(d1.don_da_huy)
        cp = ChiPhi.objects.get()
        self.assertEqual((cp.loai_chi_phi, cp.so_tien, cp.chung_tu), ("HANG_HONG", 140000, "bien-ban.pdf"))   # 2 × 70.000
        self.assertEqual(self.tai(d).trang_thai, "GIAO_THAT_BAI")
        lai = self.k.xac_nhan_phan_loai(lenh.pk, [{"bien_the_id": self.a.pk, "dat": 6, "loi": 2, "khong_nhan": 0}], self.kho.pk)
        self.assertTrue(lai.da_xac_nhan_truoc)   # nhận lặp không ghi lần hai
        self.assertEqual((self.tai(self.ton_a).ton_thuc_te, ChiPhi.objects.count()), (56, 1))
        d2 = self.k.xac_nhan_phan_loai(d1.lenh_nhan_tiep.pk, [{"bien_the_id": self.a.pk, "dat": 0, "loi": 0, "khong_nhan": 2}], self.kho.pk)
        self.assertIsNone(d2.lenh_nhan_tiep)
        self.assertTrue(d2.don_da_huy)   # BR15: nhận đủ thì hủy đơn
        self.assertEqual(self.tai(d).trang_thai, "DA_HUY")

    def test_uc17_tong_ba_so_vuot_so_con_duoc_nhan_bi_chan(self):
        lenh = self.lenh_hoan_nhap(self.don("TRA_TRUOC", "GIAO_THAT_BAI", 700000), 10)
        with self.assertRaises(LoiNghiepVu):
            self.k.xac_nhan_phan_loai(lenh.pk, [{"bien_the_id": self.a.pk, "dat": 8, "loi": 2, "khong_nhan": 1}], self.kho.pk)
        self.assertEqual((self.tai(self.ton_a).ton_thuc_te, self.tai(lenh).trang_thai), (50, "NHAP"))

    def test_uc17_hang_tra_cong_don_vao_chi_tiet_yeu_cau(self):
        d = self.don("MUA_CHIU", "HOAN_THANH", 1400000)
        ctd = self.dong_don(d, self.a, 20)
        yc = YeuCauHuyTra.objects.create(don_hang=d, loai="TRA", trang_thai="CHO_NHAN_HANG")
        cy = ChiTietYeuCau.objects.create(yeu_cau_huy_tra=yc, chi_tiet_don_hang=ctd, so_luong_yeu_cau=10)
        lenh = self.lenh_hoan_nhap(d, 10); lenh.loai, lenh.yeu_cau_huy_tra = "HANG_TRA", yc; lenh.save()
        self.k.xac_nhan_phan_loai(lenh.pk, [{"bien_the_id": self.a.pk, "dat": 7, "loi": 1, "khong_nhan": 0}], self.kho.pk)
        self.tai(cy)
        self.assertEqual((cy.so_luong_dat, cy.so_luong_loi_sx, cy.gia_von_don_vi), (7, 1, D("70000")))
        self.assertEqual(self.tai(d).trang_thai, "HOAN_THANH")   # UC17 không tự chốt TRA_HANG hay hủy đơn

    # ---------------- UC18 ----------------
    def kiem_ke(self, bt, ton_dem):
        p = self.k.lap_phieu_kiem_ke(self.kho.pk, [bt.pk])
        self.k.bat_dau_dem(p.pk, bt.pk, self.kho.pk)
        self.k.chot_dem(p.pk, bt.pk, ton_dem, self.kho.pk)
        return p

    def test_tc34_yeu_cau_xuat_cho_den_khi_chot_dem_sau_do_xuat_20_con_80_chenh_lech_0(self):
        self.ton_a.ton_thuc_te, self.ton_a.ton_da_giu = 100, 20; self.ton_a.save()
        d = self.don("TRA_TRUOC", "SAN_SANG_XUAT", 1400000)
        self.dong_don(d, self.a, 20); self.giu(d, self.a, 20)
        self.k.bat_dau_chuan_bi(d.pk, self.kho.pk)
        quet = [{"sku": "A-DEN-M", "so_luong": 20}]
        p = self.k.lap_phieu_kiem_ke(self.kho.pk, [self.a.pk])
        self.assertEqual(self.k.bat_dau_dem(p.pk, self.a.pk, self.kho.pk), 100)
        with self.assertRaises(SkuDangKiemKe):   # phải chờ
            self.k.xac_nhan_xuat(d.pk, quet, self.kho.pk)
        self.assertEqual(self.tai(self.ton_a).ton_thuc_te, 100)
        self.k.chot_dem(p.pk, self.a.pk, 100, self.kho.pk)
        self.assertTrue(self.k.xac_nhan_xuat(d.pk, quet, self.kho.pk).da_xuat)   # sau chốt: xuất được
        self.assertEqual(self.tai(self.ton_a).ton_thuc_te, 80)
        self.k.gui_duyet(p.pk, self.kho.pk)
        self.k.duyet_kiem_ke(p.pk, self.ke_toan.pk)
        self.assertEqual(self.tai(self.ton_a).ton_thuc_te, 80)   # chênh lệch 0: không đổi
        self.assertFalse(PhieuNhap.objects.exists())
        self.assertEqual(PhieuXuat.objects.count(), 1)   # chỉ phiếu bán hàng
        self.assertFalse(ChiPhi.objects.exists())

    def test_uc18_a2_con_phieu_nhap_chua_xac_nhan_thi_chan_chup_ton(self):
        pn = self.k.tao_phieu_nhap(self.kho.pk)
        self.k.them_dong_nhap(pn.pk, "A-DEN-M", 5, D("70000"))
        p = self.k.lap_phieu_kiem_ke(self.kho.pk, [self.a.pk])
        with self.assertRaises(LoiNghiepVu):
            self.k.bat_dau_dem(p.pk, self.a.pk, self.kho.pk)

    def test_tc20_cong_chenh_lech_vao_ton_hien_tai_duyet_lan_hai_bi_chan(self):
        self.ton_a.ton_thuc_te, self.ton_a.ton_da_giu = 100, 20; self.ton_a.save()
        d = self.don("TRA_TRUOC", "SAN_SANG_XUAT", 1400000)
        self.dong_don(d, self.a, 20); self.giu(d, self.a, 20)
        p = self.kiem_ke(self.a, 98)   # sổ sách 100, đếm 98: chênh lệch −2
        self.k.bat_dau_chuan_bi(d.pk, self.kho.pk)
        self.k.xac_nhan_xuat(d.pk, [{"sku": "A-DEN-M", "so_luong": 20}], self.kho.pk)   # xuất thêm trước khi duyệt: tồn 80
        self.assertEqual(self.tai(self.ton_a).ton_thuc_te, 80)
        self.k.gui_duyet(p.pk, self.kho.pk)
        self.k.duyet_kiem_ke(p.pk, self.ke_toan.pk)
        self.assertEqual(self.tai(self.ton_a).ton_thuc_te, 78)   # 80 + (−2), không ghi đè về 98
        cp = ChiPhi.objects.get()
        self.assertEqual((cp.loai_chi_phi, cp.so_tien), ("HAO_HUT", 140000))   # 2 × 70.000
        self.assertEqual(PhieuXuat.objects.filter(loai="DIEU_CHINH_GIAM").count(), 1)
        with self.assertRaises(LoiNghiepVu):   # duyệt lần hai bị chặn
            self.k.duyet_kiem_ke(p.pk, self.ke_toan.pk)
        self.assertEqual((self.tai(self.ton_a).ton_thuc_te, ChiPhi.objects.count()), (78, 1))

    def test_uc18_thua_lap_phieu_nhap_dieu_chinh_tang(self):
        p = self.kiem_ke(self.a, 55)   # sổ sách 50, đếm 55
        self.k.gui_duyet(p.pk, self.kho.pk); self.k.duyet_kiem_ke(p.pk, self.ke_toan.pk)
        self.assertEqual((self.tai(self.ton_a).ton_thuc_te, self.ton_a.gia_von_binh_quan), (55, D("70000.00")))
        dc = PhieuNhap.objects.get()
        self.assertEqual((dc.loai, dc.trang_thai), ("DIEU_CHINH_TANG", "DA_XAC_NHAN"))
        self.assertFalse(ChiPhi.objects.exists())   # thừa không ghi hao hụt

    def test_tc19_kiem_ke_thieu_hang_dang_giu_giai_phong_phan_bi_anh_huong_don_chuyen_ngoai_le(self):
        self.ton_a.ton_thuc_te, self.ton_a.ton_da_giu = 100, 60; self.ton_a.save()
        d1 = self.don("TRA_TRUOC", "SAN_SANG_XUAT", 2100000); self.dong_don(d1, self.a, 30); g1 = self.giu(d1, self.a, 30)
        d2 = self.don("TRA_TRUOC", "SAN_SANG_XUAT", 2100000); self.dong_don(d2, self.a, 30); g2 = self.giu(d2, self.a, 30)
        d2.trang_thai_tt = "DA_THU_DU"; d2.save()
        p = self.kiem_ke(self.a, 40)   # thiếu 60: tồn mới 40 < đã giữ 60
        self.k.gui_duyet(p.pk, self.kho.pk); self.k.duyet_kiem_ke(p.pk, self.ke_toan.pk)
        self.assertEqual((self.tai(self.ton_a).ton_thuc_te, self.ton_a.ton_da_giu), (40, 30))   # tồn đã giữ không vượt tồn thực tế
        self.assertEqual(self.tai(d1).trang_thai, "SAN_SANG_XUAT")   # đơn cũ hơn vẫn giữ được
        self.assertEqual((self.tai(d2).trang_thai, d2.ly_do_ngoai_le), ("CHO_XU_LY_NGOAI_LE", "DA_TT_THIEU_HANG"))
        self.assertEqual((self.tai(g2).trang_thai, self.tai(g1).trang_thai), ("DA_GIAI_PHONG", "DANG_GIU"))

    def test_tc21_nguoi_lap_tu_duyet_bi_chan(self):
        p = self.kiem_ke(self.a, 50)
        self.k.gui_duyet(p.pk, self.kho.pk)
        with self.assertRaises(KhongCoQuyen):   # NV kho không có vai trò duyệt
            self.k.duyet_kiem_ke(p.pk, self.kho.pk)
        p = self.tai(p); p.nguoi_lap = self.ke_toan; p.save()   # người duyệt trùng người lập
        with self.assertRaises(LoiNghiepVu):
            self.k.duyet_kiem_ke(p.pk, self.ke_toan.pk)
        self.assertEqual(self.tai(p).trang_thai, "CHO_DUYET")

    def test_uc18_luot_dem_bi_gian_doan_va_tu_choi(self):
        p = self.k.lap_phieu_kiem_ke(self.kho.pk, [self.a.pk])
        self.k.bat_dau_dem(p.pk, self.a.pk, self.kho.pk)
        self.ton_a.ton_thuc_te = 49; self.ton_a.save()   # di chuyển ngoài quy trình trong lượt đếm
        with self.assertRaises(LoiNghiepVu):
            self.k.chot_dem(p.pk, self.a.pk, 50, self.kho.pk)
        self.k.bat_dau_dem(p.pk, self.a.pk, self.kho.pk)   # lượt đã bị hủy: được chụp, đếm lại
        self.k.chot_dem(p.pk, self.a.pk, 49, self.kho.pk)
        self.k.gui_duyet(p.pk, self.kho.pk)
        self.k.tu_choi_kiem_ke(p.pk, self.ke_toan.pk, "đếm lại khu B")
        self.assertEqual((self.tai(p).trang_thai, self.tai(self.ton_a).ton_thuc_te), ("TU_CHOI", 49))

    # ---------------- UC29 ----------------
    def test_uc29_tra_cuu_ton_chi_nv_kho_thay_gia_von(self):
        self.giu(self.don("TRA_TRUOC", "CHO_THANH_TOAN", 1), self.a, 20)
        kho_xem, ban_xem = self.k.tra_cuu_ton("A-DEN", self.kho.pk), self.k.tra_cuu_ton("A-DEN", self.ban.pk)
        self.assertEqual(len(kho_xem["dong"]), 2)
        m = kho_xem["dong"][1]   # sắp theo SKU: A-DEN-L rồi A-DEN-M
        self.assertEqual((m["sku"], m["ton_thuc_te"], m["ton_da_giu"], m["ton_kha_dung"], m["gia_von_binh_quan"]), ("A-DEN-M", 50, 20, 30, D("70000.00")))
        self.assertIsNone(ban_xem["dong"][1]["gia_von_binh_quan"])
        self.assertTrue(self.k.tra_cuu_ton("khong-co", self.kho.pk)["khong_tim_thay"])
        self.assertEqual(len(self.k.chi_tiet_ton("A-DEN-M", self.kho.pk)["don_dang_giu"]), 1)
        with self.assertRaises(KhongCoQuyen):
            self.k.tra_cuu_ton("A", self.ke_toan.pk)
