"""UC15 b1–6/A1/A2: phép tính tay BR10 độc lập trên PostgreSQL."""
import os
import secrets
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase

from m1_tai_khoan.models import NguoiDung
from m2_san_pham_gia_si.models import BienThe
from m4_kho_giao_hang.dieu_khien import KhoCtrl, LoiKho
from m4_kho_giao_hang.models import TonKho, PhieuNhap, ChiTietPhieuNhap


class UC15Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO':secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        self.user = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.ctrl = KhoCtrl(self.user)
        self.client.force_login(self.user)
        self.bt = BienThe.objects.get(sku='AO-A-DEN-M')
        self.stock = TonKho.objects.get(bien_the=self.bt)

    def row(self, qty=20, cost='80000', sku=None):
        return {'sku':sku or self.bt.sku, 'so_luong':qty, 'gia_von_don_vi':cost}

    def test_hai_lan_nhap_theo_phep_tinh_tay_br10(self):
        self.assertEqual((self.stock.ton_thuc_te, self.stock.gia_von_binh_quan),(380,70000))
        held = self.stock.ton_da_giu
        first = self.ctrl.taoPhieuNhap()
        self.assertEqual(first.trang_thai, 'NHAP')
        self.assertTrue(first.ma_phieu.startswith('PN-'))
        self.assertNotIn('MAU', first.ma_phieu)
        self.ctrl.xacNhanNhapKho(first.ma_phieu, [self.row()])
        self.stock.refresh_from_db()
        # (380*70000 + 20*80000)/400 = 70500, không gọi lại code tính của ứng dụng.
        self.assertEqual((self.stock.ton_thuc_te,self.stock.gia_von_binh_quan),(400,Decimal('70500.00')))
        second = self.ctrl.taoPhieuNhap()
        self.ctrl.xacNhanNhapKho(second.ma_phieu, [self.row(100,'90000')])
        self.stock.refresh_from_db()
        # (400*70500 + 100*90000)/500 = 74400.
        self.assertEqual((self.stock.ton_thuc_te,self.stock.gia_von_binh_quan),(500,Decimal('74400.00')))
        self.assertEqual(self.stock.ton_da_giu, held)
        self.assertEqual(list(ChiTietPhieuNhap.objects.filter(phieu_nhap__in=[first,second])
            .order_by('pk').values_list('gia_von_binh_quan_sau',flat=True)),[Decimal('70500.00'),Decimal('74400.00')])
        page = self.client.get('/noi-bo/kho/nhap-thanh-pham/'+second.ma_phieu)
        self.assertContains(page,'74.400 đ')
        self.assertNotContains(page,'Xác nhận nhập kho</button>')

    def test_chi_xac_nhan_mot_lan(self):
        p = self.ctrl.taoPhieuNhap()
        self.ctrl.xacNhanNhapKho(p.ma_phieu,[self.row()])
        before = list(TonKho.objects.order_by('pk').values())
        self.ctrl.xacNhanNhapKho(p.ma_phieu,[self.row(900,'90000')])
        self.assertEqual(list(TonKho.objects.order_by('pk').values()), before)
        self.assertEqual(ChiTietPhieuNhap.objects.filter(phieu_nhap=p).count(),1)

    def test_gia_von_khong_duong_va_sku_khong_ton_tai_loi_dong(self):
        p = self.ctrl.taoPhieuNhap()
        for row, field in [(self.row(cost='0'),'gia_von_don_vi'),(self.row(cost='-1'),'gia_von_don_vi'),
                           (self.row(sku='KHONG-CO'),'sku'),(self.row(qty=0),'so_luong')]:
            with self.subTest(row=row), self.assertRaises(LoiKho) as cm:
                self.ctrl.xacNhanNhapKho(p.ma_phieu,[row])
            self.assertIn(field, cm.exception.dong[0])
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.ton_thuc_te,380)
        self.assertFalse(ChiTietPhieuNhap.objects.filter(phieu_nhap=p).exists())

    def test_a2_loi_dong_sau_hoan_tac_toan_bo(self):
        p = self.ctrl.taoPhieuNhap()
        before = list(TonKho.objects.order_by('pk').values())
        original = ChiTietPhieuNhap.objects.create
        calls = 0
        def fail_second(**kwargs):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise IntegrityError('Lỗi lưu được giả lập sau dòng đầu.')
            return original(**kwargs)
        with patch.object(ChiTietPhieuNhap.objects,'create',side_effect=fail_second):
            with self.assertRaisesMessage(LoiKho,'hoàn tác'):
                self.ctrl.xacNhanNhapKho(p.ma_phieu,[self.row(),self.row(sku='AO-A-TRANG-M')])
        self.assertEqual(list(TonKho.objects.order_by('pk').values()),before)
        self.assertFalse(ChiTietPhieuNhap.objects.filter(phieu_nhap=p).exists())
        p.refresh_from_db()
        self.assertEqual((p.trang_thai,p.ngay_xac_nhan),('NHAP',None))

    def test_form_sku_loi_tai_truong_va_quyen(self):
        self.assertEqual(self.client.get('/noi-bo/kho/nhap-thanh-pham/tao').status_code,405)
        p = self.ctrl.taoPhieuNhap()
        data = {'dong-TOTAL_FORMS':1,'dong-INITIAL_FORMS':0,'dong-0-sku':'KHONG-CO',
                'dong-0-so_luong':10,'dong-0-gia_von_don_vi':'70000'}
        response = self.client.post('/noi-bo/kho/nhap-thanh-pham/'+p.ma_phieu+'/xac-nhan',data)
        self.assertContains(response,'Đề nghị Quản trị viên khai báo biến thể trước.')
        seller = NguoiDung.objects.get(ten_dang_nhap='banhang')
        self.client.force_login(seller)
        self.assertEqual(self.client.get('/noi-bo/kho/nhap-thanh-pham').status_code,403)
        with self.assertRaises(PermissionDenied):
            KhoCtrl(seller).taoPhieuNhap()
