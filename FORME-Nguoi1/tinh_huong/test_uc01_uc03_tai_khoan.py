"""UC01 Bảng 2.2/A1/A2; UC03 Bảng 2.4/A1, giữ/hủy hiệu lực phiên Django."""
import os
import secrets
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import Client, TestCase

from m1_tai_khoan.dieu_khien import TaiKhoanCtrl, LoiTaiKhoan
from m1_tai_khoan.models import KhachHang, NguoiDung


class TaiKhoanUC01UC03Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.demo = secrets.token_urlsafe(24)
        cls.new_password = secrets.token_urlsafe(24)
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': cls.demo}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def values(self, suffix='1'):
        return {'ten_cua_hang': 'Cửa hàng mới', 'ho_ten': 'Người liên hệ thử',
                'email': f'nguoi{suffix}@example.invalid', 'so_dien_thoai': '098765432'+suffix,
                'dia_chi': 'Địa chỉ thử', 'ma_so_thue': '', 'ten_dang_nhap': f'khachmoi{suffix}',
                'mat_khau': self.new_password}

    def test_dang_ky_du_truong_hang_dong_bam_mat_khau_va_dang_nhap_duoc(self):
        values = self.values()
        response = self.client.post('/dang-ky', values, follow=True)
        self.assertContains(response, 'Đăng ký thành công')
        self.assertNotIn('_auth_user_id', self.client.session)
        kh = KhachHang.objects.get(ten_dang_nhap=values['ten_dang_nhap'])
        self.assertEqual(kh.hang_khach_hang.ma_hang, 'DONG')
        self.assertEqual(kh.ma_khach_hang, 'KH-00126')
        self.assertTrue(kh.check_password(self.new_password))
        self.assertTrue(kh.password != self.new_password)
        self.assertEqual(NguoiDung.objects.count(), 7)
        self.assertEqual(KhachHang.objects.count(), 2)
        self.assertRedirects(self.client.post('/dang-nhap', {'ten_dang_nhap': values['ten_dang_nhap'],
                                                              'mat_khau': self.new_password}), '/san-pham')

    def test_ma_so_thue_khong_bat_buoc_va_ma_khach_khong_trung(self):
        first = TaiKhoanCtrl().dangKy(self.values('1'))
        second = TaiKhoanCtrl().dangKy(self.values('2'))
        self.assertIsNone(first.ma_so_thue)
        self.assertEqual((first.ma_khach_hang, second.ma_khach_hang), ('KH-00126', 'KH-00127'))

    def test_trung_email_co_goi_y_dang_nhap_va_khong_tao_nguoi_dung(self):
        values = {**self.values(), 'email': 'cuahangb@example.invalid'}
        response = self.client.post('/dang-ky', values)
        self.assertEqual(response.status_code, 200)
        self.assertIn('email', response.context['form'].errors)
        self.assertContains(response, 'href="/dang-nhap"')
        self.assertTrue(response.context['goi_y_dang_nhap'])
        self.assertEqual(response.context['form']['ten_cua_hang'].value(), 'Cửa hàng mới')
        self.assertTrue(self.new_password not in response.content.decode())
        self.assertEqual(NguoiDung.objects.count(), 6)

    def test_trung_ten_va_sdt_bao_dung_truong(self):
        for field, value in [('ten_dang_nhap', 'cuahangb'), ('so_dien_thoai', '0912345678')]:
            with self.subTest(truong=field):
                with self.assertRaises(LoiTaiKhoan) as cm:
                    TaiKhoanCtrl().dangKy({**self.values(), field: value})
                self.assertIn(field, cm.exception.loi)
                self.assertEqual(cm.exception.goi_y_dang_nhap, field == 'so_dien_thoai')
        self.assertEqual(NguoiDung.objects.count(), 6)

    def test_mat_khau_yeu_va_dinh_dang_thieu_bi_chan_giu_du_lieu(self):
        response = self.client.post('/dang-ky', {**self.values(), 'mat_khau': '123'})
        self.assertIn('mat_khau', response.context['form'].errors)
        response = self.client.post('/dang-ky', {**self.values(), 'ten_cua_hang': '',
                                                'email': 'khong-email', 'so_dien_thoai': 'soABC'})
        self.assertTrue({'ten_cua_hang', 'email', 'so_dien_thoai'}.issubset(response.context['form'].errors))
        self.assertEqual(response.context['form']['ten_dang_nhap'].value(), 'khachmoi1')
        self.assertTrue(self.new_password not in response.content.decode())
        self.assertEqual(NguoiDung.objects.count(), 6)

    def test_dang_ky_loi_luu_ho_so_rollback_ca_bang_cha(self):
        # Gây lỗi sau khi parent đã insert bằng mô phỏng lỗi bước lưu hồ sơ trong transaction.
        original_save = KhachHang.save
        def broken_save(obj, *args, **kwargs):
            original_save(obj, *args, **kwargs)
            raise RuntimeError('Lỗi lưu hồ sơ test')
        with patch.object(KhachHang, 'save', broken_save):
            with self.assertRaises(RuntimeError):
                TaiKhoanCtrl().dangKy(self.values())
        self.assertEqual(NguoiDung.objects.count(), 6)
        self.assertEqual(KhachHang.objects.count(), 1)

    def test_doi_sai_mat_khau_cu_bi_chan_va_mo_lai_hop_thoai(self):
        user = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.client.force_login(user)
        response = self.client.post('/doi-mat-khau', {'cu': 'sai', 'moi': self.new_password, 'nhap_lai': self.new_password})
        self.assertEqual(response.status_code, 200)
        self.assertIn('cu', response.context['form_doi_mat_khau'].errors)
        self.assertContains(response, 'data-tu-mo')
        self.assertContains(response, 'Mật khẩu cũ không đúng.')
        user.refresh_from_db()
        self.assertTrue(user.check_password(self.demo))
        self.assertTrue(self.new_password not in response.content.decode())

    def test_doi_mat_khau_khong_khop_yeu_hoac_giong_cu_khong_luu(self):
        user = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.client.force_login(user)
        for moi, repeat, field in [('123', '123', 'moi'), (self.demo, self.demo, 'moi'),
                                   (self.new_password, 'khong_khop', 'nhap_lai')]:
            response = self.client.post('/doi-mat-khau', {'cu': self.demo, 'moi': moi, 'nhap_lai': repeat})
            self.assertIn(field, response.context['form_doi_mat_khau'].errors)
            user.refresh_from_db()
            self.assertTrue(user.check_password(self.demo))

    def test_doi_thanh_cong_giu_phien_hien_tai_huy_hieu_luc_phien_khac(self):
        user = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        NguoiDung.objects.filter(pk=user.pk).update(phai_doi_mat_khau=True)
        self.client.force_login(user)
        other = Client()
        other.force_login(user)
        old_key = self.client.session.session_key
        response = self.client.post('/doi-mat-khau', {'cu': self.demo, 'moi': self.new_password, 'nhap_lai': self.new_password})
        self.assertRedirects(response, '/san-pham')
        self.assertIn('_auth_user_id', self.client.session)
        self.assertTrue(self.client.session.session_key != old_key)
        self.assertEqual(other.get('/san-pham').status_code, 302)
        self.assertNotIn('_auth_user_id', other.session)
        user.refresh_from_db()
        self.assertTrue(user.check_password(self.new_password))
        self.assertFalse(user.phai_doi_mat_khau)
        self.assertFalse(user.check_password(self.demo))

    def test_hop_thoai_co_o_ca_hai_layout_va_csrf(self):
        for username, path, layout in [('cuahangb', '/san-pham', 'congkhachhang/layout.html'),
                                       ('qtv', '/noi-bo/dashboard', 'trangquantri/layout.html')]:
            user = NguoiDung.objects.get(ten_dang_nhap=username)
            self.client.force_login(user)
            response = self.client.get(path)
            self.assertTemplateUsed(response, layout)
            self.assertContains(response, 'data-mo-hop-thoai="doi-mat-khau"')
            self.assertContains(response, '<dialog id="doi-mat-khau"')
            self.assertContains(response, 'action="/doi-mat-khau"')
            self.assertContains(response, 'csrfmiddlewaretoken')
        c = Client(enforce_csrf_checks=True)
        self.assertEqual(c.post('/dang-ky', self.values()).status_code, 403)
        c.force_login(user)
        self.assertEqual(c.post('/doi-mat-khau', {'cu': self.demo, 'moi': self.new_password, 'nhap_lai': self.new_password}).status_code, 403)
        self.assertEqual(Client().get('/doi-mat-khau').status_code, 302)
