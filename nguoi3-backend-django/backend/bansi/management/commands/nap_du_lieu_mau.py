"""Nạp dữ liệu mẫu để chạy thử với giao diện Người 4, 5.
Khách hàng, sản phẩm, tồn kho và các đơn lấy từ file du_lieu_mo_phong_TV1 (ánh xạ sang lược đồ RPN3 của Người 3); thêm vài đơn ở các trạng thái
để mỗi màn hình (Giao hàng, Nhập kho, Xuất kho, Nhận hàng trả/hoàn, Kiểm kê, Tra cứu tồn, Ghi nhận thanh toán, Hoàn tiền) có dữ liệu.
Giá vốn không có trong file TV1 nên đặt bằng 60% đơn giá bậc đầu (chỉ để minh họa)."""
from datetime import timedelta
from decimal import Decimal as D

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from bansi.dieu_khien.chung import ma_moi
from bansi.models import (BienThe, ButToanGhiNhan, ChiTietDonHang, ChiTietKiemKe, ChiTietPhieuNhap, DeNghiHoanTien, DonHang, GiaoDichThanhToan, GiuHang,
                          KhachHang, KhoanPhaiThu, NhanVien, PhieuKiemKe, PhieuNhap, PhieuXuat, SanPham, TonKho, VanDon)

MAT_KHAU = "123456"
NHAN_VIEN = [("BAN_HANG", "ban1", "Nguyễn Thị Bán"), ("KHO", "kho1", "Lê Văn Kiên"), ("KE_TOAN", "kt1", "Phạm Thị Mai"), ("KE_TOAN", "kt2", "Trần Văn Duyệt")]
# (Customer_ID, Agency_Name, Contact_Name, Address)
KHACH = [("CUS001", "Đại lý An Phát", "Nguyễn Văn An", "25 Nguyễn Trãi, Thanh Xuân, Hà Nội"), ("CUS002", "Shop Thời trang Linh Chi", "Trần Linh Chi", "18 Cầu Giấy, Cầu Giấy, Hà Nội"),
         ("CUS003", "Cửa hàng Hòa Bình", "Lê Minh Hòa", "72 Trần Hưng Đạo, Ninh Bình"), ("CUS004", "Đại lý Minh Khang", "Phạm Minh Khang", "120 Hồ Tùng Mậu, Nam Từ Liêm, Hà Nội"),
         ("CUS005", "Đại lý Tạm khóa", "Vũ Thị Mai", "15 Láng Hạ, Đống Đa, Hà Nội")]
# (SKU, tên sản phẩm, đơn giá bậc đầu, tồn, trạng thái)
SAN_PHAM = [("AT-TRANG-M", "Áo thun cotton nam - Trắng - Size M", 120000, 500, "DANG_BAN"), ("AT-DEN-L", "Áo thun cotton nam - Đen - Size L", 120000, 450, "DANG_BAN"),
            ("SM-XANH-L", "Sơ mi công sở - Xanh nhạt - Size L", 180000, 250, "DANG_BAN"), ("QJ-XANH-30", "Quần jeans nam - Xanh - Size 30", 260000, 180, "DANG_BAN"),
            ("QD-DEN-M", "Quần đùi thể thao - Đen - Size M", 150000, 300, "DANG_BAN"), ("VAY-BE-M", "Váy công sở - Màu be - Size M", 220000, 120, "DANG_BAN"),
            ("AK-KAKI-L", "Áo khoác kaki - Nâu - Size L", 320000, 9, "DANG_BAN"), ("TAT-DEN-FREE", "Tất cổ ngắn - Đen - Freesize", 30000, 0, "DANG_BAN"),
            ("AT-HONG-S", "Áo thun nữ - Hồng - Size S", 115000, 80, "NGUNG_BAN")]


class Command(BaseCommand):
    help = "Nạp dữ liệu mẫu (tài khoản, sản phẩm, tồn kho, đơn ở nhiều trạng thái). Mật khẩu mọi tài khoản: " + MAT_KHAU

    def add_arguments(self, parser):
        parser.add_argument("--xoa", action="store_true", help="Xóa toàn bộ dữ liệu hiện có rồi nạp lại")

    def handle(self, *a, **o):
        if o["xoa"]:
            call_command("flush", interactive=False, verbosity=0)
        if NhanVien.objects.exists():
            raise CommandError("Đã có dữ liệu. Chạy lại với --xoa để xóa và nạp lại.")
        with transaction.atomic():
            self.nap()
        self.stdout.write(self.style.SUCCESS("Đã nạp dữ liệu mẫu. Đăng nhập: " + ", ".join(t for _, t, _ in NHAN_VIEN) + ", cus001..cus005; mật khẩu " + MAT_KHAU))

    # ------------------------------------------------------------------
    def nap(self):
        self.nv = {}
        for vt, ten, ho in NHAN_VIEN:
            n = NhanVien(username=ten, ho_ten=ho, vai_tro=vt, ma_nhan_vien=ten.upper()); n.set_password(MAT_KHAU); n.save()
            self.nv[ten] = n
        self.kh = {}
        for ma, ten, lh, dc in KHACH:
            k = KhachHang(username=ma.lower(), ho_ten=lh, ma_khach_hang=ma, ten_cua_hang=ten, dia_chi=dc); k.set_password(MAT_KHAU); k.save()
            self.kh[ma] = k
        self.bt, self.ton = {}, {}
        for sku, ten, gia, ton, tt in SAN_PHAM:
            ten_sp, mau, size = ten.split(" - ")
            sp = SanPham.objects.create(ma_san_pham=sku, ten_san_pham=ten_sp)
            self.bt[sku] = BienThe.objects.create(san_pham=sp, sku=sku, mau_sac=mau, kich_thuoc=size.replace("Size ", ""), trang_thai=tt)
            self.ton[sku] = TonKho.objects.create(bien_the=self.bt[sku], ton_thuc_te=ton, gia_von_binh_quan=D(gia * 6 // 10))
        self.gia = {sku: gia for sku, _, gia, _, _ in SAN_PHAM}
        hom, ban, kho, kt = timezone.localdate(), self.nv["ban1"], self.nv["kho1"], self.nv["kt1"]

        # --- Các đơn lấy từ file TV1 ---
        d1 = self.don("ORD202607001", "CUS001", "MUA_CHIU", "HOAN_THANH", 7200000, 720000, [("AT-TRANG-M", 30, 120000), ("SM-XANH-L", 20, 180000)], "2026-07-01", 30)
        self.da_giao(d1, tat_toan=True)
        d2 = self.don("ORD202607002", "CUS002", "MUA_CHIU", "HOAN_THANH", 11100000, 555000, [("AT-DEN-L", 60, 110000), ("QD-DEN-M", 30, 150000)], "2026-07-10", 15)
        self.da_giao(d2, tat_toan=True)
        d3 = self.don("ORD202608001", "CUS003", "MUA_CHIU", "HOAN_THANH", 8500000, 0, [("QJ-XANH-30", 20, 260000), ("VAY-BE-M", 15, 220000)], "2026-08-05", 15)
        self.da_giao(d3, tat_toan=False, han="2026-08-20", trang_thai_khoan="QUA_HAN")           # INV003: quá hạn
        d4 = self.don("ORD202608003", "CUS001", "MUA_CHIU", "HOAN_THANH", 1200000, 120000, [("AT-TRANG-M", 10, 120000)], "2026-08-25", 30)
        self.da_giao(d4, tat_toan=False, han=str(hom + timedelta(days=20)))                       # INV004: còn nợ, chưa đến hạn (tính theo ngày chạy)
        d5 = self.don("ORD202608002", "CUS001", "TRA_TRUOC", "DANG_CHUAN_BI", 3200000, 320000, [("AK-KAKI-L", 10, 320000)], "2026-08-20", 0)
        self.thu(d5, 2880000, "CHUYEN_KHOAN", "FT-TV1-5"); self.giu_hang(d5, ["AK-KAKI-L"], 9)  # đặt 10, tồn chỉ 9: xuất kho sẽ báo thiếu (UC16 A1)
        d6 = self.don("ORD202609001", "CUS004", "TRA_TRUOC", "CHO_THANH_TOAN", 2400000, 120000, [("AT-TRANG-M", 20, 120000)], "2026-09-01", 0)
        self.giu_hang(d6, ["AT-TRANG-M"], het=timezone.now() + timedelta(hours=40))
        d7 = self.don("ORD202609002", "CUS002", "TRA_TRUOC", "CHO_THANH_TOAN", 4200000, 210000, [("AT-DEN-L", 20, 120000), ("SM-XANH-L", 10, 180000)], "2026-09-02", 0)
        self.giu_hang(d7, ["AT-DEN-L", "SM-XANH-L"], het=timezone.now() + timedelta(hours=30))

        # --- Đơn thêm cho các màn của Người 3 ---
        d8 = self.don("DH-XK-001", "CUS001", "TRA_TRUOC", "SAN_SANG_XUAT", 7800000, 0, [("AT-TRANG-M", 40, 120000), ("QJ-XANH-30", 10, 300000)], "2026-12-01", 0)
        self.thu(d8, 7800000, "CHUYEN_KHOAN", "FT-XK-001"); self.giu_hang(d8, ["AT-TRANG-M", "QJ-XANH-30"])
        d9 = self.don("DH-GH-001", "CUS002", "TRA_TRUOC", "DA_XUAT", 2400000, 0, [("QD-DEN-M", 16, 150000)], "2026-12-02", 0)
        self.thu(d9, 2400000, "CHUYEN_KHOAN", "FT-GH-001"); self.phieu_xuat(d9)
        d10 = self.don("DH-GH-002", "CUS003", "TRA_TRUOC", "DA_XUAT", 1800000, 0, [("SM-XANH-L", 10, 180000)], "2026-12-02", 0)
        self.thu(d10, 1800000, "TIEN_MAT", "PT-GH-002"); self.phieu_xuat(d10); self.van_don(d10, "DA_TAO", "VC-DEMO-02")
        d11 = self.don("DH-GH-003", "CUS001", "MUA_CHIU", "DANG_GIAO", 3000000, 0, [("VAY-BE-M", 10, 220000), ("QD-DEN-M", 5, 160000)], "2026-12-03", 30)
        self.phieu_xuat(d11); self.van_don(d11, "DA_BAN_GIAO", "VC-DEMO-03")
        d12 = self.don("DH-HUY-001", "CUS004", "TRA_TRUOC", "DA_HUY", 1500000, 0, [("AT-DEN-L", 10, 150000)], "2026-12-01", 0)
        self.thu(d12, 1500000, "CHUYEN_KHOAN", "FT-HUY-001")                                       # tiền chờ hoàn
        DeNghiHoanTien.objects.create(don_hang=d12, nguon_phat_sinh="HUY_DON", so_tien=1500000, trang_thai="CHO_DUYET", nguoi_lap=ban)
        d13 = self.don("DH-GTB-001", "CUS002", "TRA_TRUOC", "GIAO_THAT_BAI", 1400000, 0, [("AT-TRANG-M", 10, 140000)], "2026-12-01", 0)
        self.thu(d13, 1400000, "CHUYEN_KHOAN", "FT-GTB-001"); px = self.phieu_xuat(d13); self.van_don(d13, "HOAN_HANG", "VC-DEMO-13")
        lenh = PhieuNhap.objects.create(ma_phieu=ma_moi("PN"), loai="HOAN_NHAP", nhan_vien=kho, phieu_xuat_goc=px)   # UC17: lệnh nhận hàng hoàn
        for c in px.chi_tiet.all():
            ChiTietPhieuNhap.objects.create(phieu_nhap=lenh, bien_the=c.bien_the, so_luong=c.so_luong, gia_von_don_vi=c.gia_von_don_vi, gia_von_binh_quan_sau=c.gia_von_don_vi)

        # --- Nhập kho, kiểm kê ---
        for loai_xn, sku, sl in [("NHAP", "AT-TRANG-M", 100), ("DA_XAC_NHAN", "AT-DEN-L", 150)]:
            p = PhieuNhap.objects.create(ma_phieu=ma_moi("PN"), loai="THANH_PHAM", nhan_vien=kho, trang_thai=loai_xn, ngay_xac_nhan=timezone.now() if loai_xn == "DA_XAC_NHAN" else None)
            g = D(self.gia[sku] * 6 // 10)
            ChiTietPhieuNhap.objects.create(phieu_nhap=p, bien_the=self.bt[sku], so_luong=sl, gia_von_don_vi=g, gia_von_binh_quan_sau=g)
        PhieuKiemKe.objects.create(ma_phieu=ma_moi("KK"), nguoi_lap=kho)
        kk = PhieuKiemKe.objects.create(ma_phieu=ma_moi("KK"), nguoi_lap=kho, trang_thai="CHO_DUYET")
        t = self.ton["AT-DEN-L"]
        ChiTietKiemKe.objects.create(phieu_kiem_ke=kk, bien_the=self.bt["AT-DEN-L"], ton_so_sach=t.ton_thuc_te, ton_thuc_dem=t.ton_thuc_te - 5)
        for t in self.ton.values():
            t.luu()

    # ------------------------------------------------------------------
    def don(self, ma, khach, ht, tt, total, giam, dong, ngay, so_ngay_no):
        k = self.kh[khach]
        d = DonHang.objects.create(ma_don=ma, khach_hang=k, hinh_thuc_tt=ht, trang_thai=tt, trang_thai_tt="CHUA_THU" if ht == "TRA_TRUOC" else None, ten_nguoi_nhan=k.ho_ten,
                                   sdt_nhan="0900000000", dia_chi_nhan=k.dia_chi, tien_hang=total, tien_chiet_khau=giam, tong_thanh_toan=total - giam, so_ngay_no=so_ngay_no,
                                   created_at=timezone.make_aware(timezone.datetime.fromisoformat(ngay)))
        for sku, sl, gia in dong:
            ChiTietDonHang.objects.create(don_hang=d, bien_the=self.bt[sku], so_luong=sl, don_gia_si=gia, thanh_tien=sl * gia)
        return d

    def thu(self, don, so_tien, pt, ma):
        GiaoDichThanhToan.objects.create(ma_tham_chieu=ma, loai="THU", phuong_thuc=pt, so_tien=so_tien, trang_thai="THANH_CONG", don_hang=don, chung_tu="chung-tu-mau.pdf", nguoi_xac_nhan=self.nv["kt1"])
        don.trang_thai_tt = "DA_THU_DU" if so_tien >= don.tong_thanh_toan else "THU_MOT_PHAN"; don.save()

    def giu_hang(self, don, skus, so_luong=None, het=None):
        for c in don.chi_tiet.filter(bien_the__sku__in=skus):
            sl = so_luong or c.so_luong
            self.ton[c.bien_the.sku].giu(sl)
            GiuHang.objects.create(don_hang=don, bien_the=c.bien_the, so_luong=sl, het_han_luc=het)
        if het:
            don.han_giu_hang = het; don.save()

    def phieu_xuat(self, don):
        px = PhieuXuat.objects.create(ma_phieu=ma_moi("PX"), loai="BAN_HANG", don_hang=don, nhan_vien=self.nv["kho1"])
        for c in don.chi_tiet.all():
            px.them_dong(c.bien_the, c.so_luong, self.ton[c.bien_the.sku].gia_von_binh_quan)
        px.xac_nhan()
        return px

    def van_don(self, don, trang_thai, ma):
        VanDon.objects.create(ma_van_don=ma, don_hang=don, don_vi_van_chuyen="GIAO-HANG-GIA-LAP", trang_thai=trang_thai)

    def da_giao(self, don, tat_toan, han=None, trang_thai_khoan="CHUA_DEN_HAN"):
        """Đơn mua chịu đã giao thành công: phiếu xuất, vận đơn, bút toán, khoản phải thu."""
        px = self.phieu_xuat(don)
        self.van_don(don, "THANH_CONG", "VC-" + don.ma_don[-6:])
        ngay = don.created_at.date()
        ButToanGhiNhan.objects.create(don_hang=don, loai="BAN_HANG", ngay_ghi_nhan=ngay, doanh_thu=don.tien_hang, chiet_khau=don.tien_chiet_khau, gia_von=px.tong_gia_von)
        k = KhoanPhaiThu.tao(don, don.tong_thanh_toan, ngay)
        if han:
            k.ngay_den_han = timezone.datetime.fromisoformat(han).date()
        k.trang_thai = "TAT_TOAN" if tat_toan else trang_thai_khoan
        if tat_toan:
            GiaoDichThanhToan.objects.create(ma_tham_chieu="INV-" + don.ma_don[-6:], loai="THU", phuong_thuc="CHUYEN_KHOAN", so_tien=don.tong_thanh_toan, trang_thai="THANH_CONG",
                                             khoan_phai_thu=k, chung_tu="chung-tu-mau.pdf", nguoi_xac_nhan=self.nv["kt1"])
            k.so_du = 0
        k.save()
