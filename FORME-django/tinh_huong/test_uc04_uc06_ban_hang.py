"""UC04–UC06: Hình 6.2–6.4, BR02/03/07, Q7; chưa thực hiện UC07."""
import os
import secrets
from datetime import timedelta
from decimal import Decimal
from io import StringIO
from unittest.mock import patch
from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.test import TestCase, Client, override_settings
from django.utils import timezone

from m1_tai_khoan.models import NguoiDung, KhachHang
from m1_tai_khoan.dieu_khien import TaiKhoanCtrl
from m2_san_pham_gia_si.models import SanPham, BienThe, BacGiaSi
from m3_ban_hang.models import GioHang, DongGioHang, GiuHang, DonHang
from m3_ban_hang.dieu_khien import BanHangCtrl, LoiBanHang
from m4_kho_giao_hang.models import TonKho


class UC04UC06Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ,{'MAT_KHAU_DEMO':secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau',stdout=StringIO())

    def setUp(self):
        self.b = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.ctrl = BanHangCtrl(self.b)
        self.client.force_login(self.b)
        self.sp = SanPham.objects.get(ma_san_pham='AO-A')
        self.den = BienThe.objects.get(sku='AO-A-DEN-M')
        self.trang = BienThe.objects.get(sku='AO-A-TRANG-M')
        self.kaki = BienThe.objects.get(san_pham__ma_san_pham='QUAN-K')
        self.url = f'/san-pham/{self.sp.pk}'

    def add(self, rows, sp=None):
        return self.client.post('/gio-hang/them',{'san_pham_id':(sp or self.sp).pk,
            **{f'sl_{bt.pk}':str(qty) for bt,qty in rows}})

    def test_gio_trong_khong_in_none(self):
        response = self.client.get('/gio-hang')
        self.assertNotContains(response,'>None<')
        self.assertContains(response,'Giỏ hàng trống')

    def test_the_moq_50_gia_thap_nhat_hien_hanh_khong_doc_cache(self):
        # Bộ mẫu có sẵn một giỏ rỗng; bỏ riêng fixture rỗng để chứng minh GET không tạo.
        GioHang.objects.filter(khach_hang_id=self.b.pk).delete()
        self.sp.moq = 999
        self.sp.save(update_fields=['moq'])
        BacGiaSi.objects.create(san_pham=self.sp,so_luong_tu=500,so_luong_den=None,don_gia=1,
            ngay_hieu_luc=timezone.localdate()+timedelta(days=1))
        response = self.client.get('/san-pham')
        cards = list(response.context['trang'])
        ao = next(c for c in cards if c['id']==self.sp.pk)
        self.assertEqual((ao['moq'],ao['gia']),(50,100000))
        self.assertContains(response,'MOQ 50 chiếc / sản phẩm')
        self.assertContains(response,'100.000 đ')
        self.assertContains(response,'Giỏ hàng (0)')
        self.assertEqual(GioHang.objects.count(),0)

    def test_loc_trang_cung_bien_the_khong_ket_qua_goi_y_bo_loc(self):
        response = self.client.get('/san-pham',{'mau':'Trắng'})
        self.assertEqual([c['id'] for c in response.context['trang']],[self.sp.pk])
        response = self.client.get('/san-pham',{'tu_khoa':'khong-co-san-pham-nay'})
        self.assertContains(response,'Không có sản phẩm phù hợp')
        self.assertContains(response,'bỏ bớt bộ lọc')
        response = self.client.get('/san-pham',{'tu_khoa':'AO-A','gia_tu':99000,'gia_den':101000})
        self.assertEqual(len(response.context['trang']),1)
        response = self.client.get('/san-pham',{'gia_tu':100001})
        self.assertEqual(len(response.context['trang']),0)

    def test_loc_mau_size_phai_khop_cung_mot_bien_the_dang_ban(self):
        BienThe.objects.filter(san_pham=self.sp,mau_sac='Trắng',kich_thuoc='L').update(trang_thai='NGUNG_BAN')
        response = self.client.get('/san-pham',{'mau':'Trắng','kich_thuoc':'L'})
        self.assertEqual(len(response.context['trang']),0)
        self.assertEqual(len(self.client.get('/san-pham',{'mau':'Trắng','kich_thuoc':'M'}).context['trang']),1)

    def test_san_pham_chua_gia_ngung_ban_khong_hien_va_a1(self):
        BacGiaSi.objects.filter(san_pham=self.sp).delete()
        self.assertNotIn(self.sp.pk,[c['id'] for c in self.ctrl.timSanPham({})['trang']])
        response = self.client.get(self.url)
        self.assertRedirects(response,'/san-pham')
        SanPham.objects.filter(pk=self.sp.pk).update(trang_thai='NGUNG_BAN')
        self.assertRedirects(self.client.get(self.url),'/san-pham')

    def test_phan_trang_tam_the_va_moi_nhat(self):
        for i in range(8):
            sp = SanPham.objects.create(ma_san_pham=f'TEST-{i}',ten_san_pham=f'Áo mới {i}',danh_muc=self.sp.danh_muc,trang_thai='DANG_BAN')
            BienThe.objects.create(san_pham=sp,sku=f'TEST-{i}-M',mau_sac='Đen',kich_thuoc='M',trang_thai='DANG_BAN')
            BacGiaSi.objects.create(san_pham=sp,so_luong_tu=1,so_luong_den=None,don_gia=1000,ngay_hieu_luc=timezone.localdate())
        response = self.client.get('/san-pham')
        page = response.context['trang']
        self.assertEqual(len(page),8)
        self.assertTrue(page.has_next())
        self.assertEqual([c['id'] for c in page],sorted([c['id'] for c in page],reverse=True))
        self.assertEqual(len(self.client.get('/san-pham',{'trang':2}).context['trang']),2)

    def test_chi_tiet_bac_3_phan_tram_dung_gia_ba_bac(self):
        response = self.client.get(self.url)
        self.assertEqual([(r['gia'],r['sau_ck']) for r in response.context['cac_bac']],
            [(120000,116400),(110000,106700),(100000,97000)])
        for label in ['Bảng giá sỉ','Sau CK hạng Bạc 3%','Chọn số lượng theo màu × size','116.400 đ','106.700 đ','97.000 đ']:
            self.assertContains(response,label)

    def test_ba_nhan_q7_va_khong_lo_ton_trong_context_html(self):
        other = BienThe.objects.filter(san_pham=self.sp).exclude(pk__in=[self.den.pk,self.trang.pk]).first()
        for bt,qty in [(self.den,0),(self.trang,49),(other,50)]:
            TonKho.objects.filter(bien_the=bt).update(ton_thuc_te=qty,ton_da_giu=0)
        response = self.client.get(self.url)
        cells = {r['id']:r for r in response.context['cac_o']}
        self.assertEqual([cells[b.pk]['nhan'] for b in [self.den,self.trang,other]],['Hết hàng','Sắp hết','Còn hàng'])
        TonKho.objects.filter(bien_the=self.den).update(ton_thuc_te=987654321,ton_da_giu=123456789)
        response = self.client.get(self.url)
        self.assertNotContains(response,'987654321')
        self.assertNotContains(response,'123456789')
        for key in ['ton_thuc_te','ton_da_giu','kha_dung','gia_von']:
            self.assertNotContains(response,key)
            self.assertTrue(all(key not in c for c in response.context['cac_o']))
        with override_settings(BANSI={'NGUONG_SAP_HET':60}):
            response = self.client.get(self.url)
            cells = {r['id']:r for r in response.context['cac_o']}
            self.assertEqual(cells[other.pk]['nhan'],'Sắp hết')

    def test_nhan_the_lay_tinh_trang_tot_nhat_theo_quyet_dinh_nguoi_dung(self):
        TonKho.objects.filter(bien_the__san_pham=self.sp).update(ton_thuc_te=0,ton_da_giu=0)
        def label():
            return next(c['nhan'] for c in self.ctrl.timSanPham({})['trang'] if c['id']==self.sp.pk)
        self.assertEqual(label(),'Hết hàng')
        TonKho.objects.filter(bien_the=self.den).update(ton_thuc_te=49)
        self.assertEqual(label(),'Sắp hết')
        TonKho.objects.filter(bien_the=self.trang).update(ton_thuc_te=50)
        self.assertEqual(label(),'Còn hàng')
        BienThe.objects.filter(pk=self.trang.pk).update(trang_thai='NGUNG_BAN')
        self.assertEqual(label(),'Sắp hết')

    def test_them_50_roi_10_con_60_va_cap_nhat_thoi_diem(self):
        self.assertRedirects(self.add([(self.den,50)]),'/gio-hang')
        cart = GioHang.objects.get(khach_hang_id=self.b.pk)
        old = cart.updated_at
        self.assertRedirects(self.add([(self.den,10)]),'/gio-hang')
        self.assertEqual(DongGioHang.objects.get(gio_hang=cart,bien_the=self.den).so_luong,60)
        cart.refresh_from_db()
        self.assertGreater(cart.updated_at,old)
        self.assertEqual(GioHang.objects.count(),1)
        self.assertContains(self.client.get('/gio-hang'),'Giỏ hàng (1)')

    def test_50_den_50_trang_100_50_gia_110000_tien_11000000(self):
        self.add([(self.den,50),(self.trang,50)])
        response = self.client.get('/gio-hang')
        group = response.context['cac_nhom'][0]
        self.assertEqual((group['tong_so_luong'],group['moq'],group['don_gia'],group['thanh_tien']),(100,50,110000,11000000))
        self.assertEqual(response.context['tam_tinh'],Decimal(11000000))
        for text in ['100/50','110.000 đ','11.000.000 đ','Giỏ hàng (2)','Tạm tính tiền hàng','Đặt hàng']:
            self.assertContains(response,text)
        for text in ['Hình thức thanh toán','Hạn mức','Người nhận','Tổng thanh toán']:
            self.assertNotContains(response,text)
        self.assertContains(response,'href="/dat-hang">Đặt hàng</a>')

    def test_kaki_20_chua_moq_de_gia_trong_thieu10_van_luu(self):
        self.assertRedirects(self.add([(self.kaki,20)],self.kaki.san_pham),'/gio-hang')
        response = self.client.get('/gio-hang')
        self.assertContains(response,'còn thiếu 10 chiếc')
        self.assertContains(response,'20/30')
        group = response.context['cac_nhom'][0]
        self.assertEqual((group['thieu'],group['don_gia'],group['thanh_tien']),(10,None,None))
        self.assertEqual(DongGioHang.objects.get().so_luong,20)

    def test_0_am_thap_phan_khong_ghi_ca_yeu_cau_va_loi_o_dong(self):
        self.add([(self.den,50)])
        before = list(DongGioHang.objects.values())
        for qty in [0,-1,'1.5']:
            response = self.add([(self.den,10),(self.trang,qty)])
            self.assertEqual(response.status_code,200)
            self.assertIn(f'sl_{self.trang.pk}',response.context['form'].errors)
            self.assertEqual(list(DongGioHang.objects.values()),before)
            row = DongGioHang.objects.get()
            response = self.client.post('/gio-hang/sua',{'dong_id':row.pk,'so_luong':qty})
            self.assertEqual(response.status_code,200)
            self.assertEqual(list(DongGioHang.objects.values()),before)
        with self.assertRaises(LoiBanHang):
            self.ctrl.suaDongGioHang(row.pk,None)

    def test_sua_xoa_dong_tinh_lai_va_khong_giu_hang_khong_tao_don(self):
        stocks = list(TonKho.objects.order_by('pk').values())
        hold = list(GiuHang.objects.order_by('pk').values())
        orders = DonHang.objects.count()
        self.add([(self.den,50),(self.trang,50)])
        row = DongGioHang.objects.get(bien_the=self.den)
        self.assertRedirects(self.client.post('/gio-hang/sua',{'dong_id':row.pk,'so_luong':60}),'/gio-hang')
        self.assertEqual(self.ctrl.layGioHang()['tam_tinh'],12100000)
        self.assertRedirects(self.client.post('/gio-hang/xoa',{'dong_id':row.pk}),'/gio-hang')
        self.assertEqual(self.ctrl.layGioHang()['tam_tinh'],6000000)
        self.assertEqual(list(TonKho.objects.order_by('pk').values()),stocks)
        self.assertEqual(list(GiuHang.objects.order_by('pk').values()),hold)
        self.assertEqual(DonHang.objects.count(),orders)

    def test_bien_the_ngung_ban_khong_chon_gio_danh_dau_yeu_cau_xoa(self):
        self.add([(self.den,50)])
        BienThe.objects.filter(pk=self.den.pk).update(trang_thai='NGUNG_BAN')
        detail = self.client.get(self.url)
        self.assertNotIn(f'sl_{self.den.pk}',detail.context['form'].fields)
        self.assertContains(detail,'Ngừng bán')
        cart = self.client.get('/gio-hang')
        self.assertContains(cart,'Hãy xóa dòng trước khi đặt hàng')
        with self.assertRaises(LoiBanHang):
            self.ctrl.themGioHang(self.sp.pk,{self.den.pk:10})
        self.assertEqual(DongGioHang.objects.get().so_luong,50)

    def test_khach_khac_khong_sua_xoa_gio_cua_b(self):
        self.add([(self.den,50)])
        row = DongGioHang.objects.get()
        other = TaiKhoanCtrl().dangKy({'ten_dang_nhap':'cuahanga','ten_cua_hang':'Cửa hàng A','ho_ten':'Khách A',
            'email':'a@example.invalid','so_dien_thoai':'0987000000','dia_chi':'Địa chỉ A','ma_so_thue':'','mat_khau':secrets.token_urlsafe(24)})
        self.client.force_login(other)
        self.assertEqual(len(self.client.get('/gio-hang').context['cac_nhom']),0)
        self.assertEqual(self.client.post('/gio-hang/sua',{'dong_id':row.pk,'so_luong':99}).status_code,403)
        self.assertEqual(self.client.post('/gio-hang/xoa',{'dong_id':row.pk}).status_code,403)
        row.refresh_from_db()
        self.assertEqual(row.so_luong,50)

    def test_nhan_vien_403_csrf_va_post_only(self):
        c = Client(enforce_csrf_checks=True)
        c.force_login(self.b)
        self.assertEqual(c.post('/gio-hang/them',{'san_pham_id':self.sp.pk,f'sl_{self.den.pk}':50}).status_code,403)
        for path in ['/gio-hang/them','/gio-hang/sua','/gio-hang/xoa']:
            self.assertEqual(self.client.get(path).status_code,405)
        nv = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.client.force_login(nv)
        for path in ['/san-pham',self.url,'/gio-hang']:
            self.assertEqual(self.client.get(path).status_code,403)
        self.assertEqual(self.add([(self.den,50)]).status_code,403)
        with self.assertRaises(PermissionDenied):
            BanHangCtrl(nv).layGioHang()
