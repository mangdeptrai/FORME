from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.conf import settings
from django.core.cache import caches
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone

from m1_tai_khoan.models import NguoiDung
from m3_ban_hang.models import DonHang, LichSuTrangThaiDon
from m6_hau_ban_hang.models import YeuCauHuyTra
from m7_bao_cao.dieu_khien import BaoCaoCtrl, LoiBaoCao


@override_settings(CACHES={
    **settings.CACHES,
    'dashboard': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache', 'LOCATION': 'test-dashboard'},
})
class ThongBaoVaDashboardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict('os.environ', {'MAT_KHAU_DEMO': 'MatKhauTest-2026'}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def test_thong_bao_doc_theo_vai_tro(self):
        khach = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        don = DonHang.objects.filter(khach_hang_id=khach.pk).first()
        DonHang.objects.filter(pk=don.pk).update(trang_thai='CHO_XU_LY_NGOAI_LE')
        LichSuTrangThaiDon.objects.create(
            don_hang=don, trang_thai_cu='CHO_THANH_TOAN', trang_thai_moi='CHO_XU_LY_NGOAI_LE',
            ly_do='Quá hạn giữ hàng', thoi_diem=timezone.now() + timedelta(seconds=1))
        yc = YeuCauHuyTra.objects.create(
            don_hang=don, ma_yeu_cau='YC-THONG-BAO', loai='HUY', trang_thai='CHO_DUYET', ly_do='Test')
        self.client.force_login(NguoiDung.objects.get(ten_dang_nhap='banhang'))
        response = self.client.get('/thong-bao')
        self.assertContains(response, don.ma_don)
        self.assertContains(response, yc.ma_yeu_cau)
        self.assertContains(response, 'href="/thong-bao"')

        yc.chuyenTrangThai('DA_DUYET')
        self.client.force_login(khach)
        response = self.client.get('/thong-bao')
        self.assertContains(response, don.ma_don)
        self.assertContains(response, yc.ma_yeu_cau)
        self.assertContains(response, 'href="/thong-bao"')
        self.assertNotContains(response, '/noi-bo/ban-hang/')
        self.client.force_login(NguoiDung.objects.get(ten_dang_nhap='kho'))
        self.assertEqual(self.client.get('/thong-bao').status_code, 403)

    def test_dashboard_chi_dung_ban_du_phong_cua_dung_ky(self):
        caches['dashboard'].clear()
        self.addCleanup(caches['dashboard'].clear)
        self.client.force_login(NguoiDung.objects.get(ten_dang_nhap='ketoan_mai'))
        hom_nay = timezone.localdate()
        ky = {'loai_ky': 'thang', 'nam': hom_nay.year, 'so_ky': hom_nay.month}
        moi = self.client.get('/noi-bo/dashboard', ky)
        self.assertContains(moi, 'Dữ liệu tại')
        with patch.object(BaoCaoCtrl, 'layChiSoDashboard', side_effect=LoiBaoCao('Test mất dữ liệu')):
            cu = self.client.get('/noi-bo/dashboard', ky)
            self.assertContains(cu, 'Đang hiển thị số liệu lần tổng hợp trước.')
            self.assertEqual(cu.context['chi_so']['lap_luc'], moi.context['chi_so']['lap_luc'])
            khac = self.client.get('/noi-bo/dashboard', {**ky, 'nam': hom_nay.year - 1})
            self.assertContains(khac, 'Kỳ này chưa có số liệu đã tổng hợp.')
            self.assertIsNone(khac.context['chi_so'])
