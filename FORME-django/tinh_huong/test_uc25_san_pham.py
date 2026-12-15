"""UC25 Bảng 2.6 b1–5, A1, A2; kiểm bằng PostgreSQL và HTTP, không dùng SQLite."""
import os
import secrets
import tempfile
from io import BytesIO, StringIO
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import Client, TestCase, override_settings

from m1_tai_khoan.models import NguoiDung
from m2_san_pham_gia_si.dieu_khien import LoiDuLieuSanPham, SanPhamGiaSiCtrl
from m2_san_pham_gia_si.du_lieu import DuLieuSanPham
from m2_san_pham_gia_si.models import DanhMuc, SanPham, BienThe
from m4_kho_giao_hang.models import TonKho


class UC25Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        self.qtv = NguoiDung.objects.get(ten_dang_nhap='qtv')
        self.ctrl = SanPhamGiaSiCtrl(self.qtv)
        self.client.force_login(self.qtv)
        # Chỉ tạo và dọn thư mục test do mình tạo, đã kiểm trong workspace/logs.
        self.temp = tempfile.TemporaryDirectory(prefix='uc25-', dir=settings.BASE_DIR / 'logs')
        assert Path(self.temp.name).resolve().is_relative_to((settings.BASE_DIR / 'logs').resolve())
        self.addCleanup(self.temp.cleanup)
        self.overrides = override_settings(MEDIA_ROOT=Path(self.temp.name))
        self.overrides.enable()
        self.addCleanup(self.overrides.disable)

    def values(self, ma='AO-T'):
        return {'ma_san_pham': ma, 'ten_san_pham': 'Áo thử',
                'danh_muc': DanhMuc.objects.get(ma_danh_muc='DM-AO'),
                'mo_ta': 'Mô tả thử', 'trang_thai': 'DANG_BAN'}

    def row(self, sku='', mau='Đen', size='M'):
        return {'mau_sac': mau, 'kich_thuoc': size, 'sku': sku, 'trang_thai': 'DANG_BAN'}

    def image(self):
        stream = BytesIO()
        Image.new('RGB', (12, 12), color='blue').save(stream, format='PNG')
        return SimpleUploadedFile('../../fake.exe', stream.getvalue(), content_type='application/octet-stream')

    def test_tao_khong_moq_goi_y_sku_va_ton_kho_0_0_0(self):
        self.assertNotIn('moq', DuLieuSanPham().fields)
        sp = self.ctrl.luuSanPham(self.values(), [self.row()])
        sp.refresh_from_db()
        self.assertIsNone(sp.moq)
        bt = BienThe.objects.get(san_pham=sp)
        self.assertEqual(bt.sku, 'AO-T-DEN-M')
        self.assertEqual(self.ctrl.goiYSku('AO-A', 'Đen', 'M'), 'AO-A-DEN-M')
        ton = TonKho.objects.get(bien_the=bt)
        self.assertEqual((ton.ton_thuc_te, ton.ton_da_giu, ton.gia_von_binh_quan), (0, 0, 0))
        response = self.client.get(f'/noi-bo/quan-tri/san-pham/{sp.pk}')
        self.assertContains(response, 'Chưa có bảng giá hiệu lực')
        self.assertNotContains(response, 'name="moq"')

    def test_form_san_pham_hien_ten_danh_muc_ao_quan(self):
        response = self.client.get('/noi-bo/quan-tri/san-pham/them')
        for ma, ten in [('DM-AO', 'Áo'), ('DM-QUAN', 'Quần')]:
            dm = DanhMuc.objects.get(ma_danh_muc=ma)
            self.assertContains(response, f'<option value="{dm.pk}">{ten}</option>', html=True)
        self.assertNotContains(response, 'DanhMuc object')
        sp = SanPham.objects.get(ma_san_pham='AO-A')
        response = self.client.get(f'/noi-bo/quan-tri/san-pham/{sp.pk}')
        self.assertContains(response, f'<option value="{sp.danh_muc_id}" selected>Áo</option>', html=True)
        self.assertNotContains(response, 'DanhMuc object')

    def test_moq_null_duoc_nhung_0_van_bi_check_chan(self):
        sp = self.ctrl.luuSanPham(self.values())
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                SanPham.objects.filter(pk=sp.pk).update(moq=0)
        sp.refresh_from_db()
        self.assertIsNone(sp.moq)

    def test_trung_to_hop_bao_ngay_hai_truong(self):
        sp = self.ctrl.luuSanPham(self.values(), [self.row()])
        with self.assertRaises(LoiDuLieuSanPham) as cm:
            self.ctrl.luuBienThe(sp.pk, self.row('SKU-KHAC'))
        self.assertIn('mau_sac', cm.exception.bien_the[0])
        self.assertIn('kich_thuoc', cm.exception.bien_the[0])
        self.assertEqual(BienThe.objects.filter(san_pham=sp).count(), 1)

    def test_trung_sku_bao_tai_truong_sku(self):
        sp = self.ctrl.luuSanPham(self.values())
        sku = BienThe.objects.first().sku
        with self.assertRaises(LoiDuLieuSanPham) as cm:
            self.ctrl.luuBienThe(sp.pk, self.row(sku))
        self.assertIn('sku', cm.exception.bien_the[0])

    def test_loi_bien_the_rollback_ca_thay_doi_san_pham(self):
        sp = self.ctrl.luuSanPham(self.values(), [self.row()])
        values = self.values()
        values['ten_san_pham'] = 'Không được ghi'
        with self.assertRaises(LoiDuLieuSanPham):
            self.ctrl.luuSanPham(values, [self.row('THU-1', 'Trắng'), self.row('THU-2', 'Đen')], sp.pk)
        sp.refresh_from_db()
        self.assertEqual(sp.ten_san_pham, 'Áo thử')
        self.assertEqual(BienThe.objects.filter(san_pham=sp).count(), 1)

    def test_loi_tao_ton_rollback_ca_san_pham_va_bien_the(self):
        with patch('m2_san_pham_gia_si.dieu_khien.TonKho.objects.create', side_effect=RuntimeError('Lỗi test tồn')):
            with self.assertRaises(RuntimeError):
                self.ctrl.luuSanPham(self.values(), [self.row()])
        self.assertFalse(SanPham.objects.filter(ma_san_pham='AO-T').exists())
        self.assertFalse(BienThe.objects.filter(sku='AO-T-DEN-M').exists())

    def test_ao_a_da_phat_sinh_khong_xoa_chi_ngung_ban(self):
        sp = SanPham.objects.get(ma_san_pham='AO-A')
        bt = BienThe.objects.filter(san_pham=sp).first()
        with self.assertRaises(LoiDuLieuSanPham):
            self.ctrl.xoaSanPham(sp.pk)
        with self.assertRaises(LoiDuLieuSanPham):
            self.ctrl.xoaBienThe(bt.pk)
        response = self.client.get(f'/noi-bo/quan-tri/san-pham/{sp.pk}')
        self.assertNotContains(response, 'data-mo-hop-thoai="xoa-san-pham"')
        self.assertNotContains(response, f'data-mo-hop-thoai="xoa-bt-{bt.pk}"')
        self.ctrl.ngungBan(san_pham_id=sp.pk)
        self.ctrl.ngungBan(bien_the_id=bt.pk)
        sp.refresh_from_db(); bt.refresh_from_db()
        self.assertEqual(sp.trang_thai, 'NGUNG_BAN')
        self.assertEqual(bt.trang_thai, 'NGUNG_BAN')
        self.assertTrue(TonKho.objects.filter(bien_the=bt).exists())

    def test_san_pham_chua_phat_sinh_xoa_duoc_ca_ton_0(self):
        sp = self.ctrl.luuSanPham(self.values(), [self.row()])
        bt_id = BienThe.objects.get(san_pham=sp).pk
        sp_id = sp.pk
        self.ctrl.xoaSanPham(sp_id)
        self.assertFalse(SanPham.objects.filter(pk=sp_id).exists())
        self.assertFalse(BienThe.objects.filter(pk=bt_id).exists())
        self.assertFalse(TonKho.objects.filter(bien_the_id=bt_id).exists())

    def test_xoa_bien_the_chua_phat_sinh_xoa_ton_0(self):
        sp = self.ctrl.luuSanPham(self.values(), [self.row()])
        bt = BienThe.objects.get(san_pham=sp)
        bt_id = bt.pk
        self.ctrl.xoaBienThe(bt.pk)
        self.assertFalse(TonKho.objects.filter(bien_the_id=bt_id).exists())
        self.assertFalse(BienThe.objects.filter(pk=bt_id).exists())
        self.assertTrue(SanPham.objects.filter(pk=sp.pk).exists())

    def test_danh_muc_them_sua_ngung_va_chan_xoa_khi_con_san_pham(self):
        values = {'ma_danh_muc': 'DM-T', 'ten_danh_muc': 'Danh mục thử', 'trang_thai': 'DANG_DUNG'}
        dm = self.ctrl.luuDanhMuc(values)
        dm = self.ctrl.luuDanhMuc({**values, 'trang_thai': 'NGUNG'}, dm.pk)
        self.assertEqual(dm.trang_thai, 'NGUNG')
        dm_id = dm.pk
        self.ctrl.xoaDanhMuc(dm.pk)
        self.assertFalse(DanhMuc.objects.filter(pk=dm_id).exists())
        with self.assertRaises(LoiDuLieuSanPham):
            self.ctrl.xoaDanhMuc(DanhMuc.objects.get(ma_danh_muc='DM-AO').pk)

    def test_anh_gia_bi_tu_choi_khong_ghi(self):
        fake = SimpleUploadedFile('a.png', b'khong phai anh', content_type='image/png')
        with self.assertRaises(LoiDuLieuSanPham) as cm:
            self.ctrl.luuSanPham(self.values(), anh=fake)
        self.assertIn('anh', cm.exception.loi)
        self.assertFalse(SanPham.objects.filter(ma_san_pham='AO-T').exists())

    def test_anh_qua_5_mib_bi_tu_choi(self):
        large = SimpleUploadedFile('a.png', b'x' * (5 * 1024 * 1024 + 1))
        with self.assertRaises(LoiDuLieuSanPham) as cm:
            self.ctrl.luuSanPham(self.values(), anh=large)
        self.assertIn('5 MiB', str(cm.exception.loi))

    def test_anh_that_luu_dung_thu_muc_va_khong_tin_duoi_file(self):
        sp = self.ctrl.luuSanPham(self.values(), anh=self.image())
        self.assertEqual(sp.duong_dan_anh, 'san_pham/AO-T/')
        folder = Path(self.temp.name) / sp.duong_dan_anh
        files = list(folder.iterdir())
        self.assertEqual(len(files), 1)
        self.assertEqual(files[0].suffix, '.png')
        with Image.open(files[0]) as image:
            image.verify()
        values = self.values('AO-T2')
        sp = self.ctrl.luuSanPham(values, san_pham_id=sp.pk)
        self.assertEqual(sp.duong_dan_anh, 'san_pham/AO-T2/')
        self.assertEqual(len(list((Path(self.temp.name) / sp.duong_dan_anh).iterdir())), 1)

    def test_loi_ghi_anh_rollback_db(self):
        with patch('pathlib.Path.write_bytes', side_effect=OSError('Lỗi ghi ảnh test')):
            with self.assertRaises(OSError):
                self.ctrl.luuSanPham(self.values(), [self.row()], anh=self.image())
        self.assertFalse(SanPham.objects.filter(ma_san_pham='AO-T').exists())
        self.assertFalse(BienThe.objects.filter(sku='AO-T-DEN-M').exists())

    def test_kho_http_403_va_ctrl_cung_chan(self):
        kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.client.force_login(kho)
        self.assertEqual(self.client.get('/noi-bo/quan-tri/san-pham').status_code, 403)
        self.assertEqual(self.client.post('/noi-bo/quan-tri/san-pham/them', {}).status_code, 403)
        with self.assertRaises(PermissionDenied):
            SanPhamGiaSiCtrl(kho).luuSanPham(self.values())

    def test_http_tao_sua_hien_loi_tai_truong_va_goi_y_khong_ghi(self):
        data = {**self.values(), 'danh_muc': self.values()['danh_muc'].pk,
                'bt-TOTAL_FORMS': '1', 'bt-INITIAL_FORMS': '0',
                'bt-0-mau_sac': 'Đen', 'bt-0-kich_thuoc': 'M',
                'bt-0-sku': '', 'bt-0-trang_thai': 'DANG_BAN'}
        response = self.client.post('/noi-bo/quan-tri/san-pham/them', {**data, 'goi_y_sku': '1'})
        self.assertContains(response, 'value="AO-T-DEN-M"')
        self.assertFalse(SanPham.objects.filter(ma_san_pham='AO-T').exists())
        response = self.client.post('/noi-bo/quan-tri/san-pham/them', data)
        sp = SanPham.objects.get(ma_san_pham='AO-T')
        self.assertRedirects(response, f'/noi-bo/quan-tri/san-pham/{sp.pk}')
        duplicate = {**data, 'ma_san_pham': 'AO-T2', 'bt-0-sku': 'AO-T-DEN-M'}
        response = self.client.post('/noi-bo/quan-tri/san-pham/them', duplicate)
        self.assertContains(response, 'SKU đã tồn tại.')
        self.assertIn('sku', response.context['bo'].forms[0].errors)
        self.assertFalse(SanPham.objects.filter(ma_san_pham='AO-T2').exists())

    def test_menu_link_that_csrf_va_get_khong_xoa(self):
        response = self.client.get('/noi-bo/quan-tri/san-pham')
        self.assertContains(response, 'href="/noi-bo/quan-tri/san-pham" data-menu="san_pham"')
        self.assertContains(response, 'Áo thun A')
        sp = self.ctrl.luuSanPham(self.values())
        self.assertEqual(self.client.get(f'/noi-bo/quan-tri/san-pham/{sp.pk}/xoa').status_code, 405)
        self.assertTrue(SanPham.objects.filter(pk=sp.pk).exists())
        c = Client(enforce_csrf_checks=True)
        c.force_login(self.qtv)
        self.assertEqual(c.post(f'/noi-bo/quan-tri/san-pham/{sp.pk}/xoa').status_code, 403)

    def test_sua_bien_the_khong_dat_lai_ton_kho(self):
        sp = SanPham.objects.get(ma_san_pham='AO-A')
        bt = BienThe.objects.filter(san_pham=sp).first()
        ton = TonKho.objects.get(bien_the=bt)
        truoc = (ton.ton_thuc_te, ton.ton_da_giu, ton.gia_von_binh_quan)
        self.ctrl.luuBienThe(sp.pk, self.row(bt.sku, bt.mau_sac, bt.kich_thuoc), bt.pk)
        ton.refresh_from_db()
        self.assertEqual((ton.ton_thuc_te, ton.ton_da_giu, ton.gia_von_binh_quan), truoc)

    def test_don_anh_chi_sau_commit_xoa_san_pham(self):
        sp = self.ctrl.luuSanPham(self.values(), anh=self.image())
        folder = Path(self.temp.name) / sp.duong_dan_anh
        with self.captureOnCommitCallbacks(execute=True):
            self.ctrl.xoaSanPham(sp.pk)
            self.assertTrue(folder.exists())
        self.assertFalse(folder.exists())
