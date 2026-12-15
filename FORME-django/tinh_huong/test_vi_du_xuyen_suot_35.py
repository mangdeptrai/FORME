"""Lát 3.5 – kiểm chứng ví dụ xuyên suốt (docs/03 mục 3.9, RPN3 mục 1.1.5) bước 1–8 qua HTTP.

Mỗi vai trò đăng nhập bằng /dang-nhap và bấm đúng các form như người dùng. Cuối cùng đọc lại bằng
SQL viết tay (không qua ORM). Bước 9 (UC23.4) làm ở lát 7.2; bước 10 (trả hàng): chưa làm.
Đặt biến môi trường IN_KET_QUA=1 để in kết quả thực tế từng bước.
"""
import os
import re
import secrets
from datetime import timedelta
from html import unescape
from io import StringIO
from unittest.mock import patch

from django.core.cache import cache
from django.core.management import call_command
from django.db import connection
from django.test import Client, TestCase

from m2_san_pham_gia_si.models import BacGiaSi, SanPham
from m3_ban_hang.models import DonHang
from m4_kho_giao_hang.models import PhieuNhap

DEN, TRANG = 'AO-A-DEN-M', 'AO-A-TRANG-M'


def so(n):
    return f'{int(n):,}'.replace(',', '.')


class ViDuXuyenSuot35Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.mat_khau = secrets.token_urlsafe(24)
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': cls.mat_khau}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        cache.clear()
        self.ket_qua = []

    def dang_nhap(self, ten):
        c = Client()
        r = c.post('/dang-nhap', {'ten_dang_nhap': ten, 'mat_khau': self.mat_khau})
        self.assertEqual(r.status_code, 302, ten)
        return c

    def sql(self, cau, tham_so=()):
        with connection.cursor() as cur:
            cur.execute(cau, tham_so)
            return cur.fetchall()

    def ton(self, sku):
        # SQL viết tay: ba số tồn của SKU.
        return self.sql("""SELECT t.ton_thuc_te, t.ton_da_giu, t.gia_von_binh_quan
                           FROM ton_kho t JOIN bien_the b ON b.id = t.bien_the_id WHERE b.sku = %s""", [sku])[0]

    def ghi(self, buoc, noi_dung):
        self.ket_qua.append(f'Bước {buoc}: {noi_dung}')

    def test_buoc_1_den_8(self):
        ton_dau = {s: self.ton(s) for s in (DEN, TRANG)}

        # 1. QTV kiểm tra Áo thun A có MOQ 50 và ba bậc giá (UC26).
        qtv = self.dang_nhap('qtv')
        sp = SanPham.objects.get(ma_san_pham='AO-A')
        page = qtv.get(f'/noi-bo/quan-tri/bang-gia/{sp.pk}').content.decode()
        bac = list(BacGiaSi.objects.filter(san_pham=sp).order_by('so_luong_tu').values_list('so_luong_tu', 'don_gia'))
        self.assertEqual(sp.moq, 50)
        self.assertEqual(len(bac), 3)
        self.assertEqual(bac[0][0], 50)
        for _, gia in bac:
            self.assertIn(so(gia), page)
        self.ghi(1, f'MOQ {sp.moq}; ba bậc {[(t, so(g)) for t, g in bac]} hiện trên trang bảng giá')

        # 2. NV kho nhập thành phẩm Áo A giá vốn 70.000 (UC15): 20 Đen/M + 20 Trắng/M.
        kho = self.dang_nhap('kho')
        r = kho.post('/noi-bo/kho/nhap-thanh-pham/tao')
        ma_pn = r.url.rsplit('/', 1)[1]
        r = kho.post(f'/noi-bo/kho/nhap-thanh-pham/{ma_pn}/xac-nhan', {
            'dong-TOTAL_FORMS': 2, 'dong-INITIAL_FORMS': 0, 'dong-MIN_NUM_FORMS': 1, 'dong-MAX_NUM_FORMS': 1000,
            'dong-0-sku': DEN, 'dong-0-so_luong': 20, 'dong-0-gia_von_don_vi': '70000',
            'dong-1-sku': TRANG, 'dong-1-so_luong': 20, 'dong-1-gia_von_don_vi': '70000'})
        self.assertRedirects(r, f'/noi-bo/kho/nhap-thanh-pham/{ma_pn}')
        self.assertEqual(PhieuNhap.objects.get(ma_phieu=ma_pn).trang_thai, 'DA_XAC_NHAN')
        for s in (DEN, TRANG):
            t = self.ton(s)
            self.assertEqual((t[0], t[1], t[2]), (ton_dau[s][0] + 20, ton_dau[s][1], 70000))
        self.ghi(2, f'phiếu {ma_pn} xác nhận; {DEN} {self.ton(DEN)[:2]}, giá vốn BQ {so(self.ton(DEN)[2])}')

        # 3. Cửa hàng B thêm 50 Đen + 50 Trắng (UC05, UC06); giỏ đạt MOQ 100/50, bậc 110.000.
        b = self.dang_nhap('cuahangb')
        from m2_san_pham_gia_si.models import BienThe
        den, trang = BienThe.objects.get(sku=DEN), BienThe.objects.get(sku=TRANG)
        self.assertContains(b.get(f'/san-pham/{sp.pk}'), sp.ten_san_pham)
        b.post('/gio-hang/them', {'san_pham_id': sp.pk, f'sl_{den.pk}': '50', f'sl_{trang.pk}': '50'})
        gio = b.get('/gio-hang')
        self.assertContains(gio, '110.000')
        self.ghi(3, 'giỏ 50 + 50 = 100 chiếc, đơn giá 110.000')

        # 4. B đặt hàng mua chịu (UC07): 11.000.000 / 330.000 / 150.000 / 10.820.000.
        from m1_tai_khoan.models import KhachHang
        nhan = KhachHang.objects.get(ten_dang_nhap='cuahangb').layThongTinNhanHang()
        self.assertRedirects(b.post('/dat-hang/nhap', {**nhan, 'hinh_thuc_tt': 'MUA_CHIU'}), '/dat-hang/xac-nhan')
        tong_hop = b.get('/dat-hang/xac-nhan')
        for x in ('11.000.000', '330.000', '150.000', '10.820.000'):
            self.assertContains(tong_hop, x)
        with self.captureOnCommitCallbacks(execute=True):
            r = b.post('/dat-hang/xac-nhan')
        don_id = int(r.url.rstrip('/').rsplit('/', 1)[1])
        ma_don = DonHang.objects.get(pk=don_id).ma_don
        d = self.sql('SELECT trang_thai, tien_hang, tien_chiet_khau, phi_van_chuyen, tong_thanh_toan, so_ngay_no '
                     'FROM don_hang WHERE ma_don = %s', [ma_don])[0]
        self.assertEqual(d, ('SAN_SANG_XUAT', 11000000, 330000, 150000, 10820000, 15))
        self.ghi(4, f'{ma_don}: {d}')

        # 5. UC29: tồn đã giữ hai SKU tăng 50 mỗi SKU.
        page = kho.get(f'/noi-bo/ton-kho/{DEN}')
        self.assertContains(page, ma_don)
        for s in (DEN, TRANG):
            self.assertEqual(self.ton(s)[:2], (ton_dau[s][0] + 20, ton_dau[s][1] + 50))
        self.ghi(5, f'{DEN} {self.ton(DEN)[:2]}, {TRANG} {self.ton(TRANG)[:2]}; trang tra cứu có {ma_don}')

        # 6. NV kho xuất kho (UC16): bắt đầu chuẩn bị, quét đủ, xác nhận.
        url = f'/noi-bo/kho/xuat-kho/{don_id}'
        self.assertContains(kho.get('/noi-bo/kho/xuat-kho'), ma_don)
        self.assertRedirects(kho.post(url + '/bat-dau'), url)
        self.assertRedirects(kho.post(url + '/quet', {'sku': DEN, 'so_luong': 50}), url)
        self.assertRedirects(kho.post(url + '/quet', {'sku': TRANG, 'so_luong': 50}), url)
        with self.captureOnCommitCallbacks(execute=True):
            self.assertRedirects(kho.post(url + '/xac-nhan', {'thao_tac': 'xac_nhan'}), url)
        for s in (DEN, TRANG):
            self.assertEqual(self.ton(s)[:2], (ton_dau[s][0] + 20 - 50, ton_dau[s][1]))
        px = self.sql("SELECT p.tong_gia_von FROM phieu_xuat p JOIN don_hang d ON d.id = p.don_hang_id "
                      "WHERE d.ma_don = %s AND p.loai = 'BAN_HANG'", [ma_don])
        self.assertEqual(px, [(7000000,)])
        self.assertEqual(self.sql('SELECT trang_thai FROM don_hang WHERE ma_don = %s', [ma_don]), [('DA_XUAT',)])
        self.ghi(6, f'DA_XUAT; phiếu xuất tổng giá vốn {so(px[0][0])}; {DEN} {self.ton(DEN)[:2]}')

        # 7. NV bán hàng tạo vận đơn, bàn giao (UC13). Đơn DANG_GIAO.
        nvbh = self.dang_nhap('banhang')
        gh = '/noi-bo/ban-hang/giao-hang'
        self.assertContains(nvbh.get(gh), ma_don)
        self.assertRedirects(nvbh.post(f'{gh}/{don_id}/tao-van-don'), gh)
        self.assertRedirects(nvbh.post(f'{gh}/{don_id}/ban-giao'), gh)
        vd = self.sql('SELECT v.ma_van_don, v.trang_thai, d.trang_thai FROM van_don v '
                      'JOIN don_hang d ON d.id = v.don_hang_id WHERE d.ma_don = %s', [ma_don])
        self.assertEqual([r[1:] for r in vd], [('DANG_GIAO', 'DANG_GIAO')])
        ma_vd = vd[0][0]
        self.ghi(7, f'vận đơn {ma_vd}; vận đơn và đơn DANG_GIAO')

        # 8. Trang giả lập vận chuyển bấm "Giao thành công" (form gửi thẳng tới webhook có chữ ký).
        html = nvbh.get('/gia-lap/van-chuyen').content.decode()
        data = None
        for f in re.findall(r'<form method="post" action="/tich-hop/van-chuyen/webhook">(.*?)</form>', html):
            fields = {k: unescape(v) for k, v in re.findall(r'name="(\w+)" value="([^"]*)"', f)}
            if fields.get('ma_van_don') == ma_vd and '>Giao thành công<' in f:
                data = fields
        self.assertEqual(data['quay_lai'], '1')
        # Bấm nút trên trang giả lập: webhook xác minh chữ ký, rồi 303 về đúng trang giả lập kèm thông báo.
        response = nvbh.post('/tich-hop/van-chuyen/webhook', data)
        self.assertEqual((response.status_code, response['Location']), (303, '/gia-lap/van-chuyen'))
        self.assertIn(f'Vận đơn {ma_vd}: Giao thành công;', nvbh.get('/gia-lap/van-chuyen').content.decode())

        # SQL viết tay đọc kết quả ghi nhận.
        bt = self.sql("""SELECT b.doanh_thu, b.chiet_khau, b.gia_von, b.hang_tra_lai, b.giam_cong_no
                         FROM but_toan_ghi_nhan b JOIN don_hang d ON d.id = b.don_hang_id
                         WHERE d.ma_don = %s AND b.loai = 'BAN_HANG'""", [ma_don])
        self.assertEqual(bt, [(11000000, 330000, 7000000, 0, 0)])
        kpt = self.sql("""SELECT k.so_tien_goc, k.so_du, k.trang_thai, k.ngay_den_han - k.ngay_ghi_nhan,
                                 k.ngay_ghi_nhan = (d.ngay_giao_thanh_cong AT TIME ZONE 'Asia/Ho_Chi_Minh')::date
                          FROM khoan_phai_thu k JOIN don_hang d ON d.id = k.don_hang_id WHERE d.ma_don = %s""", [ma_don])
        self.assertEqual(kpt, [(10820000, 10820000, 'CHUA_DEN_HAN', 15, True)])
        self.assertEqual(self.sql('SELECT trang_thai FROM don_hang WHERE ma_don = %s', [ma_don]), [('HOAN_THANH',)])
        for s in (DEN, TRANG):
            self.assertEqual(self.ton(s)[:2], (ton_dau[s][0] - 30, ton_dau[s][1]))
        self.ghi(8, f'but_toan_ghi_nhan {bt[0]}; khoan_phai_thu {kpt[0]}; đơn HOAN_THANH; '
                    f'{DEN} {self.ton(DEN)[:2]}, {TRANG} {self.ton(TRANG)[:2]} (đầu: {ton_dau[DEN][:2]})')

        # 9. Kế toán lập báo cáo kết quả kinh doanh tháng hiện tại (UC23.4): doanh thu thuần 10.670.000,
        # lợi nhuận gộp 3.670.000 (RPN3 mục 1.1.5). Dàn dựng trên CSDL test: bút toán của ba đơn mẫu (tuần trước)
        # chuyển sang năm trước để tháng hiện tại chỉ còn đơn của ví dụ, đúng như kịch bản.
        # docs/11 "số nền": ba đơn mẫu cộng lại doanh thu thuần 51.216.000, lợi nhuận gộp 17.616.000 (mỗi đơn
        # 160 áo × 110.000 = 17.600.000, chiết khấu 528.000, giá vốn 11.200.000). SQL viết tay.
        nen = self.sql('SELECT SUM(doanh_thu - chiet_khau - hang_tra_lai), SUM(doanh_thu - chiet_khau - hang_tra_lai - gia_von) '
                       'FROM but_toan_ghi_nhan WHERE don_hang_id <> %s', [don_id])
        self.assertEqual(nen, [(51216000, 17616000)])
        # docs/11 bước 9 cách 1 (chot-cau-3-commit, không đổi dữ liệu mẫu vì BR05/TC05): UC23.1 "Xem theo: Ngày",
        # dòng ngày hôm nay chỉ có đơn của ví dụ (ba đơn mẫu ghi nhận ở các ngày khác). Báo cáo theo ngày có cột Giá vốn,
        # không có cột Lợi nhuận gộp: 10.670.000 − 7.000.000 = 3.670.000 tính từ hai cột.
        from django.utils import timezone as tz
        hom_nay = tz.localdate()
        kt = self.dang_nhap('ketoan_mai')
        html = unescape(kt.get('/noi-bo/bao-cao/doanh-thu', {'tu_ngay': hom_nay - timedelta(days=7), 'den_ngay': hom_nay,
                                                             'nhom': 'ngay'}).content.decode())
        cot = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<th[^>]*>(.*?)</th>', html, re.S)]
        self.assertEqual(cot[:6], ['Ngày', 'Doanh thu', 'Chiết khấu', 'Hàng bán bị trả lại', 'Doanh thu thuần', 'Giá vốn'])
        self.assertNotIn('Lợi nhuận gộp', cot)
        theo_ngay = {}
        for tr in re.findall(r'<tr>(.*?)</tr>', html, re.S):
            o = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
            if o:
                theo_ngay[o[0]] = o[1:6]
        self.assertEqual(theo_ngay[f'{hom_nay:%d/%m/%Y}'],
                         ['11.000.000 đ', '330.000 đ', '0 đ', '10.670.000 đ', '7.000.000 đ'])
        self.assertEqual(len([k for k in theo_ngay if k not in ('Tổng cộng', f'{hom_nay:%d/%m/%Y}')]), 3)  # Ba đơn mẫu.
        self.ghi(9, f'UC23.1 theo ngày, dòng {hom_nay:%d/%m/%Y}: {theo_ngay[f"{hom_nay:%d/%m/%Y}"]}')
        self.sql('UPDATE but_toan_ghi_nhan SET ngay_ghi_nhan = ngay_ghi_nhan - 366 '
                 'WHERE don_hang_id <> %s RETURNING id', [don_id])
        from django.utils import timezone
        hom_nay = timezone.localdate()
        kt = self.dang_nhap('ketoan_mai')
        html = unescape(kt.get('/noi-bo/bao-cao/ket-qua-kinh-doanh', {'loai_ky': 'thang', 'so_ky': hom_nay.month,
                                                                       'nam': hom_nay.year}).content.decode())
        dong = {}
        for tr in re.findall(r'<tr>(.*?)</tr>', html, re.S):
            o = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
            if o:
                dong[o[0]] = o[1]
        self.assertEqual(dong['Doanh thu bán hàng'], '11.000.000 đ')
        self.assertEqual(dong['Chiết khấu'], '330.000 đ')
        self.assertEqual(dong['Doanh thu thuần'], '10.670.000 đ')
        self.assertEqual(dong['Giá vốn hàng bán'], '7.000.000 đ')
        self.assertEqual(dong['Lợi nhuận gộp'], '3.670.000 đ')
        # SQL viết tay đối chiếu cùng tháng.
        kq = self.sql("""SELECT SUM(doanh_thu - chiet_khau - hang_tra_lai), SUM(doanh_thu - chiet_khau - hang_tra_lai - gia_von)
                         FROM but_toan_ghi_nhan WHERE date_trunc('month', ngay_ghi_nhan) = date_trunc('month', %s::date)""",
                      [hom_nay])
        self.assertEqual(kq, [(10670000, 3670000)])
        # TC29 (lát 7.3): Dashboard cùng kỳ khớp báo cáo UC23.4 từng đồng.
        dash = unescape(kt.get('/noi-bo/dashboard').content.decode())
        the = {k: re.sub(r'<[^>]+>', '', v).strip() for k, v in
               re.findall(r'data-chi-so="(\w+)".*?<small class="so-day-du">(.*?)</small>', dash, re.S)}
        self.assertEqual((the['doanh_thu_thuan'], the['loi_nhuan_gop'], the['ket_qua']),
                         (dong['Doanh thu thuần'], dong['Lợi nhuận gộp'], dong['Kết quả kinh doanh']))
        self.assertEqual(the['doanh_thu_thuan'], '10.670.000 đ')
        self.ghi(9, f"doanh thu thuần {dong['Doanh thu thuần']}, lợi nhuận gộp {dong['Lợi nhuận gộp']}; SQL {kq[0]}; "
                    f"Dashboard {the['doanh_thu_thuan']} / {the['loi_nhuan_gop']} / {the['ket_qua']}")
        self.ghi(10, 'chưa làm (UC10 → UC14 → UC17, Mốc 5)')
        if os.environ.get('IN_KET_QUA') == '1':
            print('\n' + '\n'.join(self.ket_qua))
