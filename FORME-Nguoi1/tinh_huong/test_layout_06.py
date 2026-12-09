"""Lát 0.6: KH-01 Hình 6.1, alt UC02 Hình 3.1, thanh trên Hình 6.4."""
import os
import secrets
from html.parser import HTMLParser
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase

from m1_tai_khoan.models import KhachHang, NguoiDung


class MenuKhachParser(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.items = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'data-menu-khach' in attrs:
            self.items.append((tag, attrs))


class Layout06Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.mat_khau = secrets.token_urlsafe(24)
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': cls.mat_khau}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def sai(self, ten='cuahangb'):
        return self.client.post('/dang-nhap', {'ten_dang_nhap': ten, 'mat_khau': 'sai'})

    def test_thu_lai_lan_1_den_6_va_thong_bao_chi_mot_lan(self):
        for lan in range(1, 5):
            response = self.sai()
            message = (f'Thông tin đăng nhập không đúng. Bạn còn {5-lan} lần thử '
                       'trước khi tài khoản bị khóa tạm 15 phút.')
            self.assertEqual(list(response.context['du_lieu'].non_field_errors()), [message])
            self.assertContains(response, message, count=1)
            self.assertContains(response, 'Thông tin đăng nhập không đúng.', count=1)
        # Hình 3.1: lần sai thứ năm vẫn thuộc A1; lần tiếp theo mới sang A2.
        response = self.sai()
        message = 'Thông tin đăng nhập không đúng. Tài khoản bị khóa tạm 15 phút.'
        self.assertEqual(list(response.context['du_lieu'].non_field_errors()), [message])
        self.assertContains(response, message, count=1)
        self.assertNotContains(response, 'Bạn còn 0 lần')
        b = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.assertEqual(b.so_lan_sai, 0)
        self.assertIsNotNone(b.khoa_den)
        with patch.object(NguoiDung, 'soKhopMatKhau', side_effect=AssertionError('Đang khóa không so mật khẩu')):
            response = self.client.post('/dang-nhap', {'ten_dang_nhap': 'cuahangb', 'mat_khau': self.mat_khau})
        self.assertContains(response, 'Tài khoản đang bị khóa, vui lòng liên hệ quản trị viên', count=1)
        b.refresh_from_db()
        self.assertEqual(b.so_lan_sai, 0)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_ten_khong_ton_tai_chi_cau_chung_khong_so_lan(self):
        response = self.sai('khong_ton_tai_06')
        message = 'Thông tin đăng nhập không đúng.'
        self.assertEqual(list(response.context['du_lieu'].non_field_errors()), [message])
        self.assertContains(response, message, count=1)
        self.assertNotContains(response, 'Bạn còn')

    def test_nhan_truong_goi_y_email_sdt_va_dang_ky_co_link(self):
        response = self.client.get('/dang-nhap')
        self.assertContains(response, 'Đăng nhập hệ thống')
        self.assertContains(response, 'Website quản lý bán sỉ quần áo')
        self.assertContains(response, '<label for="id_ten_dang_nhap">Tên đăng nhập</label>', html=True)
        self.assertContains(response, '<label for="id_mat_khau">Mật khẩu</label>', html=True)
        self.assertContains(response, 'placeholder="Tên đăng nhập, email hoặc số điện thoại"')
        self.assertContains(response, '<a href="/dang-ky">Đăng ký khách sỉ</a>', html=True)

    def test_layout_khach_ten_hang_tu_du_lieu_va_menu_chua_co_khong_link(self):
        self.client.force_login(NguoiDung.objects.get(ten_dang_nhap='cuahangb'))
        response = self.client.get('/san-pham')
        self.assertTemplateUsed(response, 'congkhachhang/layout.html')
        self.assertContains(response, 'Cửa hàng B · Hạng Bạc')
        self.assertNotContains(response, '<aside')
        items = MenuKhachParser(response.content.decode()).items
        self.assertEqual([attrs['data-menu-khach'] for _, attrs in items], ['san_pham', 'gio_hang', 'don_hang', 'cong_no'])
        # Người 2 bật KH-02, KH-04, KH-05 (lát 2.1–2.6); Công nợ (4.3) vẫn mờ, không link.
        that = {'san_pham': '/san-pham', 'gio_hang': '/gio-hang', 'don_hang': '/don-hang'}
        for tag, attrs in items:
            if attrs['data-menu-khach'] in that:
                self.assertEqual(tag, 'a')
                self.assertEqual(attrs['href'], that[attrs['data-menu-khach']])
            else:
                self.assertEqual(tag, 'span')
                self.assertEqual(attrs['aria-disabled'], 'true')
                self.assertIn('chua-co', attrs['class'].split())
                self.assertNotIn('href', attrs)
        html = response.content.decode()
        labels = ['>Sản phẩm<', '>Giỏ hàng<', '>Đơn hàng của tôi<', '<span>Công nợ</span>']
        positions = [html.index(label) for label in labels]
        self.assertEqual(positions, sorted(positions))
        # Đổi dữ liệu trong CSDL test để chứng minh thanh trên không ghi cứng B/Bạc.
        b = KhachHang.objects.get(ten_dang_nhap='cuahangb')
        b.ten_cua_hang = 'Cửa hàng kiểm tra'
        b.hang_khach_hang.ten_hang = 'Hạng kiểm tra'
        b.hang_khach_hang.save(update_fields=['ten_hang'])
        b.save(update_fields=['ten_cua_hang'])
        response = self.client.get('/san-pham')
        self.assertContains(response, 'Cửa hàng kiểm tra · Hạng Hạng kiểm tra')
