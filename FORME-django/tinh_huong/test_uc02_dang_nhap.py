"""UC02 Bảng 2.3, Hình 3.1: luồng chính, A1, A2 và phân quyền 0.4.

Mong đợi: tên/email/SĐT đều được; sai 5 lần khóa 15 phút; đang khóa không
so mật khẩu; đúng vai trò mới vào trang; GET không đăng xuất, POST có CSRF.
"""
import os
import secrets
from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.conf import settings
from django.core.management import call_command
from django.db import connection
from django.test import Client, TestCase
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from apigateway.quyen import TRANG_CHU
from m1_tai_khoan.models import NguoiDung


class DangNhapUC02Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.mat_khau = secrets.token_urlsafe(24)
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': cls.mat_khau}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def dang_nhap(self, ten='cuahangb', mat_khau=None, client=None):
        return (client or self.client).post('/dang-nhap', {
            'ten_dang_nhap': ten,
            'mat_khau': self.mat_khau if mat_khau is None else mat_khau,
        })

    def b(self):
        return NguoiDung.objects.get(ten_dang_nhap='cuahangb')

    def test_ten_email_so_dien_thoai_va_nam_trang_chu(self):
        for ten in ('cuahangb', 'cuahangb@example.invalid', '0912345678'):
            with self.subTest(dinh_danh=ten):
                c = Client()
                response = self.dang_nhap(ten, client=c)
                self.assertRedirects(response, '/san-pham')
                self.assertEqual(int(c.session['_auth_user_id']), self.b().pk)
        for ten, role in [('banhang', 'BAN_HANG'), ('kho', 'KHO'),
                          ('ketoan_mai', 'KE_TOAN'), ('qtv', 'QUAN_TRI')]:
            with self.subTest(vai_tro=role):
                self.assertRedirects(self.dang_nhap(ten, client=Client()), TRANG_CHU[role])

    def test_sai_bon_lan_lan_nam_khoa_va_het_muoi_lam_phut(self):
        t = timezone.now()
        with patch('django.utils.timezone.now', return_value=t):
            for so_lan in range(1, 5):
                self.assertContains(self.dang_nhap(mat_khau='sai'), 'Thông tin đăng nhập không đúng.')
                self.assertEqual(self.b().so_lan_sai, so_lan)
                self.assertIsNone(self.b().khoa_den)
            self.assertContains(self.dang_nhap(mat_khau='sai'), 'Thông tin đăng nhập không đúng. Tài khoản bị khóa tạm 15 phút.')
            self.assertEqual(self.b().so_lan_sai, 0)
            self.assertEqual(self.b().khoa_den, t + timedelta(minutes=15))
            with patch.object(NguoiDung, 'soKhopMatKhau', side_effect=AssertionError('Không được so mật khẩu')):
                self.assertContains(self.dang_nhap(), 'Tài khoản đang bị khóa, vui lòng liên hệ quản trị viên')
            self.assertEqual(self.b().so_lan_sai, 0)
            self.assertNotIn('_auth_user_id', self.client.session)
        with patch('django.utils.timezone.now', return_value=t + timedelta(minutes=15, seconds=1)):
            self.assertRedirects(self.dang_nhap(), '/san-pham')
        self.assertEqual(self.b().so_lan_sai, 0)
        self.assertIsNone(self.b().khoa_den)

    def test_dung_mat_khau_xoa_chuoi_sai_lien_tiep(self):
        self.dang_nhap(mat_khau='sai')
        self.dang_nhap(mat_khau='sai')
        self.assertEqual(self.b().so_lan_sai, 2)
        self.assertRedirects(self.dang_nhap(), '/san-pham')
        self.assertEqual(self.b().so_lan_sai, 0)

    def test_ten_khong_ton_tai_khong_ghi_va_thong_bao_theo_hinh_6_1(self):
        with CaptureQueriesContext(connection) as queries:
            unknown = self.dang_nhap('khong_ton_tai')
        self.assertFalse(any(q['sql'].lstrip().upper().startswith(('INSERT', 'UPDATE', 'DELETE')) for q in queries))
        wrong = self.dang_nhap(mat_khau='sai')
        self.assertEqual(list(unknown.context['du_lieu'].non_field_errors()), ['Thông tin đăng nhập không đúng.'])
        self.assertEqual(list(wrong.context['du_lieu'].non_field_errors()), [
            'Thông tin đăng nhập không đúng. Bạn còn 4 lần thử trước khi tài khoản bị khóa tạm 15 phút.'
        ])

    def test_trang_thai_bi_khoa_khong_so_mat_khau_hay_tang_dem(self):
        NguoiDung.objects.filter(pk=self.b().pk).update(trang_thai='BI_KHOA', so_lan_sai=2)
        with patch.object(NguoiDung, 'soKhopMatKhau', side_effect=AssertionError('Không được so mật khẩu')):
            self.assertContains(self.dang_nhap(), 'Tài khoản đang bị khóa, vui lòng liên hệ quản trị viên')
        self.assertEqual(self.b().so_lan_sai, 2)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_quyen_khach_nhan_vien_va_chua_dang_nhap(self):
        response = self.client.get('/noi-bo/tai-chinh/cong-no')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, '/dang-nhap?next=/noi-bo/tai-chinh/cong-no')
        self.dang_nhap()
        self.assertEqual(self.client.get('/noi-bo/tai-chinh/cong-no').status_code, 403)
        self.assertEqual(self.client.get('/noi-bo/duong-dan-chua-co').status_code, 403)
        self.dang_nhap('kho')
        self.assertEqual(self.client.get('/noi-bo/tai-chinh/cong-no').status_code, 403)
        self.assertEqual(self.client.get('/noi-bo/kho/xuat-kho').status_code, 200)

    def test_dang_xuat_get_khong_huy_phien_post_huy_phien(self):
        self.dang_nhap()
        self.assertEqual(self.client.get('/dang-xuat').status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)
        self.assertRedirects(self.client.post('/dang-xuat'), '/dang-nhap')
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertEqual(self.client.get('/san-pham').status_code, 302)

    def test_csrf_dang_nhap_va_dang_xuat(self):
        c = Client(enforce_csrf_checks=True)
        self.assertEqual(self.dang_nhap(client=c).status_code, 403)
        c.get('/dang-nhap')
        token = c.cookies[settings.CSRF_COOKIE_NAME].value
        response = c.post('/dang-nhap', {'ten_dang_nhap': 'cuahangb',
            'mat_khau': self.mat_khau, 'csrfmiddlewaretoken': token})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(c.post('/dang-xuat').status_code, 403)
        self.assertIn('_auth_user_id', c.session)
        token = c.cookies[settings.CSRF_COOKIE_NAME].value
        self.assertEqual(c.post('/dang-xuat', {'csrfmiddlewaretoken': token}).status_code, 302)
        self.assertNotIn('_auth_user_id', c.session)

    def test_doi_session_id_khoa_dong_goc_va_log_khong_mat_khau(self):
        session = self.client.session
        session['kiem_tra'] = 'phien_truoc_dang_nhap'
        session.save()
        before = session.session_key
        with self.assertLogs('forme', level='INFO') as logs:
            with self.captureOnCommitCallbacks(execute=True):
                with CaptureQueriesContext(connection) as queries:
                    self.assertRedirects(self.dang_nhap(), '/san-pham')
        self.assertNotEqual(before, self.client.session.session_key)
        self.assertTrue(any('FOR UPDATE' in q['sql'] and 'nguoi_dung' in q['sql'] for q in queries))
        text = '\n'.join(logs.output)
        self.assertIn('UC02 dang_nhap_thanh_cong', text)
        self.assertNotIn(self.mat_khau, text)
        self.assertNotIn(self.b().password, text)
