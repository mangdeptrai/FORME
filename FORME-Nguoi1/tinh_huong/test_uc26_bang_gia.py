"""UC26 Bảng 2.7 b1–4, A1–A3; BR02 và ví dụ xuyên suốt BR03."""
import os
import secrets
from datetime import timedelta
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.test import Client, TestCase
from django.utils import timezone

from m1_tai_khoan.models import NguoiDung
from m2_san_pham_gia_si.models import SanPham, BacGiaSi
from m2_san_pham_gia_si.dieu_khien import SanPhamGiaSiCtrl, LoiBangGia, CanhBaoGiaTang
from m3_ban_hang.models import ChiTietDonHang, DonHang


class UC26Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        self.qtv = NguoiDung.objects.get(ten_dang_nhap='qtv')
        self.ctrl = SanPhamGiaSiCtrl(self.qtv)
        self.client.force_login(self.qtv)
        self.sp = SanPham.objects.get(ma_san_pham='AO-A')
        self.today = timezone.localdate()
        self.tomorrow = self.today + timedelta(days=1)
        self.url = f'/noi-bo/quan-tri/bang-gia/{self.sp.pk}'

    def rows(self, moq=50):
        return [{'so_luong_tu': moq, 'so_luong_den': 99, 'don_gia': Decimal(120000)},
                {'so_luong_tu': 100, 'so_luong_den': None, 'don_gia': Decimal(110000)}]

    def save(self, rows=None, moq=50, date=None, confirm=False):
        return self.ctrl.taoPhienBanBangGia(self.sp.pk, moq,
            self.tomorrow if date is None else date, self.rows(moq) if rows is None else rows, confirm)

    def payload(self, rows=None, confirm=False):
        rows = self.rows() if rows is None else rows
        data = {'moq': '50', 'ngay_hieu_luc': self.tomorrow.isoformat(),
                'gia-TOTAL_FORMS': str(len(rows)), 'gia-INITIAL_FORMS': '0'}
        if confirm:
            data['xac_nhan_gia_tang'] = 'on'
        for i, row in enumerate(rows):
            for field, value in row.items():
                data[f'gia-{i}-{field}'] = '' if value is None else str(value)
        return data

    def test_ao_a_ba_bac_va_100_chiec_110000(self):
        rows = self.sp.layBacGiaHieuLuc()
        self.assertEqual([(r.so_luong_tu, r.so_luong_den, r.don_gia) for r in rows],
                         [(50, 99, Decimal(120000)), (100, 299, Decimal(110000)), (300, None, Decimal(100000))])
        self.assertEqual(self.sp.layDonGia(100, self.today), Decimal(110000))
        for qty, price in [(50, 120000), (99, 120000), (299, 110000), (300, 100000)]:
            self.assertEqual(self.sp.layDonGia(qty, self.today), price)
        self.assertFalse(self.sp.datMOQ(49))
        self.assertTrue(self.sp.datMOQ(50))

    def test_chong_lan_50_199_va_100_299_bao_dong(self):
        rows = self.rows()
        rows[0]['so_luong_den'], rows[1]['so_luong_den'] = 199, 299
        response = self.client.post(self.url, self.payload(rows))
        self.assertEqual(response.status_code, 200)
        self.assertIn('so_luong_tu', response.context['bo'].forms[1].errors)
        self.assertContains(response, 'chồng lấn')
        self.assertFalse(BacGiaSi.objects.filter(san_pham=self.sp, ngay_hieu_luc=self.tomorrow).exists())

    def test_bac_dau_khac_moq_bi_chan(self):
        with self.assertRaises(LoiBangGia) as cm:
            self.save(moq=60, rows=self.rows(50))
        self.assertIn('so_luong_tu', cm.exception.bac_gia[0])

    def test_khoang_ho_bi_chan_theo_a1(self):
        rows = self.rows()
        rows[1]['so_luong_tu'] = 101
        with self.assertRaises(LoiBangGia) as cm:
            self.save(rows)
        self.assertIn('liên tục', str(cm.exception.bac_gia[1]))

    def test_don_gia_phai_lon_hon_0(self):
        for price in [Decimal(0), Decimal(-1)]:
            with self.subTest(gia=price):
                rows = self.rows()
                rows[1]['don_gia'] = price
                with self.assertRaises(LoiBangGia) as cm:
                    self.save(rows)
                self.assertIn('don_gia', cm.exception.bac_gia[1])

    def test_ngay_khong_truoc_hom_nay_va_hom_nay_duoc_phep(self):
        with self.assertRaises(LoiBangGia) as cm:
            self.save(date=self.today - timedelta(days=1))
        self.assertIn('ngay_hieu_luc', cm.exception.loi)
        self.save(date=self.today)
        self.assertEqual(self.sp.layDonGia(100, self.today), 110000)

    def test_tuong_lai_khong_doi_moq_va_gia_hom_nay(self):
        self.save(moq=80, rows=[{'so_luong_tu': 80, 'so_luong_den': None, 'don_gia': Decimal(90000)}])
        self.sp.refresh_from_db()
        self.assertEqual(self.sp.moq, 80)  # Chỉ là bản sao; không dùng để kiểm MOQ hiện hành.
        self.assertTrue(self.sp.datMOQ(60, self.today))
        self.assertFalse(self.sp.datMOQ(60, self.tomorrow))
        self.assertEqual(self.sp.layDonGia(100, self.today), 110000)
        self.assertEqual(self.sp.layDonGia(100, self.tomorrow), 90000)
        data = self.ctrl.layBangGia(self.sp.pk)
        self.assertEqual(data['phien_ban_hien_hanh']['moq'], 50)
        self.assertTrue(data['cac_phien_ban'][0]['da_len_lich'])

    def test_a2_canh_bao_va_chi_luu_sau_xac_nhan(self):
        rows = self.rows()
        rows[0]['don_gia'], rows[1]['don_gia'] = Decimal(100000), Decimal(110000)
        with self.assertRaises(CanhBaoGiaTang):
            self.save(rows)
        self.assertFalse(BacGiaSi.objects.filter(san_pham=self.sp, ngay_hieu_luc=self.tomorrow).exists())
        response = self.client.post(self.url, self.payload(rows))
        self.assertContains(response, 'name="xac_nhan_gia_tang"')
        self.assertContains(response, 'có chủ đích')
        response = self.client.post(self.url, self.payload(rows, confirm=True))
        self.assertRedirects(response, self.url)
        self.assertEqual(BacGiaSi.objects.filter(san_pham=self.sp, ngay_hieu_luc=self.tomorrow).count(), 2)

    def test_a3_thay_toan_bo_phien_ban_tuong_lai_cung_ngay(self):
        self.save()
        old_ids = list(BacGiaSi.objects.filter(san_pham=self.sp, ngay_hieu_luc=self.tomorrow).values_list('pk', flat=True))
        self.save(moq=60, rows=[{'so_luong_tu': 60, 'so_luong_den': None, 'don_gia': Decimal(95000)}])
        self.assertFalse(BacGiaSi.objects.filter(pk__in=old_ids).exists())
        self.assertEqual(BacGiaSi.objects.filter(san_pham=self.sp, ngay_hieu_luc=self.tomorrow).count(), 1)
        self.assertEqual(self.sp.layDonGia(100, self.today), 110000)

    def test_phien_ban_da_hieu_luc_khong_bi_sua_va_don_cu_giu_nguyen(self):
        orders = list(DonHang.objects.order_by('pk').values())
        lines = list(ChiTietDonHang.objects.order_by('pk').values())
        self.save(date=self.today)
        before = list(BacGiaSi.objects.filter(san_pham=self.sp, ngay_hieu_luc=self.today).values())
        with self.assertRaises(LoiBangGia):
            self.save(date=self.today, rows=[{'so_luong_tu': 50, 'so_luong_den': None, 'don_gia': Decimal(80000)}])
        self.assertEqual(list(BacGiaSi.objects.filter(san_pham=self.sp, ngay_hieu_luc=self.today).values()), before)
        self.assertEqual(list(DonHang.objects.order_by('pk').values()), orders)
        self.assertEqual(list(ChiTietDonHang.objects.order_by('pk').values()), lines)

    def test_exclusion_loi_that_rollback_a3_va_bao_dong_khong_500(self):
        self.save()
        before = list(BacGiaSi.objects.filter(san_pham=self.sp).order_by('pk').values())
        original_create = BacGiaSi.objects.create
        def inject(**kwargs):
            if kwargs['so_luong_tu'] == 100:
                # Vi phạm thật ex_bac_gia_si_khong_chong_lan với dòng 50–99 vừa ghi.
                return original_create(**{**kwargs, 'so_luong_tu': 75, 'so_luong_den': 149})
            return original_create(**kwargs)
        with patch('m2_san_pham_gia_si.dieu_khien.BacGiaSi.objects.create', side_effect=inject):
            response = self.client.post(self.url, self.payload())
        self.assertEqual(response.status_code, 200)
        self.assertIn('so_luong_tu', response.context['bo'].forms[1].errors)
        self.assertEqual(list(BacGiaSi.objects.filter(san_pham=self.sp).order_by('pk').values()), before)
        self.sp.refresh_from_db()
        self.assertEqual(self.sp.moq, 50)

    def test_thu_tu_nhap_khong_bat_buoc_va_bac_cuoi_co_the_huu_han(self):
        rows = self.rows()
        rows[1]['so_luong_den'] = 200
        self.save(rows=list(reversed(rows)))
        self.assertEqual(self.sp.layDonGia(200, self.tomorrow), 110000)
        with self.assertRaises(ValidationError):
            self.sp.layDonGia(201, self.tomorrow)

    def test_chua_co_phien_ban_khong_dat_moq_va_khong_tra_gia_gia(self):
        sp = SanPham.objects.create(ma_san_pham='CHUA-GIA', ten_san_pham='Chưa giá', danh_muc=self.sp.danh_muc,
                                   trang_thai='DANG_BAN', moq=None)
        self.assertFalse(sp.datMOQ(100))
        self.assertEqual(sp.layBacGiaHieuLuc(), [])
        with self.assertRaises(ValidationError):
            sp.layDonGia(100, self.today)

    def test_them_dong_khong_ghi_va_khong_gioi_han_bon_bac(self):
        before = list(BacGiaSi.objects.order_by('pk').values())
        data = self.payload(self.rows() + [{}, {}])
        response = self.client.post(self.url, {**data, 'them_bac': '1'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['bo'].total_form_count(), 5)
        self.assertEqual(list(BacGiaSi.objects.order_by('pk').values()), before)

    def test_vai_tro_csrf_menu_va_lich_su(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'Phiên bản đang hiệu lực')
        self.assertContains(response, 'Lịch sử phiên bản')
        self.assertContains(response, '120.000 đ')
        self.assertContains(response, 'href="/noi-bo/quan-tri/bang-gia" data-menu="bang_gia"')
        c = Client(enforce_csrf_checks=True)
        c.force_login(self.qtv)
        self.assertEqual(c.post(self.url, self.payload()).status_code, 403)
        nv = NguoiDung.objects.get(ten_dang_nhap='banhang')
        self.client.force_login(nv)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(self.url, self.payload()).status_code, 403)
        with self.assertRaises(PermissionDenied):
            SanPhamGiaSiCtrl(nv).taoPhienBanBangGia(self.sp.pk, 50, self.tomorrow, self.rows())
