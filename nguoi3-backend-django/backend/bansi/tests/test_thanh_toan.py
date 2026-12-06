"""Kịch bản UC08, UC19, UC21 và TC09, TC10, TC14, TC15, TC30 trên ThanhToanCtrl."""
from datetime import date, timedelta
from decimal import Decimal as D

from django.utils import timezone

from bansi.dieu_khien.thanh_toan import DON, KHOAN, ThanhToanCtrl, tong_thu_don
from bansi.loi import KhongCoQuyen, LoiNghiepVu
from bansi.models import GiaoDichThanhToan, GiuHang, KhoanPhaiThu
from .khung import NenTest


class KichBanThanhToanTest(NenTest):
    def setUp(self):
        super().setUp()
        self.t = ThanhToanCtrl()
        self.ton_a = self.ton(self.a, 100, 20)

    def tai(self, o):
        o.refresh_from_db()
        return o

    def don_cho(self):
        """Đơn trả trước 10.000.000, Chờ thanh toán, giữ 20 áo còn hạn 40 giờ."""
        d = self.don("TRA_TRUOC", "CHO_THANH_TOAN", 10000000)
        self.dong_don(d, self.a, 20); self.giu(d, self.a, 20, timezone.now() + timedelta(hours=40))
        return d

    def tao(self, d):
        return self.t.tao_thanh_toan((DON, d.pk), None, self.khach.pk)

    def khoan(self, tong):
        d = self.don("MUA_CHIU", "HOAN_THANH", tong)
        return KhoanPhaiThu.tao(d, D(tong), timezone.localdate())

    # ---------------- UC08 ----------------
    def test_uc08_tao_thanh_toan_so_tien_la_so_con_phai_thu_va_chi_chu_don(self):
        d = self.don_cho()
        self.thu_thanh_cong(don=d, phuong_thuc="CHUYEN_KHOAN", so_tien=6000000, ma="FT1")
        kq = self.tao(d)
        self.assertEqual(kq["so_tien"], 4000000)   # tổng − đã thu
        self.assertIn(kq["ma_tham_chieu"], kq["url"])
        self.assertEqual(GiaoDichThanhToan.objects.get(ma_tham_chieu=kq["ma_tham_chieu"]).trang_thai, "KHOI_TAO")
        with self.assertRaises(KhongCoQuyen):
            self.t.tao_thanh_toan((DON, d.pk), None, self.khach2.pk)

    def test_tc09_cong_gui_cung_ket_qua_hai_lan_chi_mot_khoan_thu_don_khong_doi_lan_hai(self):
        d = self.don_cho()
        tc = self.tao(d)
        l1 = self.ket_qua_cong(self.t, tc["ma_tham_chieu"], tc["so_tien"], "THANH_CONG")
        self.assertFalse(l1.da_ghi_truoc)
        self.assertEqual(l1.giao_dich.trang_thai, "THANH_CONG")
        self.assertEqual((self.tai(d).trang_thai, d.trang_thai_tt), ("SAN_SANG_XUAT", "DA_THU_DU"))
        self.assertIsNone(GiuHang.objects.get().het_han_luc)   # BR08: bỏ hạn giữ
        so_ls = d.lich_su.count()
        l2 = self.ket_qua_cong(self.t, tc["ma_tham_chieu"], tc["so_tien"], "THANH_CONG")
        self.assertTrue(l2.da_ghi_truoc)
        self.assertEqual(l1.giao_dich.pk, l2.giao_dich.pk)
        self.assertEqual(GiaoDichThanhToan.objects.filter(loai="THU").count(), 1)
        self.assertEqual((self.tai(d).trang_thai, d.lich_su.count()), ("SAN_SANG_XUAT", so_ls))   # trạng thái đơn không đổi lần hai

    def test_uc08_a4_sai_chu_ky_hoac_sai_so_tien_can_doi_soat_khong_ghi_nhan(self):
        d = self.don_cho()
        tc = self.tao(d)
        sai = self.t.xu_ly_ket_qua(tc["ma_tham_chieu"], tc["so_tien"], "THANH_CONG", "chu-ky-gia")
        self.assertEqual(sai.giao_dich.trang_thai, "CAN_DOI_SOAT")
        self.assertEqual((self.tai(d).trang_thai, d.trang_thai_tt), ("CHO_THANH_TOAN", "CHUA_THU"))
        tc2 = self.tao(d)
        self.assertEqual(self.ket_qua_cong(self.t, tc2["ma_tham_chieu"], tc2["so_tien"] + 1, "THANH_CONG").giao_dich.trang_thai, "CAN_DOI_SOAT")
        self.assertEqual(self.tai(d).trang_thai, "CHO_THANH_TOAN")

    def test_uc08_a1_that_bai_don_giu_nguyen_khach_thu_lai(self):
        d = self.don_cho()
        tc = self.tao(d)
        self.assertEqual(self.ket_qua_cong(self.t, tc["ma_tham_chieu"], tc["so_tien"], "THAT_BAI").giao_dich.trang_thai, "THAT_BAI")
        self.assertEqual(self.tai(d).trang_thai, "CHO_THANH_TOAN")
        lai = self.tao(d)
        self.ket_qua_cong(self.t, lai["ma_tham_chieu"], lai["so_tien"], "THANH_CONG")
        self.assertEqual(self.tai(d).trang_thai, "SAN_SANG_XUAT")

    def test_uc08_a2_khong_nhan_ket_qua_cho_xac_minh_doi_soat_tiep_tuc(self):
        d = self.don_cho()
        tc = self.tao(d)
        gd = GiaoDichThanhToan.objects.get(ma_tham_chieu=tc["ma_tham_chieu"]); gd.cap_nhat("CHO_XAC_MINH")
        self.t.doi_soat_giao_dich_cho_xac_minh()   # cổng chưa có kết quả: giữ nguyên
        self.assertEqual(self.tai(gd).trang_thai, "CHO_XAC_MINH")
        self.t.cong.ket_qua[tc["ma_tham_chieu"]] = "THANH_CONG"
        self.t.doi_soat_giao_dich_cho_xac_minh()
        self.assertEqual((self.tai(gd).trang_thai, self.tai(d).trang_thai), ("THANH_CONG", "SAN_SANG_XUAT"))

    def test_uc08_a5_qua_han_giu_ma_thu_du_giu_lai_du_hang(self):
        d = self.don("TRA_TRUOC", "CHO_XU_LY_NGOAI_LE", 10000000, ly_do_ngoai_le="QUA_HAN_GIU", ngay_vao_ngoai_le=timezone.now() - timedelta(hours=10))
        self.dong_don(d, self.a, 20)
        cu = self.giu(d, self.a, 20, timezone.now() - timedelta(hours=1)); cu.giai_phong()   # bản ghi lịch sử do tác vụ định kỳ giải phóng
        self.ton_a.ton_da_giu = 0; self.ton_a.save()
        tc = self.tao(d)
        self.ket_qua_cong(self.t, tc["ma_tham_chieu"], tc["so_tien"], "THANH_CONG")
        self.assertEqual(self.tai(d).trang_thai, "SAN_SANG_XUAT")
        self.assertEqual(self.tai(self.ton_a).ton_da_giu, 20)
        self.assertEqual(self.tai(cu).trang_thai, "DA_GIAI_PHONG")   # không kích hoạt lại bản ghi lịch sử
        hien = GiuHang.objects.get(trang_thai="DANG_GIU")
        self.assertIsNone(hien.het_han_luc)
        self.assertIsNone(d.ngay_vao_ngoai_le)

    def test_uc08_a5_qua_han_giu_ma_thu_du_thieu_hang_o_lai_ngoai_le(self):
        d = self.don("TRA_TRUOC", "CHO_XU_LY_NGOAI_LE", 10000000, ly_do_ngoai_le="QUA_HAN_GIU")
        self.dong_don(d, self.a, 90)   # tồn khả dụng chỉ 80
        tc = self.tao(d)
        self.ket_qua_cong(self.t, tc["ma_tham_chieu"], tc["so_tien"], "THANH_CONG")
        self.assertEqual((self.tai(d).trang_thai, d.ly_do_ngoai_le, d.trang_thai_tt), ("CHO_XU_LY_NGOAI_LE", "DA_TT_THIEU_HANG", "DA_THU_DU"))   # tiền vẫn được ghi
        self.assertEqual(self.tai(self.ton_a).ton_da_giu, 20)   # không giữ dở
        self.assertFalse(GiuHang.objects.exists())

    def test_uc08_a6_don_da_huy_ghi_thu_nhung_khong_khoi_phuc_don_tien_cho_hoan(self):
        d = self.don("TRA_TRUOC", "CHO_THANH_TOAN", 10000000)
        tc = self.tao(d)
        d.chuyen_trang_thai("DA_HUY", "KH hủy")   # hủy trước khi kết quả về
        kq = self.ket_qua_cong(self.t, tc["ma_tham_chieu"], tc["so_tien"], "THANH_CONG")
        self.assertTrue(kq.tien_cho_hoan)
        self.assertEqual((kq.giao_dich.trang_thai, self.tai(d).trang_thai), ("THANH_CONG", "DA_HUY"))
        self.assertEqual(self.t.danh_sach_tien_cho_hoan(self.ke_toan.pk), [d])

    def test_uc08_khoan_phai_thu_tra_no_mot_phan_roi_tat_toan(self):
        k = self.khoan(3000000)
        with self.assertRaises(LoiNghiepVu):
            self.t.tao_thanh_toan((KHOAN, k.pk), 3000001, self.khach.pk)
        t1 = self.t.tao_thanh_toan((KHOAN, k.pk), 1000000, self.khach.pk)
        self.ket_qua_cong(self.t, t1["ma_tham_chieu"], t1["so_tien"], "THANH_CONG")
        self.assertEqual(self.tai(k).so_du, 2000000)
        t2 = self.t.tao_thanh_toan((KHOAN, k.pk), 2000000, self.khach.pk)
        self.ket_qua_cong(self.t, t2["ma_tham_chieu"], t2["so_tien"], "THANH_CONG")
        self.assertEqual((self.tai(k).so_du, k.trang_thai), (0, "TAT_TOAN"))

    # ---------------- UC19 ----------------
    def ghi(self, doi_tuong, so_tien, ma, pt="CHUYEN_KHOAN", chung_tu="ct.pdf", ke_toan=None):
        return self.t.ghi_thu(doi_tuong, D(so_tien), pt, date.today(), ma, chung_tu, (ke_toan or self.ke_toan).pk)

    def test_tc10_khach_chuyen_6_trieu_cho_don_10_trieu_thu_mot_phan_chua_xuat_kho(self):
        d = self.don_cho()
        kq = self.ghi((DON, d.pk), 6000000, "FT-001", chung_tu="sao-ke.pdf")
        self.assertEqual((self.tai(d).trang_thai_tt, d.trang_thai), ("THU_MOT_PHAN", "CHO_THANH_TOAN"))   # chưa được xuất kho
        self.assertIsNotNone(GiuHang.objects.get().het_han_luc)   # vẫn còn hạn giữ
        self.assertEqual(d.tong_thanh_toan - tong_thu_don(d.pk), 4000000)
        self.assertIn("4000000", kq.thong_bao)
        self.assertEqual(kq.giao_dich.nguoi_xac_nhan_id, self.ke_toan.pk)
        self.ghi((DON, d.pk), 4000000, "PT-002", pt="TIEN_MAT", chung_tu="phieu-thu.pdf")
        self.assertEqual((self.tai(d).trang_thai_tt, d.trang_thai), ("DA_THU_DU", "SAN_SANG_XUAT"))   # bổ sung đến đủ thì sẵn sàng xuất

    def test_tc14_ghi_thu_2_trieu_cho_khoan_con_1_trieu_bi_chan_so_du_khong_am(self):
        k = self.khoan(1000000)
        with self.assertRaises(LoiNghiepVu):
            self.ghi((KHOAN, k.pk), 2000000, "FT-9")
        self.assertEqual(self.tai(k).so_du, 1000000)
        self.assertFalse(GiaoDichThanhToan.objects.exists())

    def test_uc19_a1_a2_trung_ma_tham_chieu_thieu_chung_tu_so_tien_khong_hop_le(self):
        d = self.don_cho()
        dt = (DON, d.pk)
        l1, l2 = self.ghi(dt, 1000000, "FT-777"), self.ghi(dt, 1000000, "FT-777")
        self.assertTrue(l2.da_ghi_truoc)
        self.assertEqual(l1.giao_dich.pk, l2.giao_dich.pk)
        self.assertEqual(GiaoDichThanhToan.objects.count(), 1)
        for kw in [dict(so_tien=1000, ma="FT-1", chung_tu=""), dict(so_tien=0, ma="FT-2"), dict(so_tien=1000, ma=" "), dict(so_tien=9000001, ma="FT-3")]:   # cuối: vượt số còn phải thu
            with self.assertRaises(LoiNghiepVu):
                self.ghi(dt, **kw)
        with self.assertRaises(KhongCoQuyen):
            self.ghi(dt, 1000, "FT-4", ke_toan=self.ban)
        self.assertEqual(GiaoDichThanhToan.objects.count(), 1)

    def test_uc19_a4_don_da_huy_ghi_duoc_so_tien_thuc_nhan_khong_bi_chan(self):
        d = self.don("TRA_TRUOC", "DA_HUY", 5000000)
        kq = self.ghi((DON, d.pk), 7000000, "FT-8")
        self.assertTrue(kq.tien_cho_hoan)
        self.assertEqual(self.tai(d).trang_thai, "DA_HUY")
        self.assertFalse(GiuHang.objects.exists())

    # ---------------- UC21 ----------------
    def don_huy_da_thu_1_trieu(self, tt=None):
        d = self.don("TRA_TRUOC", "DA_HUY", 1000000)
        d.trang_thai_tt = tt or "DA_THU_DU"; d.save()
        return d, self.thu_thanh_cong(don=d, ma="ONL-GOC")

    def test_uc21_a1_nguoi_duyet_khac_nguoi_lap_va_khong_vuot_tong_da_thu(self):
        d, _ = self.don_huy_da_thu_1_trieu()
        dn = self.de_nghi(d, 1000000, "CHO_DUYET", self.ke_toan)   # người lập là chính kế toán 1
        with self.assertRaises(LoiNghiepVu):
            self.t.duyet_hoan_tien(dn.pk, self.ke_toan.pk)
        with self.assertRaises(KhongCoQuyen):
            self.t.duyet_hoan_tien(dn.pk, self.ban.pk)
        qua = self.de_nghi(d, 1, "CHO_DUYET", self.ban)   # tổng nghĩa vụ 1.000.001 > 1.000.000
        with self.assertRaises(LoiNghiepVu):
            self.t.duyet_hoan_tien(qua.pk, self.ke_toan2.pk)
        self.assertEqual(self.tai(qua).trang_thai, "CHO_DUYET")
        qua.trang_thai = "TU_CHOI"; qua.save()
        dn.nguoi_lap = self.ban; dn.save()
        self.assertEqual(self.t.duyet_hoan_tien(dn.pk, self.ke_toan2.pk).trang_thai, "DA_DUYET")
        self.assertEqual(self.tai(dn).nguoi_duyet_id, self.ke_toan2.pk)

    def test_uc21_hoan_online_thanh_cong_da_hoan_don_da_hoan_tien(self):
        d, thu = self.don_huy_da_thu_1_trieu()
        dn = self.de_nghi(d, 1000000, "DA_DUYET", self.ban)
        kq = self.t.thuc_hien_hoan(dn.pk, self.ke_toan.pk)
        self.assertTrue(kq.da_hoan_du)
        self.assertEqual((self.tai(dn).trang_thai, self.tai(d).trang_thai_tt), ("DA_HOAN", "DA_HOAN"))
        hoan = kq.giao_dich_moi[0]
        self.assertEqual((hoan.loai, hoan.don_hang_id, hoan.giao_dich_goc.ma_tham_chieu), ("HOAN", None, "ONL-GOC"))   # HOAN chỉ gắn đề nghị
        self.assertEqual(self.t.thuc_hien_hoan(dn.pk, self.ke_toan.pk).de_nghi.trang_thai, "DA_HOAN")   # gọi lại không hoàn lần hai
        self.assertEqual(GiaoDichThanhToan.objects.filter(loai="HOAN").count(), 1)

    def test_tc15_hoan_qua_cong_khong_nhan_ket_qua_cho_xac_minh_khong_cho_hoan_lai_den_khi_doi_soat(self):
        d, _ = self.don_huy_da_thu_1_trieu()
        dn = self.de_nghi(d, 600000, "DA_DUYET", self.ban)
        self.t.cong.hoan_mac_dinh = "KHONG_PHAN_HOI"
        hoan = self.t.thuc_hien_hoan(dn.pk, self.ke_toan.pk).giao_dich_moi[0]
        self.assertEqual((hoan.trang_thai, self.tai(dn).trang_thai), ("CHO_XAC_MINH", "DA_DUYET"))
        with self.assertRaises(LoiNghiepVu):   # không cho hoàn lại
            self.t.thuc_hien_hoan(dn.pk, self.ke_toan.pk)
        self.assertEqual(GiaoDichThanhToan.objects.filter(loai="HOAN").count(), 1)
        self.t.doi_soat_giao_dich_cho_xac_minh()   # cổng vẫn không phản hồi: giữ nguyên
        self.assertEqual(self.tai(hoan).trang_thai, "CHO_XAC_MINH")
        self.t.cong.doi_soat_hoan[hoan.ma_tham_chieu] = "TU_CHOI"   # cổng xác nhận chưa hoàn
        self.t.doi_soat_giao_dich_cho_xac_minh()
        self.assertEqual(self.tai(hoan).trang_thai, "THAT_BAI")
        self.t.cong.hoan_mac_dinh = "THANH_CONG"
        self.assertTrue(self.t.thuc_hien_hoan(dn.pk, self.ke_toan.pk).da_hoan_du)   # được thử lại, phần còn lại là toàn bộ 600.000

    def test_uc21_a2_cong_tu_choi_hoan_de_nghi_giu_da_duyet(self):
        d, _ = self.don_huy_da_thu_1_trieu()
        dn = self.de_nghi(d, 1000000, "DA_DUYET", self.ban)
        self.t.cong.hoan_mac_dinh = "TU_CHOI"
        kq = self.t.thuc_hien_hoan(dn.pk, self.ke_toan.pk)
        self.assertFalse(kq.da_hoan_du)
        self.assertEqual((kq.giao_dich_moi[0].trang_thai, self.tai(dn).trang_thai), ("THAT_BAI", "DA_DUYET"))

    def test_uc21_thu_goc_chuyen_khoan_can_ke_toan_nhap_ma_tham_chieu_va_chung_tu(self):
        d = self.don("TRA_TRUOC", "DA_HUY", 500000)
        thu = self.thu_thanh_cong(don=d, phuong_thuc="CHUYEN_KHOAN", so_tien=500000, ma="FT-GOC")
        dn = self.de_nghi(d, 500000, "DA_DUYET", self.ban)
        with self.assertRaises(LoiNghiepVu):
            self.t.thuc_hien_hoan(dn.pk, self.ke_toan.pk)
        kq = self.t.thuc_hien_hoan(dn.pk, self.ke_toan.pk, {thu.pk: ("FT-HOAN", "uy-nhiem-chi.pdf")})
        self.assertTrue(kq.da_hoan_du)
        self.assertEqual((kq.giao_dich_moi[0].ma_tham_chieu, kq.giao_dich_moi[0].phuong_thuc), ("FT-HOAN", "CHUYEN_KHOAN"))

    def test_tc30_nghia_vu_ab_bang_tong_da_thu_khong_cong_lai_hoan_cua_a_phan_a_con_toi_da_200k(self):
        d, thu = self.don_huy_da_thu_1_trieu()
        a = self.de_nghi(d, 600000, "DA_DUYET", self.ban)
        GiaoDichThanhToan.objects.create(ma_tham_chieu="HOAN-A1", loai="HOAN", phuong_thuc="ONLINE", so_tien=400000, trang_thai="THANH_CONG", de_nghi_hoan_tien=a, giao_dich_goc=thu)   # A đã hoàn 400.000
        b = self.de_nghi(d, 400000, "CHO_DUYET", self.ban)
        self.assertEqual(self.t.duyet_hoan_tien(b.pk, self.ke_toan.pk).trang_thai, "DA_DUYET")   # A + B = 1.000.000, không cộng 400.000 HOAN
        kq = self.t.thuc_hien_hoan(a.pk, self.ke_toan.pk)   # A còn thực hiện tối đa 200.000
        self.assertEqual([g.so_tien for g in kq.giao_dich_moi], [200000])
        self.assertTrue(kq.da_hoan_du)
        self.assertEqual(self.tai(a).trang_thai, "DA_HOAN")
        kq_b = self.t.thuc_hien_hoan(b.pk, self.ke_toan.pk)   # THU gốc còn đúng 400.000 cho B
        self.assertEqual(kq_b.giao_dich_moi[0].so_tien, 400000)
        self.assertEqual(self.tai(d).trang_thai_tt, "DA_HOAN")

    def test_uc21_a5_tu_choi_chi_khi_cho_duyet(self):
        d, _ = self.don_huy_da_thu_1_trieu()
        dn = self.de_nghi(d, 300000, "CHO_DUYET", self.ban)
        with self.assertRaises(LoiNghiepVu):
            self.t.tu_choi_hoan_tien(dn.pk, self.ke_toan.pk, " ")
        self.assertEqual(self.t.tu_choi_hoan_tien(dn.pk, self.ke_toan.pk, "sai số tiền").trang_thai, "TU_CHOI")
        with self.assertRaises(LoiNghiepVu):
            self.t.tu_choi_hoan_tien(dn.pk, self.ke_toan.pk, "lần hai")
        da_duyet = self.de_nghi(d, 300000, "DA_DUYET", self.ban)
        with self.assertRaises(LoiNghiepVu):
            self.t.tu_choi_hoan_tien(da_duyet.pk, self.ke_toan.pk, "đã duyệt")

    def test_hinh315_ke_toan_quyet_dinh_giao_dich_can_doi_soat(self):
        d = self.don_cho()
        tc = self.tao(d)
        self.t.xu_ly_ket_qua(tc["ma_tham_chieu"], tc["so_tien"], "THANH_CONG", "sai")
        gd = GiaoDichThanhToan.objects.get(ma_tham_chieu=tc["ma_tham_chieu"])
        self.assertEqual(gd.trang_thai, "CAN_DOI_SOAT")
        self.t.quyet_dinh_doi_soat(gd.pk, True, self.ke_toan.pk)
        self.assertEqual((self.tai(gd).trang_thai, self.tai(d).trang_thai), ("THANH_CONG", "SAN_SANG_XUAT"))
