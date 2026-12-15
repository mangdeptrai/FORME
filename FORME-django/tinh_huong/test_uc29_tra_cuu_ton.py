"""UC29 b1–3/A1: ba số tồn và ranh giới dữ liệu giá vốn ở Ctrl."""
import os
import secrets
from io import StringIO
from unittest.mock import patch
from django.core.management import call_command
from django.test import TestCase
from m1_tai_khoan.models import NguoiDung, KhachHang
from m2_san_pham_gia_si.models import BienThe
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl
from m4_kho_giao_hang.dieu_khien import KhoCtrl


class UC29Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO':secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        self.kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.seller = NguoiDung.objects.get(ten_dang_nhap='banhang')

    def test_ba_so_380_50_330_va_don_dang_giu_phieu_gan_nhat(self):
        b = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        bt = BienThe.objects.get(sku='AO-A-DEN-M')
        BanHangCtrl(b).themGioHang(bt.san_pham_id,{bt.pk:50})
        ctrl = DatHangCtrl(b)
        draft = ctrl.lapDonNhap(b.pk,KhachHang.objects.get(pk=b.pk).layThongTinNhanHang(),'MUA_CHIU')
        with self.captureOnCommitCallbacks(execute=True):
            order = ctrl.xacNhanDat(draft)
        data = KhoCtrl(self.kho).traCuuTon('AO-A-DEN-M','AO-A-DEN-M')
        row = data['cac_sku'][0]
        self.assertEqual((row['ton_thuc_te'],row['ton_da_giu'],row['ton_kha_dung']),(380,50,330))
        self.assertEqual(row['gia_von_binh_quan'],70000)
        self.assertEqual(data['cac_giu'],[{'ma_don':order.ma_don,'so_luong':50,'het_han_luc':None}])
        self.assertTrue(data['cac_nhap'])
        self.assertTrue(data['cac_xuat'])
        self.client.force_login(self.kho)
        self.assertContains(self.client.get('/noi-bo/ton-kho/AO-A-DEN-M'),order.ma_don)

    def test_ban_hang_khong_nhan_truong_gia_von_o_ctrl_hay_context(self):
        data = KhoCtrl(self.seller).traCuuTon('', 'AO-A-DEN-M')
        def check(value):
            if isinstance(value,dict):
                for key,item in value.items():
                    self.assertNotIn('gia_von',key)
                    check(item)
            elif isinstance(value,list):
                for item in value:
                    check(item)
            else:
                self.assertFalse(hasattr(value,'_meta'), 'Không trả model có thể truy cập giá vốn.')
        check(data)
        self.client.force_login(self.seller)
        response = self.client.get('/noi-bo/ton-kho/AO-A-DEN-M')
        self.assertEqual(response.status_code,200)
        for key in data:
            check(response.context[key])
        self.assertNotContains(response,'Giá vốn bình quân')
        self.assertNotContains(response,'70.000')

    def test_a1_va_tim_theo_ten(self):
        self.client.force_login(self.kho)
        self.assertContains(self.client.get('/noi-bo/ton-kho',{'tu_khoa':'KHONG-CO'}),
                            'Không tìm thấy SKU. Thử tìm theo tên sản phẩm.')
        self.assertEqual(len(KhoCtrl(self.kho).traCuuTon('Áo thun A')['cac_sku']),4)
        self.assertEqual(self.client.get('/noi-bo/ton-kho/KHONG-CO').status_code,404)
        self.client.force_login(NguoiDung.objects.get(ten_dang_nhap='cuahangb'))
        self.assertEqual(self.client.get('/noi-bo/ton-kho').status_code,403)
