"""UC11, UC20 / Hình 6.4, 6.8; BR05, BR06, BR13, BR14. Bảng PL.1:
TC04: Khách Bạc đặt đơn theo ví dụ xuyên suốt -> Tổng 10.820.000 đ; nghĩa vụ sau đặt 19.320.000 đ; hạn mức còn 680.000 đ.
Dữ liệu mẫu Cửa hàng B (Hình 6.4, 6.8): hạn mức 20.000.000, dư nợ 6.000.000, cam kết 2.500.000, còn khả dụng 11.500.000.
"""
from datetime import timedelta
from decimal import Decimal
from io import BytesIO

from django.core.exceptions import PermissionDenied
from django.utils import timezone
from openpyxl import load_workbook

from m1_tai_khoan.models import KhachHang, NguoiDung
from m2_san_pham_gia_si.models import HangKhachHang
from m3_ban_hang.models import DonHang
from m5_tai_chinh_cong_no.dieu_khien import TaiChinhCongNoCtrl
from m5_tai_chinh_cong_no.models import GiaoDichThanhToan, KhoanPhaiThu
from .test_uc08_thanh_toan import CoSoThanhToan

MAU_B = (Decimal(20000000), Decimal(6000000), Decimal(2500000), Decimal(11500000))


def bon_so(data):
    return (data['han_muc'], data['du_no'], data['cam_ket'], data['con_kha_dung'])


class CongNoTests(CoSoThanhToan):
    def setUp(self):
        super().setUp()
        self.ke_toan = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        self.url = f'/noi-bo/tai-chinh/cong-no/{self.b.pk}'

    def test_uc20_cua_hang_b_bon_the_khop_hinh_6_8_va_tc04_con_680000(self):
        self.client.force_login(self.ke_toan)
        response = self.client.get(self.url)
        self.assertEqual(bon_so(response.context), MAU_B)
        html = response.content.decode()
        for chu in ('Công nợ khách hàng – Cửa hàng B (Hạng Bạc)', 'Số liệu tại', 'Hạn mức', 'Dư nợ phải thu',
                    'Cam kết mua chịu', 'Hạn mức còn khả dụng', '20.000.000 đ', '6.000.000 đ', '2.500.000 đ',
                    '11.500.000 đ', 'DH-2610-0087', 'DH-2610-0110', 'DH-2609-0051', 'Tất toán',
                    'Xuất danh sách nhắc nợ'):
            self.assertIn(chu, html)
        k = KhoanPhaiThu.objects.get(don_hang__ma_don='DH-2610-0087')
        self.assertIn(f'href="/noi-bo/tai-chinh/ghi-thu?doi_tuong=KHOAN_PHAI_THU-{k.pk}"', html)  # Mở UC19.
        # TC04: sau khi B đặt đơn mua chịu ví dụ (10.820.000), cam kết 13.320.000, còn khả dụng 680.000.
        order = self.dat_don('MUA_CHIU')
        self.assertEqual(order.tong_thanh_toan, Decimal(10820000))
        data = TaiChinhCongNoCtrl(self.ke_toan).theoDoiCongNo(self.b.pk)
        self.assertEqual(bon_so(data), (Decimal(20000000), Decimal(6000000), Decimal(13320000), Decimal(680000)))
        self.assertEqual(data['du_no'] + data['cam_ket'], Decimal(19320000))
        self.client.force_login(self.ke_toan)
        self.assertContains(self.client.get(self.url), '680.000 đ')
        # Trang chủ Kế toán: danh sách khách kèm bốn con số; form chọn khách chuyển tới đường dẫn của khách.
        self.assertContains(self.client.get('/noi-bo/tai-chinh/cong-no'), 'Cửa hàng B')
        self.assertRedirects(self.client.get(f'/noi-bo/tai-chinh/cong-no?khach={self.b.pk}&loc=qua_han'),
                             self.url + '?loc=qua_han', fetch_redirect_response=False)  # Lát 8: giữ bộ lọc, kỳ.

    def test_uc11_khach_b_xem_cong_no_va_tra_no(self):
        self.client.force_login(self.b)
        response = self.client.get('/cong-no')
        self.assertEqual(bon_so(response.context), MAU_B)
        self.assertEqual([r['khoan'].don_hang.ma_don for r in response.context['cac_khoan']],
                         ['DH-2609-0051', 'DH-2610-0087', 'DH-2610-0110'])  # Theo ngày đến hạn.
        html = response.content.decode()
        self.assertIn('href="/cong-no"', html)  # Menu "Công nợ" bật thật.
        self.assertEqual(html.count('>Trả nợ</button>'), 2)  # Chỉ khoản còn số dư.
        self.assertIn('THU-DH-2609-0051', html)  # Lịch sử thanh toán.
        k = KhoanPhaiThu.objects.get(don_hang__ma_don='DH-2610-0087')
        response = self.client.post(f'/thanh-toan/khoan-phai-thu/{k.pk}', {'so_tien': 2000000})
        self.assertTrue(response.url.startswith('/gia-lap/cong-thanh-toan?'))  # "Trả nợ" -> UC08.

    def test_uc11_a1_khach_dong_va_khach_khong_xem_cong_no_nguoi_khac(self):
        dong = self.khach_khac('khachdong')
        dong.hang_khach_hang = HangKhachHang.objects.get(ma_hang='DONG')
        dong.save(update_fields=['hang_khach_hang'])
        self.client.force_login(dong)
        response = self.client.get('/cong-no')
        self.assertContains(response, 'Không có khoản phải trả')
        self.assertEqual(response.context['han_muc'], Decimal(0))
        self.assertNotContains(response, 'DH-2610-0087')  # Chỉ dữ liệu của chính khách.
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.get('/noi-bo/tai-chinh/cong-no').status_code, 403)
        with self.assertRaises(PermissionDenied):
            TaiChinhCongNoCtrl(dong).theoDoiCongNo(self.b.pk)
        kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.client.force_login(kho)
        self.assertEqual(self.client.get('/cong-no').status_code, 403)
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_uc20_bo_loc_qua_han_xuat_nhac_no_va_a1_canh_bao(self):
        k = KhoanPhaiThu.objects.get(don_hang__ma_don='DH-2610-0087')
        KhoanPhaiThu.objects.filter(pk=k.pk).update(ngay_den_han=timezone.localdate() - timedelta(days=2))
        self.client.force_login(self.ke_toan)
        response = self.client.get(self.url + '?loc=qua_han')
        self.assertEqual([r['khoan'].don_hang.ma_don for r in response.context['cac_khoan']], ['DH-2610-0087'])
        self.assertContains(response, 'Quá hạn 2 ngày')
        response = self.client.get(self.url + '?loc=sap_den_han')
        self.assertEqual([r['khoan'].don_hang.ma_don for r in response.context['cac_khoan']], ['DH-2610-0110'])
        # Xuất nhắc nợ: chỉ các cột của bảng, chỉ khoản còn số dư.
        response = self.client.get(self.url + '/nhac-no')
        self.assertEqual(response['Content-Type'],
                         'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        rows = list(load_workbook(BytesIO(response.content)).active.iter_rows(values_only=True))
        self.assertEqual(rows[0], ('Đơn', 'Ngày ghi nhận', 'Ngày đến hạn', 'Số gốc', 'Đã thu', 'Số dư', 'Trạng thái',
                                   'Số ngày quá hạn'))
        self.assertEqual([(r[0], r[5], r[6], r[7]) for r in rows[1:]],
                         [('DH-2610-0087', 2000000, 'Quá hạn', 2), ('DH-2610-0110', 4000000, 'Chưa đến hạn', 0)])
        # UC20 A1: tổng thu lớn hơn số phải thu (dữ liệu lệch) -> cảnh báo, không tự sửa số dư.
        GiaoDichThanhToan.objects.create(ma_tham_chieu='LECH-0110', loai='THU', phuong_thuc='TIEN_MAT',
                                         so_tien=Decimal(13222000), trang_thai='THANH_CONG',
                                         khoan_phai_thu=KhoanPhaiThu.objects.get(don_hang__ma_don='DH-2610-0110'),
                                         thoi_diem=timezone.now())
        response = self.client.get(self.url)
        self.assertContains(response, 'Dữ liệu không khớp ở đơn DH-2610-0110')
        self.assertContains(response, 'Không tự sửa số dư.')
        self.assertEqual(KhoanPhaiThu.objects.get(don_hang__ma_don='DH-2610-0110').so_du, Decimal(4000000))
        self.assertEqual(self.client.get('/noi-bo/tai-chinh/cong-no/999999').status_code, 404)


class CongNoChonKyTests(CoSoThanhToan):
    """UC20 b1 "chọn khách hàng hoặc kỳ" (lát 8, GIAO-VIEC 8-dong Phần B): kỳ tháng/năm lọc theo ngày đến hạn."""

    def setUp(self):
        super().setUp()
        from datetime import date
        self.ke_toan = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        self.url = f'/noi-bo/tai-chinh/cong-no/{self.b.pk}'
        self.nam = timezone.localdate().year - 1  # Năm trước: mọi khoản còn số dư trong kỳ đều đã quá hạn.
        for ma, ngay in (('DH-2609-0051', date(self.nam, 3, 5)), ('DH-2610-0087', date(self.nam, 3, 20)),
                         ('DH-2610-0110', date(self.nam, 4, 2))):
            KhoanPhaiThu.objects.filter(don_hang__ma_don=ma).update(ngay_den_han=ngay)
        self.client.force_login(self.ke_toan)

    @staticmethod
    def ma_don(response):
        return [r['khoan'].don_hang.ma_don for r in response.context['cac_khoan']]

    def test_loc_ky_thang_nam_tra_dung_khoan_theo_ngay_den_han(self):
        r = self.client.get(self.url, {'thang': 3, 'nam': self.nam})
        self.assertEqual(self.ma_don(r), ['DH-2609-0051', 'DH-2610-0087'])  # Ngày đến hạn tăng dần.
        self.assertContains(r, f'Kỳ: Tháng 03/{self.nam}')
        self.assertEqual(self.ma_don(self.client.get(self.url, {'thang': 4, 'nam': self.nam})), ['DH-2610-0110'])
        self.assertEqual(self.ma_don(self.client.get(self.url, {'nam': self.nam})),
                         ['DH-2609-0051', 'DH-2610-0087', 'DH-2610-0110'])  # Bỏ trống tháng = cả năm.
        self.assertEqual(self.ma_don(self.client.get(self.url, {'thang': 5, 'nam': self.nam})), [])
        self.assertEqual(self.ma_don(self.client.get(self.url)),
                         ['DH-2609-0051', 'DH-2610-0087', 'DH-2610-0110'])  # Không chọn kỳ: như cũ.
        # Bốn thẻ là số của khách, không đổi theo kỳ.
        self.assertEqual(bon_so(r.context), MAU_B)
        # Tháng không có năm -> báo lỗi ở ô, không lọc kỳ.
        r = self.client.get(self.url, {'thang': 3})
        self.assertContains(r, 'Chọn năm của kỳ.')
        self.assertEqual(len(self.ma_don(r)), 3)
        # Form chọn khách ở trang tổng giữ kỳ khi chuyển sang đường dẫn của khách.
        self.assertRedirects(self.client.get('/noi-bo/tai-chinh/cong-no', {'khach': self.b.pk, 'thang': 3,
                                                                          'nam': self.nam}),
                             f'{self.url}?thang=3&nam={self.nam}', fetch_redirect_response=False)
        # Xuất nhắc nợ theo cùng kỳ: chỉ khoản còn số dư trong kỳ.
        rows = list(load_workbook(BytesIO(self.client.get(self.url + '/nhac-no', {'thang': 3, 'nam': self.nam})
                                          .content)).active.iter_rows(values_only=True))
        self.assertEqual([x[0] for x in rows[1:]], ['DH-2610-0087'])

    def test_ket_hop_ky_va_qua_han(self):
        r = self.client.get(self.url, {'thang': 3, 'nam': self.nam, 'loc': 'qua_han'})
        self.assertEqual(self.ma_don(r), ['DH-2610-0087'])  # 0051 đã tất toán, 0110 ngoài kỳ.
        r = self.client.get(self.url, {'nam': self.nam, 'loc': 'qua_han'})
        self.assertEqual(self.ma_don(r), ['DH-2610-0087', 'DH-2610-0110'])
        r = self.client.get(self.url, {'nam': self.nam, 'loc': 'sap_den_han'})
        self.assertEqual(self.ma_don(r), [])  # Năm trước: không khoản nào "sắp đến hạn".

    def test_so_tong_tren_trang_khop_tong_cac_dong(self):
        # Hình 6.8 không có dòng "Tổng" (người soát chốt bỏ, sua-nho-truoc-ban-giao): test tự cộng cột Số dư trên trang.
        import re
        from html import unescape

        def so_du_cac_dong(tham_so):
            html = self.client.get(self.url, tham_so).content.decode()
            self.assertNotIn('<tfoot', html)
            than = re.search(r'<tbody>(.*?)</tbody>', html, re.S).group(1)
            dong = [[unescape(re.sub(r'<[^>]+>', '', o)).strip() for o in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
                    for tr in re.findall(r'<tr>(.*?)</tr>', than, re.S)]
            return [int(re.sub(r'[^0-9]', '', d[5])) for d in dong if len(d) > 5]
        # Không lọc: tổng cột Số dư = thẻ "Dư nợ phải thu" 6.000.000 (Hình 6.8).
        r = self.client.get(self.url)
        self.assertEqual(sum(so_du_cac_dong({})), int(r.context['du_no']))
        self.assertEqual(sum(so_du_cac_dong({})), int(MAU_B[1]))
        # Có lọc: tổng các dòng trên trang = tổng tự cộng từ CSDL cho đúng các khoản trong kỳ.
        for tham_so, cac_ma in (({'thang': 3, 'nam': self.nam}, ['DH-2609-0051', 'DH-2610-0087']),
                                ({'nam': self.nam, 'loc': 'qua_han'}, ['DH-2610-0087', 'DH-2610-0110'])):
            mong_doi = sum(int(k.so_du) for k in KhoanPhaiThu.objects.filter(don_hang__ma_don__in=cac_ma))
            self.assertEqual(sum(so_du_cac_dong(tham_so)), mong_doi, tham_so)
