"""UC28 b1–5/A1/A2; Q8(a), UC03 và kiểm quyền trên PostgreSQL."""
import os
import secrets
from io import StringIO
from unittest.mock import patch

from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.test import Client, TestCase
from m1_tai_khoan.dieu_khien import TaiKhoanCtrl, LoiTaiKhoan
from m1_tai_khoan.models import NguoiDung, NhanVien, KhachHang


class UC28Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.demo = secrets.token_urlsafe(24)
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': cls.demo}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        self.qtv = NguoiDung.objects.get(ten_dang_nhap='qtv')
        self.ctrl = TaiKhoanCtrl(self.qtv)
        self.client.force_login(self.qtv)
        self.url = '/noi-bo/quan-tri/nguoi-dung'

    def values(self, **changes):
        values = dict(ten_dang_nhap='nhanvienmoi',ho_ten='Nhân viên mới',email='nvnew@example.invalid',
            so_dien_thoai='0987999999',vai_tro='KHO',trang_thai='HOAT_DONG')
        values.update(changes)
        return values

    def test_tao_mat_khau_mot_lan_bam_va_ma_nv_khong_trung(self):
        with self.assertLogs('forme',level='INFO') as log:
            with self.captureOnCommitCallbacks(execute=True):
                response = self.client.post(self.url+'/them',self.values())
        self.assertEqual(response.status_code,200)
        temporary = response.context['mat_khau_tam']
        self.assertTrue(bool(temporary))
        self.assertEqual(response.content.decode().count(temporary),1)
        user = NhanVien.objects.get(ten_dang_nhap='nhanvienmoi')
        self.assertTrue(user.check_password(temporary))
        self.assertTrue(user.password != temporary)
        self.assertTrue(user.phai_doi_mat_khau)
        self.assertEqual(user.ma_nhan_vien,'NV-00006')
        self.assertIn('no-store',response['Cache-Control'])
        self.assertFalse(temporary in str(dict(self.client.session)))
        self.assertFalse(temporary in str(log.output))
        self.assertFalse(user.password in str(log.output))
        get = self.client.get(f'{self.url}/{user.pk}')
        self.assertFalse(temporary in get.content.decode())
        self.assertFalse(user.password in get.content.decode())
        self.assertFalse(get.context['mat_khau_tam'])
        second = self.ctrl.luuNhanVien(self.values(ten_dang_nhap='nhanvien2',email='',so_dien_thoai=''))
        self.assertEqual(NhanVien.objects.get(pk=second['nguoi_dung_id']).ma_nhan_vien,'NV-00007')
        self.assertEqual(NguoiDung.objects.count(),8)
        self.assertEqual(NhanVien.objects.count(),7)
        self.assertEqual(KhachHang.objects.count(),1)

    def test_dang_nhap_bat_doi_moi_trang_den_doi_mat_khau_va_doi_xong_thoat_gate(self):
        result = self.ctrl.luuNhanVien(self.values())
        temporary = result['mat_khau_tam']
        client = Client()
        response = client.post('/dang-nhap',{'ten_dang_nhap':'nhanvienmoi','mat_khau':temporary})
        self.assertRedirects(response,'/doi-mat-khau')
        for path in ['/','/san-pham','/noi-bo/kho/xuat-kho','/dang-ky','/noi-bo/quan-tri/nguoi-dung','/khong-ton-tai']:
            self.assertRedirects(client.get(path),'/doi-mat-khau')
        self.assertEqual(client.get('/dang-xuat').status_code,405)
        # Tài nguyên kỹ thuật không bị chuyển tới UC03.
        self.assertNotEqual(client.get('/static/khong-co.css').status_code,302)
        new = secrets.token_urlsafe(24)
        response = client.post('/doi-mat-khau',{'cu':temporary,'moi':new,'nhap_lai':new})
        self.assertRedirects(response,'/noi-bo/kho/xuat-kho')
        user = NguoiDung.objects.get(pk=result['nguoi_dung_id'])
        self.assertFalse(user.phai_doi_mat_khau)
        self.assertTrue(user.check_password(new))
        self.assertEqual(client.get('/noi-bo/kho/xuat-kho').status_code,200)

    def test_bat_doi_van_dang_xuat_duoc_bang_post(self):
        result = self.ctrl.luuNhanVien(self.values())
        client = Client()
        client.force_login(NguoiDung.objects.get(pk=result['nguoi_dung_id']))
        self.assertRedirects(client.post('/dang-xuat'),'/dang-nhap')
        self.assertNotIn('_auth_user_id',client.session)

    def test_khoa_mo_khoa_va_uc02_a2(self):
        user = NguoiDung.objects.get(ten_dang_nhap='kho')
        response = self.client.post(f'{self.url}/{user.pk}/khoa',{'khoa':'1'})
        self.assertRedirects(response,f'{self.url}/{user.pk}')
        user.refresh_from_db()
        self.assertEqual(user.trang_thai,'BI_KHOA')
        client = Client()
        response = client.post('/dang-nhap',{'ten_dang_nhap':'kho','mat_khau':self.demo})
        self.assertContains(response,'Tài khoản đang bị khóa, vui lòng liên hệ quản trị viên')
        self.assertNotIn('_auth_user_id',client.session)
        self.client.post(f'{self.url}/{user.pk}/khoa',{'khoa':'0'})
        user.refresh_from_db()
        self.assertEqual(user.trang_thai,'HOAT_DONG')
        self.assertRedirects(client.post('/dang-nhap',{'ten_dang_nhap':'kho','mat_khau':self.demo}),'/noi-bo/kho/xuat-kho')

    def test_tu_khoa_va_go_qtv_cuoi_cung_bi_chan(self):
        response = self.client.post(f'{self.url}/{self.qtv.pk}/khoa',{'khoa':'1'})
        self.assertContains(response,'Không được tự khóa')
        values = self.ctrl.layFormNguoiDung(self.qtv.pk)['initial']
        response = self.client.post(f'{self.url}/{self.qtv.pk}',{**{k:v or '' for k,v in values.items()},'vai_tro':'KHO'})
        self.assertContains(response,'Quản trị viên cuối cùng')
        self.qtv.refresh_from_db()
        self.assertEqual(self.qtv.trang_thai,'HOAT_DONG')
        self.assertEqual(NhanVien.objects.get(pk=self.qtv.pk).vai_tro,'QUAN_TRI')

    def test_qtv_khac_co_the_go_quyen_va_ghi_nhat_ky(self):
        other = self.ctrl.luuNhanVien(self.values(vai_tro='QUAN_TRI'))
        target = NguoiDung.objects.get(pk=other['nguoi_dung_id'])
        values = self.ctrl.layFormNguoiDung(target.pk)['initial']
        with self.assertLogs('forme',level='INFO') as log:
            with self.captureOnCommitCallbacks(execute=True):
                self.ctrl.luuNhanVien({**values,'vai_tro':'BAN_HANG'},target.pk)
        self.assertEqual(NhanVien.objects.get(pk=target.pk).vai_tro,'BAN_HANG')
        text = str(log.output)
        self.assertIn(f'nguoi_thuc_hien_id={self.qtv.pk}',text)
        self.assertIn(f'doi_tuong_id={target.pk}',text)
        self.assertIn('QUAN_TRI -> BAN_HANG',text)
        self.assertIn('HOAT_DONG -> HOAT_DONG',text)
        self.assertFalse(target.password in text)
        self.assertFalse(other['mat_khau_tam'] in text)

    def test_loc_dung_hai_bo_loc_danh_sach_ca_khach_va_nhan_vien_khong_xoa(self):
        response = self.client.get(self.url)
        self.assertEqual(list(response.context['form_loc'].fields),['vai_tro','trang_thai'])
        self.assertEqual(len(response.context['cac_nguoi_dung']),6)
        self.assertContains(response,'cuahangb')
        self.assertContains(response,'Thêm nhân viên')
        self.assertNotContains(response,'>Xóa<')
        for role,expected in [('KHACH_HANG',1),('KE_TOAN',2),('KHO',1),('QUAN_TRI',1)]:
            response = self.client.get(self.url,{'vai_tro':role})
            self.assertEqual(len(response.context['cac_nguoi_dung']),expected)
        kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.ctrl.khoaTaiKhoan(kho.pk)
        response = self.client.get(self.url,{'vai_tro':'KHO','trang_thai':'BI_KHOA'})
        self.assertEqual([r['nguoi_dung'].pk for r in response.context['cac_nguoi_dung']],[kho.pk])
        self.assertNotContains(self.client.get(f'{self.url}/{kho.pk}'),'>Xóa<')
        self.assertEqual(self.client.delete(f'{self.url}/{kho.pk}').status_code,405)
        self.assertEqual(self.client.get(f'{self.url}/{kho.pk}/khoa').status_code,405)
        self.assertEqual(self.client.post(f'{self.url}/{kho.pk}/xoa').status_code,404)

    def test_sua_khach_giu_ho_so_con_va_khong_gan_role_nv(self):
        kh = KhachHang.objects.get(ten_dang_nhap='cuahangb')
        response = self.client.get(f'{self.url}/{kh.pk}')
        self.assertNotIn('vai_tro',response.context['form'].fields)
        values = self.ctrl.layFormNguoiDung(kh.pk)['initial']
        response = self.client.post(f'{self.url}/{kh.pk}',{**values,'ho_ten':'Người liên hệ mới'})
        self.assertRedirects(response,f'{self.url}/{kh.pk}')
        kh.refresh_from_db()
        self.assertEqual(kh.ho_ten,'Người liên hệ mới')
        self.assertFalse(NhanVien.objects.filter(pk=kh.pk).exists())
        with self.assertRaises(LoiTaiKhoan):
            self.ctrl.luuNhanVien({**values,'vai_tro':'KHO'},kh.pk)

    def test_a1_guard_du_lieu_da_role_khong_ghi(self):
        before = NguoiDung.objects.count()
        for roles in [['KE_TOAN','BAN_HANG'],['KE_TOAN','KHO']]:
            with self.assertRaises(LoiTaiKhoan) as cm:
                self.ctrl.luuNhanVien(self.values(vai_tro=roles))
            self.assertIn('vai_tro',cm.exception.loi)
        self.assertEqual(NguoiDung.objects.count(),before)

    def test_csrf_va_kho_403_ca_ctrl(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.qtv)
        self.assertEqual(client.post(self.url+'/them',self.values()).status_code,403)
        self.assertContains(self.client.get(self.url),'href="'+self.url+'" data-menu="nguoi_dung"')
        self.assertContains(self.client.get(self.url),'aria-current="page">Người dùng</a>')
        kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.client.force_login(kho)
        self.assertEqual(self.client.get(self.url).status_code,403)
        self.assertEqual(self.client.post(self.url+'/them',self.values()).status_code,403)
        with self.assertRaises(PermissionDenied):
            TaiKhoanCtrl(kho).luuNhanVien(self.values())
