"""Lát 7.3 – UC24 Xem Dashboard, NB-05 (Hình 6.10).

TC29: Đối chiếu Dashboard với báo cáo cùng kỳ -> Các chỉ tiêu cùng kỳ khớp nhau.
So thẻ (số đầy đủ dưới thẻ) với bảng của trang báo cáo UC23 cùng kỳ trên màn hình, và số đơn theo trạng thái, doanh thu
6 tháng với SQL viết tay.
"""
import os
import re
import secrets
from datetime import date, timedelta
from html import unescape
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.db import connection
from django.test import TestCase
from django.utils import timezone

from m1_tai_khoan.models import NguoiDung
from m3_ban_hang.choices import TrangThaiDonHang

from .test_71_bao_cao import bang, tien


def the(html):
    # Số đầy đủ dưới từng thẻ chỉ số.
    return {k: unescape(re.sub(r'<[^>]+>', '', v)).strip() for k, v in
            re.findall(r'data-chi-so="(\w+)".*?<small class="so-day-du">(.*?)</small>', html, re.S)}


class Dashboard73Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        self.client.force_login(NguoiDung.objects.get(ten_dang_nhap='ketoan_mai'))
        self.hom_nay = timezone.localdate()

    def get(self, url, **tham_so):
        r = self.client.get(url, tham_so)
        self.assertEqual(r.status_code, 200, url)
        return r.content.decode()

    def sql(self, cau, tham_so=()):
        with connection.cursor() as cur:
            cur.execute(cau, tham_so)
            return cur.fetchall()

    def test_quyen_dung_tac_nhan_uc24(self):
        for ten, ma in (('ketoan_mai', 200), ('ketoan_ha', 200), ('qtv', 200), ('banhang', 403), ('kho', 403),
                        ('cuahangb', 403)):
            self.client.force_login(NguoiDung.objects.get(ten_dang_nhap=ten))
            self.assertEqual(self.client.get('/noi-bo/dashboard').status_code, ma, ten)
        self.client.logout()
        self.assertEqual(self.client.get('/noi-bo/dashboard').status_code, 302)

    def kiem_khop_bao_cao(self, tham_so, ngay_chot):
        html = self.get('/noi-bo/dashboard', **tham_so)
        t = the(html)
        kq = {r[0]: r[1] for r in bang(self.get('/noi-bo/bao-cao/ket-qua-kinh-doanh', **tham_so))}
        self.assertEqual(t['doanh_thu_thuan'], kq['Doanh thu thuần'], tham_so)
        self.assertEqual(t['loi_nhuan_gop'], kq['Lợi nhuận gộp'], tham_so)
        self.assertEqual(t['ket_qua'], kq['Kết quả kinh doanh'], tham_so)
        cn = bang(self.get('/noi-bo/bao-cao/cong-no', ngay_chot=ngay_chot))
        qua_han = sum(int(r[7].replace('.', '').replace(' đ', '')) for r in cn[:-1] if len(r) > 8 and r[8].startswith('Quá hạn'))
        self.assertEqual(t['tong_du_no'], cn[-1][7], tham_so)
        self.assertEqual(t['no_qua_han'], tien(qua_han), tham_so)
        tk = bang(self.get('/noi-bo/bao-cao/ton-kho', ngay_chot=ngay_chot))
        self.assertEqual(t['gia_tri_ton'], tk[-1][4], tham_so)
        self.assertRegex(html, r'Dữ liệu tại \d{2}:\d{2} \d{2}/\d{2}/\d{4}')
        return html

    def test_tc29_the_khop_bao_cao_cung_ky(self):
        # Kỳ mặc định: tháng hiện tại, ngày chốt công nợ/tồn = hôm nay.
        html = self.kiem_khop_bao_cao({'loai_ky': 'thang', 'so_ky': self.hom_nay.month, 'nam': self.hom_nay.year},
                                      self.hom_nay)
        self.assertEqual(the(html), the(self.get('/noi-bo/dashboard')))  # Mở lần đầu = tháng hiện tại.
        self.assertIn(f'Dashboard – Tháng {self.hom_nay:%m/%Y}', html)
        self.assertGreater(int(the(html)['gia_tri_ton'].replace('.', '').replace(' đ', '')), 0)
        # Năm hiện tại và tháng trước (ngày chốt = cuối tháng trước).
        self.kiem_khop_bao_cao({'loai_ky': 'nam', 'nam': self.hom_nay.year}, self.hom_nay)
        cuoi_thang_truoc = self.hom_nay.replace(day=1) - timedelta(days=1)
        self.kiem_khop_bao_cao({'loai_ky': 'thang', 'so_ky': cuoi_thang_truoc.month, 'nam': cuoi_thang_truoc.year},
                               cuoi_thang_truoc)
        # UC24 b2: có thẻ nợ quá hạn riêng. UC24 b4: bấm từng thẻ mở báo cáo UC23 tương ứng cùng kỳ.
        lien_ket = dict(re.findall(r'<a class="the" data-chi-so="(\w+)" href="([^"]+)"', html))
        ky = f'loai_ky=thang&amp;so_ky={self.hom_nay.month}&amp;nam={self.hom_nay.year}'
        cong_no = f'/noi-bo/bao-cao/cong-no?ngay_chot={self.hom_nay:%Y-%m-%d}'
        self.assertEqual(lien_ket, {
            'doanh_thu_thuan': f'/noi-bo/bao-cao/ket-qua-kinh-doanh?{ky}',
            'loi_nhuan_gop': f'/noi-bo/bao-cao/ket-qua-kinh-doanh?{ky}',
            'ket_qua': f'/noi-bo/bao-cao/ket-qua-kinh-doanh?{ky}',
            'tong_du_no': cong_no, 'no_qua_han': cong_no,
            'gia_tri_ton': f'/noi-bo/bao-cao/ton-kho?ngay_chot={self.hom_nay:%Y-%m-%d}'})
        for url in set(lien_ket.values()):
            self.assertEqual(self.client.get(unescape(url)).status_code, 200, url)
        # Thẻ mở báo cáo cùng kỳ: số trên báo cáo mở từ thẻ trùng số trên thẻ.
        kq = {r[0]: r[1] for r in bang(self.get(unescape(lien_ket['doanh_thu_thuan'])))}
        self.assertEqual(kq['Doanh thu thuần'], the(html)['doanh_thu_thuan'])

    def test_so_don_du_9_trang_thai(self):
        html = self.get('/noi-bo/dashboard')
        dong = dict(re.findall(r'<tr data-trang-thai="(\w+)"><td>.*?</td><td class="so-tien[^"]*">(\d+)</td>', html, re.S))
        self.assertEqual(list(dong), list(TrangThaiDonHang.values))  # Đủ 9, đúng thứ tự Bảng 4.36.
        self.assertEqual(len(dong), 9)
        dau = self.hom_nay.replace(day=1)
        dem = dict(self.sql("SELECT trang_thai, COUNT(*) FROM don_hang WHERE trang_thai <> 'HOAN_THANH' GROUP BY 1"))
        dem['HOAN_THANH'] = self.sql(
            "SELECT COUNT(*) FROM don_hang WHERE trang_thai = 'HOAN_THANH' AND "
            "(ngay_giao_thanh_cong AT TIME ZONE 'Asia/Ho_Chi_Minh')::date BETWEEN %s AND %s",
            [dau, self.hom_nay])[0][0]
        self.assertEqual({k: int(v) for k, v in dong.items()}, {m: dem.get(m, 0) for m in TrangThaiDonHang.values})
        self.assertIn('0', dong.values())  # Có trạng thái 0 đơn vẫn hiện.
        self.assertIn('Hoàn thành (tháng)', html)

    def test_bieu_do_doanh_thu_6_thang_khop_sql(self):
        html = self.get('/noi-bo/dashboard')
        cot = re.findall(r'<div class="cot-bieu-do" title="([^"]*)">.*?<span class="nhan-cot">(T\d+)</span>', html, re.S)
        self.assertEqual(len(cot), 6)
        thang = [date(self.hom_nay.year + (self.hom_nay.month - 1 - i) // 12, (self.hom_nay.month - 1 - i) % 12 + 1, 1)
                 for i in range(5, -1, -1)]
        self.assertEqual([n for _, n in cot], [f'T{t.month}' for t in thang])
        sql = dict(self.sql("""SELECT to_char(ngay_ghi_nhan, 'YYYY-MM'), SUM(doanh_thu - chiet_khau - hang_tra_lai)
                               FROM but_toan_ghi_nhan WHERE ngay_ghi_nhan >= %s GROUP BY 1""", [thang[0]]))
        self.assertEqual([gt for gt, _ in cot], [tien(sql.get(f'{t:%Y-%m}', 0)) for t in thang])
        self.assertIn('Doanh thu thuần 6 tháng (triệu đồng)', html)

    def test_ky_khong_phat_sinh_va_menu(self):
        t = the(self.get('/noi-bo/dashboard', loai_ky='nam', nam=2001))
        self.assertEqual((t['doanh_thu_thuan'], t['loi_nhuan_gop'], t['ket_qua']), (tien(0), tien(0), tien(0)))
        html = self.get('/noi-bo/dashboard')
        self.assertIn('href="/noi-bo/dashboard"', html)
        self.assertNotIn('Chỉ dùng số liệu đã ghi nhận khi giao thành công', html)
        self.assertIn('Làm mới', html)
        self.assertIn('Top sản phẩm', html)
