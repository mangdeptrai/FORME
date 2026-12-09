"""UC27 b1–5/A1/A2; TC08: đơn cũ giữ bản chụp khi chính sách/hạng đổi."""
import os
import secrets
from datetime import timedelta
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.test import TestCase, Client
from django.utils import timezone
from m1_tai_khoan.models import NguoiDung, KhachHang, LichSuHang
from m2_san_pham_gia_si.models import HangKhachHang, ChinhSachHang
from m2_san_pham_gia_si.dieu_khien import SanPhamGiaSiCtrl, LoiDuLieuSanPham
from m3_ban_hang.models import DonHang


class UC27Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        self.qtv = NguoiDung.objects.get(ten_dang_nhap='qtv')
        self.ctrl = SanPhamGiaSiCtrl(self.qtv)
        self.client.force_login(self.qtv)
        self.ranks = {h.ma_hang: h for h in HangKhachHang.objects.all()}
        self.today = timezone.localdate()
        self.tomorrow = self.today + timedelta(days=1)
        self.url = '/noi-bo/quan-tri/chinh-sach-hang'

    def values(self, **changes):
        values = dict(hang=self.ranks['BAC'], nguong_tu=Decimal(50000000),
            ty_le_chiet_khau=Decimal(3), han_muc=Decimal(20000000), so_ngay_no=15, ngay_hieu_luc=self.tomorrow)
        values.update(changes)
        return values

    def post(self, **changes):
        values = self.values(**changes)
        rank = values['hang']
        values['hang'] = rank.pk
        return self.client.post(self.url, {'hang_id': rank.pk, **{f'cs-{rank.pk}-{k}': str(v) for k,v in values.items()}})

    def test_bang_ba_hang_dung_so_lieu_va_cot_hinh_6_9(self):
        rows = self.ctrl.layChinhSachHang()
        self.assertEqual([(r['hang'].ma_hang, r['chinh_sach'].nguong_tu,
            r['chinh_sach'].nguong_den, r['chinh_sach'].ty_le_chiet_khau,
            r['chinh_sach'].han_muc, r['chinh_sach'].so_ngay_no) for r in rows],
            [('DONG',0,50000000,0,0,0), ('BAC',50000000,150000000,3,20000000,15),
             ('VANG',150000000,None,5,50000000,30)])
        response = self.client.get(self.url)
        for label in ['Hạng', 'Doanh số 12 tháng', 'Chiết khấu', 'Hạn mức', 'Thời hạn nợ', 'Hiệu lực từ', 'Trả trước', 'Xem lịch sử xét hạng', 'Dưới 50 triệu', '50 – dưới 150 triệu', 'Từ 150 triệu']:
            self.assertContains(response, label)

    def test_101_phan_tram_han_muc_am_ngay_qua_khu_bao_truong_khong_ghi(self):
        before = ChinhSachHang.objects.count()
        for field,value in [('ty_le_chiet_khau',101), ('han_muc',-1), ('ngay_hieu_luc',self.today-timedelta(days=1))]:
            with self.subTest(field=field):
                response = self.post(**{field:value})
                row = next(r for r in response.context['cac_hang'] if r['hang'].ma_hang == 'BAC')
                self.assertIn(field,row['form'].errors)
                self.assertEqual(ChinhSachHang.objects.count(),before)

    def test_phien_ban_tuong_lai_khong_doi_hom_nay(self):
        old = self.ranks['BAC'].chinhSachHieuLuc(self.today)
        self.ctrl.taoPhienBanChinhSach(self.values(ty_le_chiet_khau=Decimal(4)))
        self.assertEqual(self.ranks['BAC'].chinhSachHieuLuc(self.today).pk,old.pk)
        self.assertEqual(self.ranks['BAC'].chinhSachHieuLuc(self.tomorrow).ty_le_chiet_khau,4)

    def test_bac_60_tr_tao_dung_mot_dong_kem_va_khong_sua_cu_tc08(self):
        old = list(ChinhSachHang.objects.order_by('pk').values())
        orders = list(DonHang.objects.order_by('pk').values())
        response = self.post(nguong_tu=60000000)
        self.assertEqual(response.status_code,302)
        self.assertContains(self.client.get(self.url),'Đã tạo kèm phiên bản hạng Đồng để giữ ngưỡng liên tục')
        self.assertEqual(list(ChinhSachHang.objects.filter(pk__in=[r['id'] for r in old]).order_by('pk').values()),old)
        added = ChinhSachHang.objects.exclude(pk__in=[r['id'] for r in old])
        self.assertEqual(added.count(),2)
        dong = added.get(hang_khach_hang=self.ranks['DONG'])
        self.assertEqual((dong.nguong_tu,dong.nguong_den,dong.ngay_hieu_luc),(0,60000000,self.tomorrow))
        self.assertEqual(added.get(hang_khach_hang=self.ranks['BAC']).nguong_den,150000000)
        self.assertEqual(list(DonHang.objects.order_by('pk').values()),orders)

    def test_bac_160_tr_va_dong_khac_0_bi_chan(self):
        for values in [self.values(nguong_tu=Decimal(160000000)),self.values(hang=self.ranks['DONG'],nguong_tu=Decimal(1))]:
            with self.assertRaises(LoiDuLieuSanPham):
                self.ctrl.taoPhienBanChinhSach(values)
        self.assertEqual(ChinhSachHang.objects.count(),3)

    def test_cung_ngay_them_phien_ban_giu_cu_va_lay_dong_moi(self):
        first = self.ctrl.taoPhienBanChinhSach(self.values(ngay_hieu_luc=self.today))['chinh_sach']
        second = self.ctrl.taoPhienBanChinhSach(self.values(ngay_hieu_luc=self.today, ty_le_chiet_khau=Decimal(4)))['chinh_sach']
        first.refresh_from_db()
        self.assertEqual(first.ty_le_chiet_khau,3)
        self.assertEqual(self.ranks['BAC'].chinhSachHieuLuc(self.today).pk,second.pk)
        self.ctrl.taoPhienBanChinhSach(self.values(ngay_hieu_luc=self.today, nguong_tu=Decimal(60000000)))
        response = self.client.get(self.url)
        self.assertContains(response, 'Dưới 60 triệu')
        self.assertContains(response, '60 – dưới 150 triệu')

    def test_giao_dich_rollback_neu_khong_tao_duoc_hang_kem(self):
        from django.db import IntegrityError
        old = list(ChinhSachHang.objects.order_by('pk').values())
        with patch.object(ChinhSachHang.objects,'create',side_effect=IntegrityError('simulate')):
            with self.assertRaises(LoiDuLieuSanPham):
                self.ctrl.taoPhienBanChinhSach(self.values(nguong_tu=Decimal(60000000)))
        self.assertEqual(list(ChinhSachHang.objects.order_by('pk').values()),old)

    def test_dieu_chinh_can_ly_do_mot_lich_su_khong_sua_don(self):
        kh = KhachHang.objects.get(ten_dang_nhap='cuahangb')
        before = LichSuHang.objects.count()
        orders = list(DonHang.objects.order_by('pk').values())
        url = self.url+'/dieu-chinh-hang'
        data = {'khach_hang':kh.pk, 'hang_moi':self.ranks['VANG'].pk,'ly_do':''}
        self.assertIn('ly_do',self.client.post(url,data).context['form_dieu_chinh'].errors)
        self.assertEqual(LichSuHang.objects.count(),before)
        response = self.client.post(url,{**data,'ly_do':'Điều chỉnh theo quyết định nhóm'})
        self.assertRedirects(response,self.url)
        kh.refresh_from_db()
        self.assertEqual(kh.hang_khach_hang,self.ranks['VANG'])
        self.assertEqual(LichSuHang.objects.count(),before+1)
        history = LichSuHang.objects.latest('pk')
        self.assertEqual((history.hang_cu,history.hang_moi,history.nguoi_thuc_hien_id),(self.ranks['BAC'],self.ranks['VANG'],self.qtv.pk))
        self.assertEqual(list(DonHang.objects.order_by('pk').values()),orders)
        self.assertContains(self.client.get(self.url+'/lich-su'),'Điều chỉnh theo quyết định nhóm')

    def test_chi_qtv_csrf_menu(self):
        self.assertContains(self.client.get(self.url),'href="'+self.url+'" data-menu="chinh_sach"')
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.qtv)
        self.assertEqual(client.post(self.url,{}).status_code,403)
        nv = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.client.force_login(nv)
        self.assertEqual(self.client.get(self.url).status_code,403)
        self.assertEqual(self.client.post(self.url,{}).status_code,403)
        with self.assertRaises(PermissionDenied):
            SanPhamGiaSiCtrl(nv).taoPhienBanChinhSach(self.values())
