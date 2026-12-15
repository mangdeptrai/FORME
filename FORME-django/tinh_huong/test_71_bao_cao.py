"""Lát 7.1 – UC23.1 doanh thu, UC23.2 công nợ, UC23.3 tồn kho (Bảng 2.29). Lát 7.2 – UC23.4 (Bảng 2.30), xuất file.

Kiểm chứng bằng SQL viết tay trong tinh_huong/sql/7_*.sql (chạy được bằng psql với -v ten=gia_tri), so với bảng trên
màn hình (đọc HTML), không so với chính BaoCaoCtrl.
TC28: Lập báo cáo tồn tại một ngày trước khi giá vốn thay đổi -> Dùng giá vốn bình quân sau dòng nhập cuối cùng trước
      ngày chốt.
UC23.4 A1: Kỳ không có phát sinh -> các chỉ tiêu bằng 0. A2: Có đơn Hoàn thành thiếu phiếu xuất -> đánh dấu báo cáo
      chưa đầy đủ, liệt kê đơn lỗi. A3: Lọc theo khách hoặc danh mục -> chỉ đến lợi nhuận gộp, dòng Chi phí và Kết quả
      kinh doanh để trống kèm ghi chú "chỉ tính cho toàn doanh nghiệp".
"""
from pathlib import PureWindowsPath
import os
import re
import secrets
from datetime import timedelta
from decimal import Decimal
from html import unescape
from io import BytesIO, StringIO
from pathlib import Path
from unittest.mock import patch

from django.core.management import call_command
from django.db import connection
from django.test import TestCase
from django.utils import timezone

from m1_tai_khoan.models import KhachHang, NguoiDung
from m4_kho_giao_hang.dieu_khien import KhoCtrl

THU_MUC_SQL = Path(__file__).parent / 'sql'


def tien(v):
    return f'{int(v):,}'.replace(',', '.') + ' đ'


def so(v):
    return f'{int(v):,}'.replace(',', '.')


def chay_sql(ten_file, **tham_so):
    # Đọc file SQL viết tay, đổi biến psql :'ten' thành tham số psycopg rồi chạy trên CSDL test.
    cau = (THU_MUC_SQL / ten_file).read_text(encoding='utf-8')
    cau = re.sub(r"--[^\n]*", '', cau)
    cau = re.sub(r":'(\w+)'", r'%(\1)s', cau).strip().rstrip(';')
    with connection.cursor() as cur:
        cur.execute(cau, tham_so)
        return cur.fetchall()


def bang(html):
    # Đọc bảng báo cáo trên màn hình: danh sách dòng, mỗi dòng là danh sách chữ trong ô.
    than = re.search(r'<tbody>(.*?)</tbody>', html, re.S).group(1)
    ket_qua = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', than, re.S):
        ket_qua.append([unescape(re.sub(r'<[^>]+>', '', o)).strip() for o in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)])
    return ket_qua


class BaoCaoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        self.kt = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        self.client.force_login(self.kt)
        self.hom_nay = timezone.localdate()

    def xem(self, loai, **tham_so):
        r = self.client.get(f'/noi-bo/bao-cao/{loai}', tham_so)
        self.assertEqual(r.status_code, 200)
        return r.content.decode()

    # ------------------------------------------------------------------ Phân quyền
    def test_chi_ke_toan_va_quan_tri_duoc_xem(self):
        for ten, ma in (('ketoan_mai', 200), ('qtv', 200), ('banhang', 403), ('kho', 403), ('cuahangb', 403)):
            self.client.force_login(NguoiDung.objects.get(ten_dang_nhap=ten))
            for loai in ('doanh-thu', 'cong-no', 'ton-kho', 'ket-qua-kinh-doanh'):
                self.assertEqual(self.client.get(f'/noi-bo/bao-cao/{loai}').status_code, ma, (ten, loai))
                self.assertEqual(self.client.get(f'/noi-bo/bao-cao/{loai}/xuat', {'dinhDang': 'xlsx'}).status_code,
                                 ma, (ten, loai, 'xuat'))
        self.client.logout()
        self.assertEqual(self.client.get('/noi-bo/bao-cao/doanh-thu').status_code, 302)

    def test_menu_ke_toan_co_bon_bao_cao(self):
        html = self.xem('doanh-thu')
        for url in ('doanh-thu', 'cong-no', 'ton-kho', 'ket-qua-kinh-doanh'):
            self.assertIn(f'href="/noi-bo/bao-cao/{url}"', html)
        self.assertIn('Dữ liệu tại', html)

    # ------------------------------------------------------------------ UC23.1
    def test_doanh_thu_theo_ngay_khop_sql(self):
        tu, den = self.hom_nay - timedelta(days=30), self.hom_nay
        sql = chay_sql('7_1_doanh_thu_theo_ngay.sql', tu_ngay=tu, den_ngay=den)
        self.assertTrue(sql)  # Dữ liệu mẫu có ba đơn đã giao trong tuần trước.
        man_hinh = bang(self.xem('doanh-thu', tu_ngay=tu, den_ngay=den, nhom='ngay'))
        mong_doi = [[f'{n:%d/%m/%Y}', tien(a), tien(b), tien(c), tien(d), tien(e)] for n, a, b, c, d, e in sql]
        self.assertEqual(man_hinh[:-1], mong_doi)
        tong = [sum(r[i] for r in sql) for i in range(1, 6)]
        self.assertEqual(man_hinh[-1], ['Tổng cộng'] + [tien(x) for x in tong])

    def test_doanh_thu_theo_san_pham_khop_sql(self):
        tu, den = self.hom_nay - timedelta(days=30), self.hom_nay
        sql = chay_sql('7_1_doanh_thu_theo_san_pham.sql', tu_ngay=tu, den_ngay=den)
        self.assertTrue(sql)
        man_hinh = bang(self.xem('doanh-thu', tu_ngay=tu, den_ngay=den, nhom='san_pham'))[:-1]
        self.assertEqual([[r[0].split(' – ')[0]] + r[1:] for r in man_hinh],
                         [[ma, tien(dt), tien(ck), tien(0), tien(dtt), tien(gv)] for ma, dt, ck, dtt, gv in sql])

    def test_doanh_thu_du_5_cach_xem_va_theo_hang_khach_khop_sql(self):
        tu, den = self.hom_nay - timedelta(days=30), self.hom_nay
        html = self.xem('doanh-thu', tu_ngay=tu, den_ngay=den)
        self.assertIn('Xem theo', html)
        for ma, ten in (('ngay', 'Ngày'), ('thang', 'Tháng'), ('hang', 'Hạng khách'), ('san_pham', 'Sản phẩm'),
                        ('danh_muc', 'Danh mục')):
            self.assertIn(f'<option value="{ma}"', html)
            self.assertIn(f'<th>{ten}</th>', self.xem('doanh-thu', tu_ngay=tu, den_ngay=den, nhom=ma))
        # SQL viết tay: theo hạng khách áp dụng của đơn, lấy từ but_toan_ghi_nhan (UC23.1 b2).
        with connection.cursor() as cur:
            cur.execute("""SELECT d.ma_hang_ap_dung, SUM(b.doanh_thu), SUM(b.chiet_khau), SUM(b.hang_tra_lai),
                                  SUM(b.doanh_thu - b.chiet_khau - b.hang_tra_lai), SUM(b.gia_von)
                           FROM but_toan_ghi_nhan b JOIN don_hang d ON d.id = b.don_hang_id
                           WHERE b.ngay_ghi_nhan BETWEEN %s AND %s GROUP BY 1 ORDER BY 1""", [tu, den])
            sql = cur.fetchall()
        self.assertTrue(sql)
        man_hinh = bang(self.xem('doanh-thu', tu_ngay=tu, den_ngay=den, nhom='hang'))
        self.assertEqual(man_hinh[:-1], [[h] + [tien(x) for x in r] for h, *r in sql])

    def test_ghi_chu_chiet_khau_theo_dong(self):
        tu, den = self.hom_nay - timedelta(days=30), self.hom_nay
        chu = ('Chiết khấu tính theo từng dòng (UC23.1); tổng có thể lệch vài đồng do làm tròn so với báo cáo '
               'theo ngày/tháng lấy từ sổ ghi nhận')
        for nhom in ('san_pham', 'danh_muc'):
            self.assertIn(chu, self.xem('doanh-thu', tu_ngay=tu, den_ngay=den, nhom=nhom))
        for nhom in ('ngay', 'thang', 'hang'):
            self.assertNotIn(chu, self.xem('doanh-thu', tu_ngay=tu, den_ngay=den, nhom=nhom))

    def test_a1_ky_khong_co_du_lieu_hien_so_0(self):
        html = self.xem('doanh-thu', tu_ngay='2001-01-01', den_ngay='2001-01-31', nhom='ngay')
        self.assertIn('Không có dữ liệu trong kỳ; các chỉ tiêu bằng 0.', html)
        self.assertEqual(bang(html)[-1], ['Tổng cộng'] + [tien(0)] * 5)
        self.assertEqual(bang(self.xem('cong-no', ngay_chot='2001-01-31'))[-1][7], tien(0))

    # ------------------------------------------------------------------ UC23.2
    def test_cong_no_tai_ngay_chot_khop_sql(self):
        for lui in (0, 2, 4, 6, 8):
            d = self.hom_nay - timedelta(days=lui)
            sql = chay_sql('7_1_cong_no.sql', ngay_chot=d)
            man_hinh = bang(self.xem('cong-no', ngay_chot=d))
            dong = man_hinh[:-1] if sql else []
            self.assertEqual([(r[0], r[1], r[7]) for r in dong], [(a, b, tien(c)) for a, b, c in sql], d)
            self.assertEqual(man_hinh[-1][7], tien(sum((r[2] for r in sql), Decimal(0))), d)

    def test_a2_cong_no_lech_danh_dau_can_doi_soat(self):
        html = self.xem('cong-no', ngay_chot=self.hom_nay)
        self.assertNotIn('cần đối soát', html)
        # Dàn dựng trên CSDL test: số dư đang lưu của một khoản lệch với phép tính từ giao dịch.
        with connection.cursor() as cur:
            cur.execute("UPDATE khoan_phai_thu SET so_du = so_du + 1000 WHERE id = (SELECT MIN(id) FROM khoan_phai_thu)")
        self.assertIn('Báo cáo cần đối soát', self.xem('cong-no', ngay_chot=self.hom_nay))

    # ------------------------------------------------------------------ UC23.3, TC28
    def test_tc28_ton_kho_ngay_truoc_khi_gia_von_doi(self):
        kho = KhoCtrl(NguoiDung.objects.get(ten_dang_nhap='kho'))
        hom_qua = self.hom_nay - timedelta(days=1)
        truoc = {sku: (sl, gv) for sku, sl, gv in chay_sql('7_1_ton_kho.sql', ngay_chot=hom_qua)}
        sl_den, gv_den = truoc['AO-A-DEN-M']
        self.assertEqual(gv_den, Decimal('70000.00'))  # Dòng nhập mẫu 10 ngày trước: 70.000 đ.
        # Hôm nay nhập 20 áo đen giá 80.000 -> giá vốn bình quân hiện tại đổi.
        phieu = kho.taoPhieuNhap()
        kho.xacNhanNhapKho(phieu.ma_phieu, [{'sku': 'AO-A-DEN-M', 'so_luong': 20, 'gia_von_don_vi': '80000'}])
        bc_hom_qua = {r[0]: r for r in bang(self.xem('ton-kho', ngay_chot=hom_qua))[:-1]}
        # Kết quả mong đợi TC28: giá vốn bình quân sau dòng nhập cuối cùng trước ngày chốt (70.000), không phải giá
        # vốn hiện tại; số lượng tại hôm qua chưa gồm 20 áo vừa nhập.
        self.assertEqual(bc_hom_qua['AO-A-DEN-M'][2:5], [so(sl_den), tien(70000), tien(sl_den * 70000)])
        self.assertEqual(len(bc_hom_qua['AO-A-DEN-M']), 5)  # Ngày chốt không phải hôm nay: không có cột giữ, khả dụng.
        bc_nay = {r[0]: r for r in bang(self.xem('ton-kho', ngay_chot=self.hom_nay))[:-1]}
        gv_moi = (sl_den * 70000 + 20 * 80000) / Decimal(sl_den + 20)
        self.assertEqual(bc_nay['AO-A-DEN-M'][2], so(sl_den + 20))
        self.assertEqual(bc_nay['AO-A-DEN-M'][3], tien(gv_moi.quantize(Decimal(1))))
        self.assertEqual(len(bc_nay['AO-A-DEN-M']), 7)  # Hôm nay: thêm tồn đã giữ, tồn khả dụng.
        for d in (hom_qua, self.hom_nay, self.hom_nay - timedelta(days=11)):
            man_hinh = bang(self.xem('ton-kho', ngay_chot=d))
            sql = chay_sql('7_1_ton_kho.sql', ngay_chot=d)
            self.assertEqual([(r[0], r[2], r[3]) for r in man_hinh[:-1]], [(a, so(b), tien(c)) for a, b, c in sql], d)

    # ------------------------------------------------------------------ UC23.4 (lát 7.2)
    def ky_nay(self):
        return {'loai_ky': 'thang', 'so_ky': self.hom_nay.month, 'nam': self.hom_nay.year}

    def dong_kqkd(self, html):
        return {r[0]: r[1:] for r in bang(html)}

    def test_kqkd_toan_doanh_nghiep_khop_sql(self):
        tu = self.hom_nay.replace(day=1)
        # Ba đơn mẫu giao trong tuần trước; dàn dựng để cả ba nằm trong tháng hiện tại khi chạy test đầu tháng.
        with connection.cursor() as cur:
            cur.execute("UPDATE but_toan_ghi_nhan SET ngay_ghi_nhan = %s WHERE ngay_ghi_nhan < %s", [tu, tu])
        dt, ck, htl, dtt, gv, lng, cp, kq = chay_sql('7_2_ket_qua_kinh_doanh.sql', tu_ngay=tu,
                                                      den_ngay=self.hom_nay)[0]
        self.assertGreater(dt, 0)
        d = self.dong_kqkd(self.xem('ket-qua-kinh-doanh', **self.ky_nay()))
        self.assertEqual(d['Doanh thu bán hàng'][0], tien(dt))
        self.assertEqual(d['Chiết khấu'][0], tien(ck))
        self.assertEqual(d['Hàng bán bị trả lại'][0], tien(htl))
        self.assertEqual(d['Doanh thu thuần'][0], tien(dtt))
        self.assertEqual(d['Giá vốn hàng bán'][0], tien(gv))
        self.assertEqual(d['Lợi nhuận gộp'][0], tien(lng))
        self.assertEqual(d['Chi phí kinh doanh'][0], tien(cp))
        self.assertEqual(d['Kết quả kinh doanh'][0], tien(kq))

    def test_kqkd_a1_ky_khong_phat_sinh_bang_0(self):
        d = self.dong_kqkd(self.xem('ket-qua-kinh-doanh', loai_ky='nam', nam=2001))
        for chi_tieu in ('Doanh thu bán hàng', 'Doanh thu thuần', 'Lợi nhuận gộp', 'Chi phí kinh doanh',
                         'Kết quả kinh doanh'):
            self.assertEqual(d[chi_tieu], [tien(0), tien(0)], chi_tieu)

    def test_kqkd_a2_don_hoan_thanh_thieu_phieu_xuat(self):
        tham_so = {'loai_ky': 'nam', 'nam': self.hom_nay.year}
        self.assertNotIn('Báo cáo chưa đầy đủ', self.xem('ket-qua-kinh-doanh', **tham_so))
        # Dàn dựng trên CSDL test: phiếu xuất bán hàng của một đơn mẫu bị đổi loại -> đơn Hoàn thành thiếu phiếu xuất.
        with connection.cursor() as cur:
            cur.execute("""UPDATE phieu_xuat SET loai = 'DOI_HANG'
                           WHERE don_hang_id = (SELECT id FROM don_hang WHERE ma_don = 'DH-2609-0051')""")
        canh_bao = 'Báo cáo chưa đầy đủ: đơn Hoàn thành thiếu phiếu xuất DH-2609-0051.'
        html = self.xem('ket-qua-kinh-doanh', **tham_so)
        self.assertIn(canh_bao, html)
        # Người soát chốt câu 5: không chặn xuất file; tệp Excel, PDF mang cùng dòng cảnh báo và danh sách đơn lỗi.
        from openpyxl import load_workbook
        r = self.client.get('/noi-bo/bao-cao/ket-qua-kinh-doanh/xuat', {**tham_so, 'dinhDang': 'xlsx'})
        self.assertEqual(r.status_code, 200)
        o = [c for row in load_workbook(BytesIO(r.content)).active.iter_rows(values_only=True) for c in row]
        self.assertIn(canh_bao, o)
        from reportlab.platypus import SimpleDocTemplate
        chu_pdf = []
        goc = SimpleDocTemplate.build

        def ghi_lai(doc, phan, *a, **k):
            chu_pdf.extend(getattr(x, 'text', '') for x in phan)
            return goc(doc, phan, *a, **k)
        with patch.object(SimpleDocTemplate, 'build', ghi_lai):
            r = self.client.get('/noi-bo/bao-cao/ket-qua-kinh-doanh/xuat', {**tham_so, 'dinhDang': 'pdf'})
        self.assertTrue(r.content.startswith(b'%PDF'))
        self.assertIn(canh_bao, chu_pdf)

    def test_kqkd_a3_loc_khach_hoac_danh_muc_de_trong_chi_phi(self):
        khach = KhachHang.objects.get(nguoi_dung_goc__ten_dang_nhap='cuahangb')
        from m2_san_pham_gia_si.models import DanhMuc
        tham_so = {'loai_ky': 'nam', 'nam': self.hom_nay.year}
        toan = self.dong_kqkd(self.xem('ket-qua-kinh-doanh', **tham_so))
        self.assertNotEqual(toan['Kết quả kinh doanh'][0], '')
        for loc in ({'khach_hang': khach.pk}, {'danh_muc': DanhMuc.objects.order_by('pk').first().pk}):
            html = self.xem('ket-qua-kinh-doanh', **tham_so, **loc)
            d = self.dong_kqkd(html)
            self.assertEqual(d['Chi phí kinh doanh'], ['', ''], loc)
            self.assertEqual(d['Kết quả kinh doanh'], ['', ''], loc)
            self.assertNotEqual(d['Lợi nhuận gộp'][0], '', loc)
            self.assertIn('chỉ tính cho toàn doanh nghiệp', html)
            self.assertFalse([k for k in d if k.strip().startswith('Chi phí ') and k != 'Chi phí kinh doanh'])
        # Lọc theo khách: doanh thu thuần, lợi nhuận gộp chỉ của đơn khách đó (SQL viết tay).
        dtt, lng = chay_sql_loc_khach(khach.pk, *self.ky_nam())
        d = self.dong_kqkd(self.xem('ket-qua-kinh-doanh', **tham_so, khach_hang=khach.pk))
        self.assertEqual((d['Doanh thu thuần'][0], d['Lợi nhuận gộp'][0]), (tien(dtt), tien(lng)))
        r = self.client.get('/noi-bo/bao-cao/ket-qua-kinh-doanh', {**tham_so, 'khach_hang': khach.pk,
                                                                   'danh_muc': DanhMuc.objects.first().pk})
        self.assertContains(r, 'Chọn lọc theo khách hàng hoặc theo danh mục, không chọn cả hai.')

    def ky_nam(self):
        y = self.hom_nay.year
        return self.hom_nay.replace(year=y, month=1, day=1), self.hom_nay.replace(year=y, month=12, day=31)

    # ------------------------------------------------------------------ Xuất Excel, PDF (UC23 b6, UC23.4 b5)
    def test_xuat_excel_pdf_cung_so_voi_man_hinh(self):
        from openpyxl import load_workbook
        tham_so = {'loai_ky': 'nam', 'nam': self.hom_nay.year}
        man_hinh = bang(self.xem('ket-qua-kinh-doanh', **tham_so))
        r = self.client.get('/noi-bo/bao-cao/ket-qua-kinh-doanh/xuat', {**tham_so, 'dinhDang': 'xlsx'})
        self.assertEqual(r.status_code, 200)
        self.assertIn('attachment; filename="ket-qua-kinh-doanh-', r['Content-Disposition'])
        ws = load_workbook(BytesIO(r.content)).active
        hang = [[c for c in row] for row in ws.iter_rows(values_only=True)]
        self.assertEqual(hang[0][0], 'Báo cáo kết quả kinh doanh')
        self.assertTrue(str(hang[2][0]).startswith('Dữ liệu tại '))
        dong_xlsx = {h[0]: h[1:] for h in hang[5:] if h[0]}
        for ten, o in man_hinh_dict(man_hinh).items():
            self.assertEqual([tien(v) if v is not None else '' for v in dong_xlsx[ten]], o, ten)
        # Báo cáo doanh thu: ô ngày, ô tiền và dòng tổng.
        tu, den = self.hom_nay - timedelta(days=30), self.hom_nay
        mh = bang(self.xem('doanh-thu', tu_ngay=tu, den_ngay=den, nhom='ngay'))
        r = self.client.get('/noi-bo/bao-cao/doanh-thu/xuat', {'tu_ngay': tu, 'den_ngay': den, 'nhom': 'ngay',
                                                               'dinhDang': 'xlsx'})
        ws = load_workbook(BytesIO(r.content)).active
        xl = [list(h) for h in ws.iter_rows(min_row=6, values_only=True)]
        self.assertEqual([[f'{h[0]:%d/%m/%Y}'] + [tien(v) for v in h[1:]] for h in xl[:-1]], mh[:-1])
        self.assertEqual(['Tổng cộng'] + [tien(v) for v in xl[-1][1:]], mh[-1])
        for loai, ts in (('ket-qua-kinh-doanh', tham_so), ('cong-no', {'ngay_chot': den}),
                         ('ton-kho', {'ngay_chot': den}), ('doanh-thu', {'tu_ngay': tu, 'den_ngay': den})):
            r = self.client.get(f'/noi-bo/bao-cao/{loai}/xuat', {**ts, 'dinhDang': 'pdf'})
            self.assertEqual((r.status_code, r['Content-Type']), (200, 'application/pdf'), loai)
            self.assertTrue(r.content.startswith(b'%PDF'), loai)
        r = self.client.get('/noi-bo/bao-cao/ton-kho/xuat', {'ngay_chot': den, 'dinhDang': 'doc'})
        self.assertContains(r, 'Định dạng xuất phải là xlsx hoặc pdf.', status_code=400)

    def test_khong_co_font_tieng_viet_thi_khong_xuat_pdf(self):
        from django.conf import settings
        from m7_bao_cao import xuat_file
        tham_so = {'loai_ky': 'nam', 'nam': self.hom_nay.year, 'dinhDang': 'pdf'}
        with patch.dict(settings.BANSI, {'FONT_PDF': 'Z:/khong-co/font.ttf'}), \
                patch.object(xuat_file, 'FONT_WINDOWS', ['Z:/khong-co/arial.ttf']), \
                patch.object(xuat_file, 'FONT_DI_KEM', 'Z:/khong-co/DejaVuSans.ttf'):
            r = self.client.get('/noi-bo/bao-cao/ket-qua-kinh-doanh/xuat', tham_so)
        self.assertContains(r, 'Không tìm thấy font tiếng Việt, đặt BANSI_FONT_PDF', status_code=400)
        self.assertNotEqual(r['Content-Type'], 'application/pdf')
        # Thứ tự dò: BANSI_FONT_PDF trước, rồi arial -> tahoma -> times.
        with patch.dict(settings.BANSI, {'FONT_PDF': ''}), \
                patch.object(xuat_file, 'FONT_WINDOWS', ['Z:/khong-co/arial.ttf', xuat_file.__file__]):
            self.assertEqual(xuat_file.timFontPdf(), xuat_file.__file__)
        with patch.dict(settings.BANSI, {'FONT_PDF': __file__}):
            self.assertEqual(xuat_file.timFontPdf(), __file__)
        self.assertEqual([PureWindowsPath(f).name for f in xuat_file.FONT_WINDOWS], ['arial.ttf', 'tahoma.ttf', 'times.ttf'])
        # Máy không có font Windows (Linux, Vercel): rơi về font đi kèm mã nguồn.
        with patch.dict(settings.BANSI, {'FONT_PDF': ''}), patch.object(xuat_file, 'FONT_WINDOWS', ['Z:/khong-co/arial.ttf']):
            self.assertEqual(xuat_file.timFontPdf(), xuat_file.FONT_DI_KEM)

    def test_pdf_nhung_font_tieng_viet(self):
        # Chữ có dấu cần font TTF nhúng trong PDF (dò BANSI_FONT_PDF, arial, tahoma, times).
        r = self.client.get('/noi-bo/bao-cao/ket-qua-kinh-doanh/xuat',
                            {'loai_ky': 'nam', 'nam': self.hom_nay.year, 'dinhDang': 'pdf'})
        self.assertTrue(r.content.startswith(b'%PDF'))
        self.assertIn(b'/FontFile2', r.content)  # Font TrueType có dấu được nhúng (máy có arial.ttf).  # Font TrueType được nhúng (subset).


def man_hinh_dict(dong):
    return {r[0]: r[1:] for r in dong}


def chay_sql_loc_khach(khach_id, tu, den):
    # SQL viết tay: doanh thu thuần, lợi nhuận gộp từ bút toán của đơn thuộc khách trong kỳ (UC23.4 b1 lọc khách).
    with connection.cursor() as cur:
        cur.execute("""SELECT COALESCE(SUM(b.doanh_thu - b.chiet_khau - b.hang_tra_lai), 0),
                              COALESCE(SUM(b.doanh_thu - b.chiet_khau - b.hang_tra_lai - b.gia_von), 0)
                       FROM but_toan_ghi_nhan b JOIN don_hang d ON d.id = b.don_hang_id
                       WHERE d.khach_hang_id = %s AND b.ngay_ghi_nhan BETWEEN %s AND %s""", [khach_id, tu, den])
        return cur.fetchone()
