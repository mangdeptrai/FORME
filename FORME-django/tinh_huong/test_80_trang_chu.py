"""Lỗi trang chủ trắng (GIAO-VIEC 8-dong Phần 0): "/" chỉ có logo FORME, không có link.

RPN3 không có màn hình trang chủ riêng; UC02 b5 "cấp giao diện theo vai trò" (docs/03 mục 3.8). Mong đợi: "/" chưa đăng
nhập -> 302 về KH-01 /dang-nhap; đã đăng nhập -> 302 về đúng trang đích mà đăng nhập chuyển tới cho vai trò đó.
Rà thêm: không trang GET nào trong docs/03 chỉ có khung layout mà vùng nội dung trống.
"""
import os
import re
import secrets
from html import unescape
from io import StringIO
from unittest.mock import patch

from django.core.cache import cache
from django.core.management import call_command
from django.test import Client, TestCase

from m1_tai_khoan.models import NguoiDung

from .test_82_doi_chieu import VAI_TRO, doc_bang_uc

DICH = {'cuahangb': '/san-pham', 'banhang': '/noi-bo/ban-hang/ngoai-le', 'kho': '/noi-bo/kho/xuat-kho',
        'ketoan_mai': '/noi-bo/tai-chinh/cong-no', 'qtv': '/noi-bo/dashboard'}  # docs/03 mục 3.8.


class TrangChu80Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.mat_khau = secrets.token_urlsafe(24)
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': cls.mat_khau}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        cache.clear()

    def test_chua_dang_nhap_ve_kh01(self):
        r = self.client.get('/')
        self.assertRedirects(r, '/dang-nhap')

    def test_moi_vai_tro_ve_dung_trang_dich_nhu_dang_nhap(self):
        for ten, dich in DICH.items():
            # Đi qua form đăng nhập thật để lấy đích của FormDangNhap, rồi so với "/".
            c = Client()
            r = c.post('/dang-nhap', {'ten_dang_nhap': ten, 'mat_khau': self.mat_khau})
            self.assertRedirects(r, dich, msg_prefix=ten)
            r = c.get('/')
            self.assertRedirects(r, dich, msg_prefix=ten)
            # Logo FORME trên layout trỏ về "/" -> về đúng trang của vai trò.
            html = c.get(dich).content.decode()
            self.assertRegex(html, r'<a class="brand" href="/"', ten)

    def test_phai_doi_mat_khau_thi_ve_doi_mat_khau(self):
        u = NguoiDung.objects.get(ten_dang_nhap='kho')
        NguoiDung.objects.filter(pk=u.pk).update(phai_doi_mat_khau=True)
        self.client.force_login(u)
        self.assertRedirects(self.client.get('/'), '/doi-mat-khau')

    def test_khong_trang_nao_chi_co_khung_layout(self):
        # Mọi đường dẫn GET trong docs/03 không có tham số, mở bằng vai trò được phép, trả 200: vùng <main> phải có
        # tiêu đề h1 và nội dung chữ.
        duoc = {'/noi-bo/ban-hang': 'ban_hang', '/noi-bo/kho': 'kho', '/noi-bo/ton-kho': 'kho',
                '/noi-bo/tai-chinh': 'ke_toan', '/noi-bo/quan-tri': 'quan_tri', '/noi-bo/dashboard': 'ke_toan',
                '/noi-bo/bao-cao': 'ke_toan'}
        may = {}
        trong, da_xem = [], []
        for uc, duong_dan, _, _ in doc_bang_uc():
            for phuong_thuc, p in duong_dan:
                if phuong_thuc != 'GET' or '{' in p or p.startswith('/tich-hop'):
                    continue
                vai = next((v for k, v in duoc.items() if p.startswith(k)), None)
                vai = vai or ('khach' if not p.startswith(('/dang-', '/noi-bo')) else None)
                if vai not in may:
                    may[vai] = Client()
                    if vai:
                        may[vai].force_login(NguoiDung.objects.get(ten_dang_nhap=VAI_TRO[vai]))
                r = may[vai].get(p)
                if r.status_code != 200 or 'text/html' not in r.get('Content-Type', ''):
                    continue
                html = r.content.decode()
                main = re.search(r'<main[^>]*>(.*?)</main>', html, re.S)
                noi_dung = main.group(1) if main else html
                chu = unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', noi_dung))).strip()
                da_xem.append(p)
                if p == '/doi-mat-khau':
                    # UC03 là hộp thoại (docs/03): vùng main có tiêu đề UC03 và "Về trang chủ", form nằm trong <dialog> tự mở.
                    self.assertIn('<h1>Đổi mật khẩu</h1>', noi_dung)
                    self.assertRegex(html, r'<dialog id="doi-mat-khau"[^>]*data-tu-mo')
                    self.assertIn('name="cu"', html)
                    continue
                if '<h1' not in noi_dung or len(chu) < 30:
                    trong.append(f'{uc} {p} ({vai}): "{chu[:60]}"')
        self.assertGreater(len(da_xem), 25)
        self.assertEqual(trong, [], '\n'.join(trong))
