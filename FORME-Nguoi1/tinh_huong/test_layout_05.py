"""Layout 0.5: nguyên tắc Bảng 6.1; mục menu theo Hình 6.6–6.10/Bảng 6.3."""
import os
import secrets
from html.parser import HTMLParser
from io import StringIO
from unittest.mock import patch

from django.contrib.messages import constants
from django.contrib.messages.storage.base import Message
from django.core.management import call_command
from django.template.loader import render_to_string
from django.test import Client, RequestFactory, TestCase

from apigateway.templatetags.forme import mau_trang_thai, tien
from m1_tai_khoan.models import NguoiDung
from m3_ban_hang.models import DonHang, GiuHang
from m4_kho_giao_hang.models import PhieuKiemKe
from m6_hau_ban_hang.models import DeNghiHoanTien


class MenuParser(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.items = []
        self.menu_depth = 0
        self.menu_tag = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'data-menu' in attrs:
            attrs['nhan'] = ''
            self.items.append((tag, attrs))
            self.menu_depth = 1
            self.menu_tag = tag
        elif tag == 'span' and self.menu_depth:
            self.menu_depth += 1

    def handle_data(self, data):
        if self.menu_depth == 2 or (self.menu_depth == 1 and self.menu_tag == 'a'):
            self.items[-1][1]['nhan'] += data

    def handle_endtag(self, tag):
        if tag == 'span' and self.menu_depth:
            self.menu_depth -= 1
        elif tag == 'a' and self.menu_tag == 'a':
            self.menu_depth = 0


class Layout05Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def client_cua(self, ten):
        c = Client()
        c.force_login(NguoiDung.objects.get(ten_dang_nhap=ten))
        return c

    def test_menu_dung_vai_tro_va_khong_link_man_hinh_chua_co(self):
        # Kỳ vọng viết độc lập với cấu hình menu, đối chiếu từng vai trò RPN3.
        bao_cao = ['dashboard', 'bc_doanh_thu', 'bc_cong_no', 'bc_ton_kho', 'bc_ket_qua']
        cases = [
            ('banhang', '/noi-bo/ban-hang/ngoai-le', ['ngoai_le', 'giao_hang', 'yeu_cau', 'tra_cuu_ton']),
            ('kho', '/noi-bo/kho/xuat-kho', ['xuat_kho', 'nhap_thanh_pham', 'nhan_hang', 'kiem_ke', 'tra_cuu_ton']),
            ('ketoan_mai', '/noi-bo/tai-chinh/cong-no', ['ghi_thu', 'cong_no', 'hoan_tien', 'chi_phi'] + bao_cao),
            ('ketoan_ha', '/noi-bo/tai-chinh/cong-no', ['ghi_thu', 'cong_no', 'hoan_tien', 'chi_phi'] + bao_cao),
            ('qtv', '/noi-bo/dashboard', ['san_pham', 'bang_gia', 'chinh_sach', 'nguoi_dung'] + bao_cao),
        ]
        nhan_bao_cao = ['Dashboard', 'Báo cáo doanh thu', 'Báo cáo công nợ', 'Báo cáo tồn kho', 'Kết quả kinh doanh']
        nhan_theo_ten = {
            'banhang': ['Đơn ngoại lệ', 'Giao hàng', 'Yêu cầu hủy/trả/đổi', 'Tra cứu tồn kho'],
            'kho': ['Chờ xuất kho', 'Nhập thành phẩm', 'Nhận hàng trả', 'Kiểm kê', 'Tra cứu tồn kho'],
            'ketoan_mai': ['Ghi nhận thu', 'Công nợ khách hàng', 'Đề nghị hoàn tiền', 'Chi phí'] + nhan_bao_cao,
            'ketoan_ha': ['Ghi nhận thu', 'Công nợ khách hàng', 'Đề nghị hoàn tiền', 'Chi phí'] + nhan_bao_cao,
            'qtv': ['Danh mục, sản phẩm', 'MOQ và bậc giá', 'Chính sách hạng', 'Người dùng, phân quyền'] + nhan_bao_cao,
        }
        for ten, path, expected in cases:
            with self.subTest(tai_khoan=ten):
                response = self.client_cua(ten).get(path)
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, 'trangquantri/layout.html')
                items = MenuParser(response.content.decode()).items
                self.assertEqual([attrs['data-menu'] for _, attrs in items], expected)
                self.assertEqual([attrs['nhan'].strip() for _, attrs in items], nhan_theo_ten[ten])
                self.assertNotContains(response, 'data-menu="doi_soat"')
                if ten == 'banhang':
                    self.assertContains(response, '<h2 id="menu-nhom-1">Hàng đợi bán hàng</h2>', html=True)
                else:
                    self.assertNotContains(response, '<h2 id="menu-nhom-')
                for tag, attrs in items:
                    if ten == 'qtv' and attrs['data-menu'] in {'san_pham', 'bang_gia', 'chinh_sach', 'nguoi_dung'}:
                        self.assertEqual(tag, 'a')
                        self.assertEqual(attrs['href'], '/noi-bo/quan-tri/' + {'san_pham': 'san-pham', 'bang_gia': 'bang-gia', 'chinh_sach': 'chinh-sach-hang', 'nguoi_dung': 'nguoi-dung'}[attrs['data-menu']])
                    elif ten == 'banhang' and attrs['data-menu'] in {'ngoai_le', 'yeu_cau'}:
                        # Người 2: NB-01 Đơn ngoại lệ (4.4) và Yêu cầu hủy/trả/đổi (5.1) đã có màn hình thật.
                        self.assertEqual(tag, 'a')
                        self.assertEqual(attrs['href'], {'ngoai_le': '/noi-bo/ban-hang/ngoai-le', 'yeu_cau': '/noi-bo/ban-hang/yeu-cau'}[attrs['data-menu']])
                    else:
                        self.assertEqual(tag, 'span')
                        self.assertEqual(attrs['aria-disabled'], 'true')
                        self.assertNotIn('href', attrs)
                self.assertContains(response, 'Làm ở lát')
                self.assertNotContains(response, '<select')
                self.assertContains(response, 'csrfmiddlewaretoken')

    def test_ten_nguoi_dung_thuc_va_noi_dung_trang_tam(self):
        response = self.client_cua('ketoan_mai').get('/noi-bo/tai-chinh/cong-no')
        self.assertContains(response, 'Kế toán: Phạm Thị Mai')
        self.assertContains(response, 'NB-03 – làm ở lát 4.3')
        self.assertNotContains(response, '<table')
        self.assertNotContains(response, '6.000.000')
        response = self.client_cua('ketoan_ha').get('/noi-bo/tai-chinh/cong-no')
        self.assertContains(response, 'Kế toán: Lê Thu Hà')

    def test_khach_khong_co_menu_noi_bo_va_noi_bo_403(self):
        c = self.client_cua('cuahangb')
        response = c.get('/san-pham')
        self.assertTemplateUsed(response, 'congkhachhang/layout.html')
        self.assertEqual(MenuParser(response.content.decode()).items, [])
        self.assertNotContains(response, '<aside')
        self.assertEqual(c.get('/noi-bo').status_code, 403)
        self.assertEqual(c.get('/noi-bo/dashboard').status_code, 403)
        self.assertEqual(c.get('/noi-bo/tai-chinh/cong-no').status_code, 403)

    def test_dashboard_dung_quyen_rpn3_bang_6_2(self):
        for ten, expected in [('ketoan_mai', 200), ('qtv', 200), ('banhang', 403), ('kho', 403)]:
            with self.subTest(tai_khoan=ten):
                self.assertEqual(self.client_cua(ten).get('/noi-bo/dashboard').status_code, expected)

    def test_mau_theo_enum_va_nhan_tu_get_display(self):
        cases = [
            (DonHang(trang_thai='DA_XUAT'), 'don_hang', 'info', 'Đã xuất kho'),
            (GiuHang(trang_thai='DA_XUAT'), 'giu_hang', 'ok', 'Đã xuất'),
            (PhieuKiemKe(trang_thai='DA_DUYET'), 'phieu_kiem_ke', 'ok', 'Đã duyệt'),
            (DeNghiHoanTien(trang_thai='DA_DUYET'), 'de_nghi_hoan_tien', 'info', 'Đã duyệt'),
            (DonHang(trang_thai_tt='DA_HOAN'), 'don_hang_tt', 'off', 'Đã hoàn tiền'),
            (DeNghiHoanTien(trang_thai='DA_HOAN'), 'de_nghi_hoan_tien', 'ok', 'Đã hoàn'),
        ]
        for obj, nhom, mau, nhan in cases:
            field = 'trang_thai_tt' if nhom == 'don_hang_tt' else 'trang_thai'
            ma = getattr(obj, field)
            label = getattr(obj, f'get_{field}_display')()
            self.assertEqual(label, nhan)
            self.assertEqual(mau_trang_thai(ma, nhom), mau)
            html = render_to_string('thanh_phan/nhan_trang_thai.html', {'ma': ma, 'nhom': nhom, 'nhan': label})
            self.assertIn(f'class="nhan {mau}"', html)
            self.assertIn(nhan, html)
        self.assertEqual(mau_trang_thai('QUA_HAN'), 'bad')
        self.assertEqual(mau_trang_thai('CHO_THANH_TOAN'), 'warn')
        self.assertEqual(tien(10820000), '10.820.000 đ')
        self.assertEqual(tien(-2000000), '-2.000.000 đ')
        self.assertEqual(tien(None), '')

    def test_thong_bao_va_hop_thoai_co_csrf_thoat_html(self):
        html = render_to_string('thanh_phan/thong_bao.html', {
            'messages': [Message(constants.ERROR, '<script>nhap</script>'), Message(constants.SUCCESS, 'Thành công')],
            'DEFAULT_MESSAGE_LEVELS': constants.DEFAULT_LEVELS,
        })
        self.assertIn('notice bad', html)
        self.assertIn('notice ok', html)
        self.assertNotIn('<script>nhap</script>', html)
        self.assertIn('&lt;script&gt;', html)
        request = RequestFactory().get('/')
        request.user = NguoiDung.objects.get(ten_dang_nhap='kho')
        html = render_to_string('thanh_phan/xac_nhan.html', {
            'ma_hop_thoai': 'kiem-thu', 'duong_dan': '/hanh-dong-kiem-thu',
            'tieu_de': 'Xác nhận', 'noi_dung': '<script>nhap</script>',
        }, request=request)
        self.assertIn('<dialog', html)
        self.assertIn('method="post"', html)
        self.assertIn('csrfmiddlewaretoken', html)
        self.assertIn('btn danger', html)
        self.assertNotIn('<script>nhap</script>', html)
