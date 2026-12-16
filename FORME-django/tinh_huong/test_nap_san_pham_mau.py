"""Lệnh nap_san_pham_mau: thêm sản phẩm mẫu qua SanPhamGiaSiCtrl (UC25, UC26) và KhoCtrl (UC15)."""
import os
import secrets
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.db import connection
from django.test import TestCase

from apigateway.management.commands.nap_san_pham_mau import SAN_PHAM
from m1_tai_khoan.models import NguoiDung
from m2_san_pham_gia_si.models import SanPham
from m4_kho_giao_hang.models import PhieuNhap


class NapSanPhamMauTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())
        cls.out = StringIO()
        call_command('nap_san_pham_mau', stdout=cls.out)

    def sql(self, cau, tham_so=()):
        with connection.cursor() as cur:
            cur.execute(cau, tham_so)
            return cur.fetchall()

    def test_tao_du_san_pham_bien_the_bang_gia(self):
        self.assertIn(f'Sản phẩm mới: {len(SAN_PHAM)}', self.out.getvalue())
        # SQL viết tay: 2 sản phẩm của bộ RPN3 + toàn bộ sản phẩm mới, 4 danh mục, số SKU = màu × size từng sản phẩm.
        self.assertEqual(self.sql('SELECT count(*) FROM san_pham')[0][0], 2 + len(SAN_PHAM))
        self.assertEqual(len(SAN_PHAM), 32)
        self.assertEqual(self.sql('SELECT count(*) FROM danh_muc')[0][0], 4)
        so_sku = sum(len(r[4]) * len(r[5]) for r in SAN_PHAM)
        self.assertEqual(self.sql("SELECT count(*) FROM bien_the WHERE sku NOT LIKE 'AO-A-%%' AND sku <> 'QUAN-K-BE-30'")[0][0],
                         so_sku)
        # BR02: MOQ trên sản phẩm bằng "từ" của bậc thấp nhất trong phiên bản bảng giá.
        lech = self.sql('''SELECT sp.ma_san_pham FROM san_pham sp JOIN bac_gia_si b ON b.san_pham_id = sp.id
                           GROUP BY sp.id HAVING min(b.so_luong_tu) <> sp.moq''')
        self.assertEqual(lech, [])
        self.assertEqual(self.sql('''SELECT b.so_luong_tu, b.so_luong_den, b.don_gia FROM bac_gia_si b
                                     JOIN san_pham sp ON sp.id = b.san_pham_id WHERE sp.ma_san_pham = 'AO-POLO'
                                     ORDER BY 1'''), [(40, 99, 145000), (100, 299, 135000), (300, None, 125000)])

    def test_nhap_kho_qua_phieu_va_ton_kho(self):
        phieu = PhieuNhap.objects.exclude(ma_phieu='PN-MAU-TP-0001').get()
        self.assertEqual((phieu.loai, phieu.trang_thai), ('THANH_PHAM', 'DA_XAC_NHAN'))
        # BR01/BR10: mỗi biến thể có một dòng tồn; tồn thực tế bằng tổng số lượng trên phiếu nhập.
        self.assertEqual(self.sql('''SELECT bt.sku FROM bien_the bt LEFT JOIN ton_kho t ON t.bien_the_id = bt.id
                                     WHERE t.id IS NULL'''), [])
        self.assertEqual(self.sql('''SELECT t.ton_thuc_te, t.gia_von_binh_quan FROM ton_kho t
                                     JOIN bien_the bt ON bt.id = t.bien_the_id WHERE bt.sku = 'AO-POLO-XANH-NAVY-L' '''),
                         [(240, 85000)])
        self.assertEqual(self.sql('''SELECT t.ton_thuc_te FROM ton_kho t JOIN bien_the bt ON bt.id = t.bien_the_id
                                     WHERE bt.sku = 'VAY-SOMI-XANH-NHAT-L' '''), [(0,)])

    def test_chay_lai_khong_ghi_trung(self):
        truoc = (SanPham.objects.count(), PhieuNhap.objects.count())
        out = StringIO()
        call_command('nap_san_pham_mau', stdout=out)
        self.assertIn('Sản phẩm mới: 0', out.getvalue())
        self.assertEqual((SanPham.objects.count(), PhieuNhap.objects.count()), truoc)

    def test_khach_thay_san_pham_moi_va_nhan_ton(self):
        self.client.force_login(NguoiDung.objects.get(ten_dang_nhap='cuahangb'))
        trang = self.client.get('/san-pham', {'danh_muc': SanPham.objects.get(ma_san_pham='VAY-HOA').danh_muc_id})
        self.assertContains(trang, 'Đầm hoa nhí dáng xòe')
        self.assertContains(trang, '/static/img/san-pham/dam-hoa-nhi.webp')
        chi_tiet = self.client.get(f"/san-pham/{SanPham.objects.get(ma_san_pham='VAY-SOMI').pk}")
        self.assertContains(chi_tiet, 'Hết hàng')
