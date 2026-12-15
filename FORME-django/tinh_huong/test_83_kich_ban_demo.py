"""Lát 8 (GIAO-VIEC 8-dong Phần C): kiểm các con số docs/11-kich-ban-demo.md ghi cho phần "ngoại lệ nên demo thêm"
mà các test TC gốc dàn dựng bằng dữ liệu riêng (TC07, TC20). Ở đây chạy đúng trên bộ dữ liệu mẫu `nap_du_lieu_mau`,
như người soát sẽ thấy trên trình duyệt sau khi nạp lại dữ liệu.
"""
import os
import secrets
from decimal import Decimal
from html import unescape
from io import StringIO
from unittest.mock import patch

from django.core.cache import cache
from django.core.management import call_command
from django.test import Client, TestCase

from m1_tai_khoan.models import NguoiDung
from m2_san_pham_gia_si.models import BienThe, SanPham
from m3_ban_hang.models import DonHang
from m4_kho_giao_hang.dieu_khien import KhoCtrl, LoiKho
from m4_kho_giao_hang.models import TonKho
from m5_tai_chinh_cong_no.models import ChiPhi


class KichBanDemoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.mat_khau = secrets.token_urlsafe(24)
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': cls.mat_khau}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        cache.clear()

    def dang_nhap(self, ten):
        c = Client()
        self.assertEqual(c.post('/dang-nhap', {'ten_dang_nhap': ten, 'mat_khau': self.mat_khau}).status_code, 302)
        return c

    @staticmethod
    def ton(sku):
        t = TonKho.objects.get(bien_the__sku=sku)
        return t.ton_thuc_te, t.ton_da_giu

    def dat_100_ao(self, b):
        sp = SanPham.objects.get(ma_san_pham='AO-A')
        den, trang = BienThe.objects.get(sku='AO-A-DEN-M'), BienThe.objects.get(sku='AO-A-TRANG-M')
        b.post('/gio-hang/them', {'san_pham_id': sp.pk, f'sl_{den.pk}': '50', f'sl_{trang.pk}': '50'})
        nhan = {'ten_nguoi_nhan': 'Nguyễn Văn B', 'sdt_nhan': '0912345678',
                'dia_chi_nhan': '12 Phố Huế, Hai Bà Trưng, Hà Nội'}
        return b.post('/dat-hang/nhap', {**nhan, 'hinh_thuc_tt': 'MUA_CHIU'}, follow=True)

    def test_tc07_tren_trinh_duyet_don_thu_hai_vuot_han_muc_bi_chan(self):
        # docs/11 mục ngoại lệ TC07: sau bước 4 còn khả dụng 680.000; đơn mua chịu thứ hai 10.820.000 bị chặn (A2).
        b = self.dang_nhap('cuahangb')
        self.dat_100_ao(b)
        with self.captureOnCommitCallbacks(execute=True):
            b.post('/dat-hang/xac-nhan')
        self.assertEqual(DonHang.objects.filter(khach_hang__ten_dang_nhap='cuahangb').count(), 5)
        html = unescape(self.dat_100_ao(b).content.decode())
        if 'Xác nhận đặt hàng' in html:  # Bảng tổng hợp hiện rồi mới kiểm hạn mức dưới khóa khi xác nhận.
            html = unescape(b.post('/dat-hang/xac-nhan', follow=True).content.decode())
        self.assertIn('Tổng nghĩa vụ vượt hạn mức mua chịu.', html)
        self.assertIn('680.000', html)
        self.assertEqual(DonHang.objects.filter(khach_hang__ten_dang_nhap='cuahangb').count(), 5)  # Không tạo đơn.

    def test_tc20_tren_du_lieu_mau_quan_kaki(self):
        # docs/11 mục ngoại lệ TC20: QUAN-K-BE-30 tồn 200 (giữ 39 cho DH-2611-0142), giá vốn BQ 45.000.
        sku = 'QUAN-K-BE-30'
        bt = BienThe.objects.get(sku=sku)
        self.assertEqual(self.ton(sku), (200, 39))
        kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        kt = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        ctrl = KhoCtrl(kho)
        with self.captureOnCommitCallbacks(execute=True):
            phieu = ctrl.lapPhieuKiemKe([bt.pk])
            ctrl.chotDem(phieu.ma_phieu, {bt.pk: 195})  # Đếm 195, thiếu 5.
        # SKU hoạt động lại: NV kho xuất DH-2611-0142 (39 quần) trước khi Kế toán duyệt.
        don = DonHang.objects.get(ma_don='DH-2611-0142')
        with self.captureOnCommitCallbacks(execute=True):
            ctrl.batDauChuanBi(don.pk)
            ctrl.xacNhanXuat(don.pk, [{'sku': sku, 'so_luong': 39}])
        self.assertEqual(self.ton(sku), (161, 0))
        trang = self.dang_nhap('ketoan_mai').get(f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}')
        self.assertContains(trang, '-225.000')  # 5 × 45.000.
        with self.captureOnCommitCallbacks(execute=True):
            KhoCtrl(kt).duyetKiemKe(phieu.ma_phieu)
        self.assertEqual(self.ton(sku), (156, 0))  # 161 − 5, không ghi đè bằng 195.
        cp = ChiPhi.objects.get(phieu_kiem_ke__ma_phieu=phieu.ma_phieu)
        self.assertEqual((cp.loai_chi_phi, cp.so_tien), ('HAO_HUT', Decimal(225000)))
        with self.assertRaisesMessage(LoiKho, 'không điều chỉnh lần hai'):
            KhoCtrl(kt).duyetKiemKe(phieu.ma_phieu)
        self.assertEqual(self.ton(sku), (156, 0))
