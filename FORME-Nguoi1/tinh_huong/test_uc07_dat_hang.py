"""Lát 2.3–2.4: UC07 (Hình 3.3). TC01, TC02, TC03, TC04, TC05, TC08 – kết quả mong đợi chép Bảng PL.1."""
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from m1_tai_khoan.models import KhachHang
from m2_san_pham_gia_si.models import BacGiaSi, BienThe, ChinhSachHang, DanhMuc, HangKhachHang, SanPham
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl, LoiHanMuc, LoiMOQ, LoiThieuTon, LoiTongThayDoi
from m3_ban_hang.models import DonHang, GiuHang, LichSuTrangThaiDon
from m4_kho_giao_hang.models import TonKho
from m5_tai_chinh_cong_no.models import KhoanPhaiThu
from .ho_tro_nguoi2 import bt, nap_mau, nguoi, tao_khach


class UC07Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        nap_mau()

    def setUp(self):
        self.b = nguoi('cuahangb')
        self.khach = KhachHang.objects.get(pk=self.b.pk)
        self.gio = BanHangCtrl(self.b)
        self.ctrl = DatHangCtrl(self.b)

    def nhap(self, hinh_thuc='MUA_CHIU'):
        return self.ctrl.lapDonNhap(self.khach.pk, self.khach.layThongTinNhanHang(), hinh_thuc)

    def test_tc01_49_ao_a_bao_thieu_1(self):
        # TC01: "Không tạo đơn; báo sản phẩm A còn thiếu 1 áo."
        self.gio.themVaoGio({bt('AO-A-DEN-M').pk: '49'})
        so_don = DonHang.objects.count()
        with self.assertRaises(LoiMOQ) as cm:
            self.nhap()
        self.assertEqual(cm.exception.cac_loi, [('Áo thun A', 1)])
        self.assertIn('còn thiếu 1', str(cm.exception))
        self.assertEqual(DonHang.objects.count(), so_don)

    def test_tc02_50_den_50_trang_cong_gop_bac_100_299(self):
        # TC02: "Cộng gộp thành 100 áo của sản phẩm A; áp dụng bậc giá 100–299."
        self.gio.themVaoGio({bt('AO-A-DEN-M').pk: '50', bt('AO-A-TRANG-M').pk: '50'})
        nhap = self.nhap()
        self.assertEqual((nhap.nhom[0]['tong'], nhap.nhom[0]['don_gia']), (100, '110000'))

    def test_tc03_khong_cong_cheo_hai_san_pham(self):
        # TC03: "Không cộng chéo giữa hai sản phẩm; cả A và B đều chưa đạt MOQ."
        sp_b = SanPham.objects.create(ma_san_pham='AO-B', ten_san_pham='Áo thun B',
                                      danh_muc=DanhMuc.objects.get(ma_danh_muc='DM-AO'), moq=50, trang_thai='DANG_BAN')
        BacGiaSi.objects.create(san_pham=sp_b, so_luong_tu=50, so_luong_den=None, don_gia=Decimal(90000),
                                ngay_hieu_luc=timezone.localdate())
        bt_b = BienThe.objects.create(san_pham=sp_b, sku='AO-B-DEN-M', mau_sac='Đen', kich_thuoc='M', trang_thai='DANG_BAN')
        TonKho.objects.create(bien_the=bt_b, ton_thuc_te=100, ton_da_giu=0, gia_von_binh_quan=Decimal(60000))
        self.gio.themVaoGio({bt('AO-A-DEN-M').pk: '30', bt_b.pk: '30'})
        with self.assertRaises(LoiMOQ) as cm:
            self.nhap()
        self.assertEqual(sorted(cm.exception.cac_loi), [('Áo thun A', 20), ('Áo thun B', 20)])

    def test_tc04_vi_du_xuyen_suot(self):
        # TC04: "Tổng 10.820.000 đ; nghĩa vụ sau đặt 19.320.000 đ; hạn mức còn 680.000 đ."
        giu_truoc = {s: TonKho.objects.get(bien_the=bt(s)).ton_da_giu for s in ('AO-A-DEN-M', 'AO-A-TRANG-M')}
        self.gio.themVaoGio({bt('AO-A-DEN-M').pk: '50', bt('AO-A-TRANG-M').pk: '50'})
        nhap = self.nhap()
        self.assertEqual((nhap.tien_hang, nhap.tien_chiet_khau, nhap.phi_van_chuyen, nhap.tong_thanh_toan),
                         ('11000000', '330000', '150000', '10820000'))
        don = self.ctrl.xacNhanDat(nhap)
        self.assertEqual((don.trang_thai, don.tong_thanh_toan, don.han_giu_hang), ('SAN_SANG_XUAT', Decimal(10820000), None))
        self.assertEqual(self.khach.tinhDuNo() + self.khach.tinhCamKet(), Decimal(19320000))
        self.assertEqual(self.khach.hanMucConLai(), Decimal(680000))
        for sku, truoc in giu_truoc.items():  # SQL-tương đương: ton_da_giu tăng 50 mỗi SKU
            self.assertEqual(TonKho.objects.get(bien_the=bt(sku)).ton_da_giu, truoc + 50)
        self.assertEqual(GiuHang.objects.filter(don_hang=don, trang_thai='DANG_GIU', het_han_luc=None).count(), 2)
        self.assertEqual((don.ma_hang_ap_dung, don.ty_le_chiet_khau, don.so_ngay_no), ('BAC', Decimal(3), 15))
        ls = LichSuTrangThaiDon.objects.get(don_hang=don)
        self.assertEqual((ls.trang_thai_cu, ls.trang_thai_moi), (None, 'SAN_SANG_XUAT'))
        self.assertEqual(self.gio.layGioHang()['so_dong'], 0)  # tt 39 xóa giỏ

    def test_tra_truoc_cho_thanh_toan_giu_48_gio(self):
        self.gio.themVaoGio({bt('AO-A-DEN-M').pk: '50'})
        don = self.ctrl.xacNhanDat(self.nhap('TRA_TRUOC'))
        self.assertEqual(don.trang_thai, 'CHO_THANH_TOAN')
        self.assertAlmostEqual((don.han_giu_hang - timezone.now()).total_seconds(), 48 * 3600, delta=60)
        self.assertEqual(GiuHang.objects.get(don_hang=don).het_han_luc, don.han_giu_hang)

    def test_tc05_no_qua_han_tu_choi_mua_chiu_van_cho_tra_truoc(self):
        # TC05: "Từ chối mua chịu; vẫn cho chọn trả trước."
        KhoanPhaiThu.objects.filter(don_hang__ma_don='DH-2610-0087').update(
            ngay_den_han=timezone.localdate() - timedelta(days=1))
        self.gio.themVaoGio({bt('AO-A-DEN-M').pk: '50'})
        nhap = self.nhap()
        so_don = DonHang.objects.count()
        with self.assertRaises(LoiHanMuc) as cm:
            self.ctrl.xacNhanDat(nhap)
        self.assertIn('quá hạn', str(cm.exception))
        self.assertEqual(DonHang.objects.count(), so_don)
        don = self.ctrl.xacNhanChuyenTraTruoc(nhap)
        self.assertEqual((don.hinh_thuc_tt, don.trang_thai), ('TRA_TRUOC', 'CHO_THANH_TOAN'))

    def test_a2_vuot_han_muc_hoan_tac_khong_giu_hang(self):
        self.gio.themVaoGio({bt('AO-A-DEN-M').pk: '100', bt('AO-A-TRANG-M').pk: '100'})  # 21.490.000 > 11.500.000
        truoc = TonKho.objects.get(bien_the=bt('AO-A-DEN-M')).ton_da_giu
        with self.assertRaises(LoiHanMuc) as cm:
            self.ctrl.xacNhanDat(self.nhap())
        self.assertEqual(cm.exception.han_muc_con_lai, Decimal(11500000))
        self.assertEqual(TonKho.objects.get(bien_the=bt('AO-A-DEN-M')).ton_da_giu, truoc)

    def test_a3_thieu_mot_sku_hoan_tac_toan_bo(self):
        self.gio.themVaoGio({bt('AO-A-DEN-M').pk: '50', bt('AO-A-TRANG-M').pk: '50'})
        nhap = self.nhap()
        TonKho.objects.filter(bien_the=bt('AO-A-TRANG-M')).update(ton_da_giu=350)  # còn 30
        truoc = TonKho.objects.get(bien_the=bt('AO-A-DEN-M')).ton_da_giu
        with self.assertRaises(LoiThieuTon) as cm:
            self.ctrl.xacNhanDat(nhap)
        self.assertEqual(cm.exception.cac_sku, [('AO-A-TRANG-M', 30, 50)])
        self.assertEqual(TonKho.objects.get(bien_the=bt('AO-A-DEN-M')).ton_da_giu, truoc)

    def test_dong_ban_hang_khong_co_mua_chiu_va_b6_tong_thay_doi(self):
        c = tao_khach()
        thong_tin = DatHangCtrl(c).moFormDatHang()
        self.assertFalse(thong_tin['mua_chiu_duoc'])
        self.gio.themVaoGio({bt('AO-A-DEN-M').pk: '50'})
        nhap = self.nhap()
        BacGiaSi.objects.filter(san_pham__ma_san_pham='AO-A', so_luong_tu=50).update(don_gia=Decimal(125000))
        with self.assertRaises(LoiTongThayDoi) as cm:
            self.ctrl.xacNhanDat(nhap)
        self.assertNotEqual(cm.exception.don_nhap.tong, nhap.tong)

    def test_tc08_doi_chinh_sach_don_cu_giu_ban_chup(self):
        # TC08: "Đơn cũ giữ nguyên tỷ lệ chiết khấu và thời hạn nợ đã chụp."
        self.gio.themVaoGio({bt('AO-A-DEN-M').pk: '50'})
        don = self.ctrl.xacNhanDat(self.nhap())
        ChinhSachHang.objects.create(hang_khach_hang=HangKhachHang.objects.get(ma_hang='BAC'), nguong_tu=Decimal(50000000),
                                     nguong_den=Decimal(150000000), ty_le_chiet_khau=Decimal(5),
                                     han_muc=Decimal(20000000), so_ngay_no=30, ngay_hieu_luc=timezone.localdate())
        don.refresh_from_db()
        self.assertEqual((don.ty_le_chiet_khau, don.so_ngay_no, don.tien_chiet_khau), (Decimal(3), 15, Decimal(180000)))
        self.gio.themVaoGio({bt('AO-A-TRANG-M').pk: '50'})
        self.assertEqual(self.nhap('TRA_TRUOC').ty_le_chiet_khau, '5.00')

    def test_http_luong_kh04_va_a2_hoi_chuyen_tra_truoc(self):
        self.client.force_login(self.b)
        self.gio.themVaoGio({bt('AO-A-DEN-M').pk: '100', bt('AO-A-TRANG-M').pk: '100'})
        response = self.client.get('/dat-hang')
        self.assertContains(response, 'Mua chịu')
        self.assertContains(response, 'Còn khả dụng')
        response = self.client.post('/dat-hang/nhap', {'ten_nguoi_nhan': 'Nguyễn Văn B', 'sdt_nhan': '0912345678',
                                                       'dia_chi_nhan': '12 Phố Huế', 'hinh_thuc_tt': 'MUA_CHIU'})
        self.assertContains(response, 'Xác nhận đặt hàng')
        response = self.client.post('/dat-hang/xac-nhan')
        self.assertContains(response, 'chuyển sang trả trước')
        response = self.client.post('/dat-hang/chuyen-tra-truoc')
        don = DonHang.objects.filter(khach_hang=self.khach).order_by('-pk').first()
        self.assertRedirects(response, f'/don-hang/{don.ma_don}')
        self.assertEqual(don.hinh_thuc_tt, 'TRA_TRUOC')
