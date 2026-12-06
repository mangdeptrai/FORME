"""Dữ liệu mẫu dùng chung cho các test của Người 3."""
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from bansi.dieu_khien.kho import LuotDem
from bansi.models import (BienThe, ChiTietDonHang, DeNghiHoanTien, DonHang, GiaoDichThanhToan, GiuHang, KhachHang, NhanVien, SanPham, TonKho)
from bansi.tich_hop.chu_ky import ky
from bansi.tich_hop.cong_thanh_toan import cong
from bansi.tich_hop.van_chuyen import van_chuyen
from django.conf import settings

D = Decimal


class NenTest(TestCase):
    def setUp(self):
        LuotDem.dat_lai(); cong.dat_lai(); van_chuyen.dat_lai()
        self.kho, self.ban, self.ke_toan, self.ke_toan2 = (self.nv(v, t) for v, t in [("KHO", "kho1"), ("BAN_HANG", "ban1"), ("KE_TOAN", "kt1"), ("KE_TOAN", "kt2")])
        self.khach = KhachHang.objects.create(username="kh1", ten_cua_hang="Cửa hàng B")
        self.khach2 = KhachHang.objects.create(username="kh2", ten_cua_hang="Cửa hàng C")
        self.a, self.b = self.bien_the("A-DEN-M"), self.bien_the("A-DEN-L")

    @staticmethod
    def nv(vai_tro, ten):
        return NhanVien.objects.create(username=ten, vai_tro=vai_tro)

    @staticmethod
    def bien_the(sku):
        sp = SanPham.objects.create(ma_san_pham="SP-" + sku, ten_san_pham="Áo " + sku)
        return BienThe.objects.create(san_pham=sp, sku=sku, mau_sac="Đen", kich_thuoc="M")

    @staticmethod
    def ton(bt, thuc_te, giu, gia="70000.00"):
        return TonKho.objects.create(bien_the=bt, ton_thuc_te=thuc_te, ton_da_giu=giu, gia_von_binh_quan=D(gia))

    _dem = 0

    def don(self, ht, tt, tong, khach=None, **kw):
        NenTest._dem += 1
        return DonHang.objects.create(ma_don=f"DH-{NenTest._dem}", khach_hang=khach or self.khach, hinh_thuc_tt=ht, trang_thai=tt,
                                      trang_thai_tt="CHUA_THU" if ht == "TRA_TRUOC" else None, tien_hang=tong, tong_thanh_toan=tong, so_ngay_no=30,
                                      dia_chi_nhan="Hà Nội", ten_nguoi_nhan="Nguyễn Văn A", sdt_nhan="0900000000", **kw)

    @staticmethod
    def dong_don(don, bt, sl):
        return ChiTietDonHang.objects.create(don_hang=don, bien_the=bt, so_luong=sl, don_gia_si=100000, thanh_tien=100000 * sl)

    @staticmethod
    def giu(don, bt, sl, het=None):
        return GiuHang.objects.create(don_hang=don, bien_the=bt, so_luong=sl, het_han_luc=het)

    def don_san_sang(self):
        """Đơn Sẵn sàng xuất kho: A×20, B×30, giữ đủ."""
        d = self.don("TRA_TRUOC", "SAN_SANG_XUAT", 5000000)
        self.dong_don(d, self.a, 20); self.dong_don(d, self.b, 30); self.giu(d, self.a, 20); self.giu(d, self.b, 30)
        return d

    @staticmethod
    def thu_thanh_cong(don=None, khoan=None, phuong_thuc="ONLINE", so_tien=1000000, ma="GOC"):
        return GiaoDichThanhToan.objects.create(ma_tham_chieu=ma, loai="THU", phuong_thuc=phuong_thuc, so_tien=so_tien, trang_thai="THANH_CONG", don_hang=don, khoan_phai_thu=khoan)

    @staticmethod
    def de_nghi(don, so_tien, trang_thai, nguoi_lap):
        return DeNghiHoanTien.objects.create(don_hang=don, nguon_phat_sinh="HUY_DON", so_tien=so_tien, trang_thai=trang_thai, nguoi_lap=nguoi_lap)

    @staticmethod
    def ket_qua_cong(ctrl, ma, so_tien, ket_qua):
        return ctrl.xu_ly_ket_qua(ma, D(so_tien), ket_qua, ky(settings.BANSI_KHOA_CONG, ma, str(int(so_tien)), ket_qua))
