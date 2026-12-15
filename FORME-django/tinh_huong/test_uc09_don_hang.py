"""UC09 b1–4/A1, TC27: Từ chối truy cập và ghi nhật ký (Bảng PL.1)."""
import os
import secrets
from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from m1_tai_khoan.models import NguoiDung, KhachHang
from m1_tai_khoan.dieu_khien import TaiKhoanCtrl
from m2_san_pham_gia_si.models import BienThe
from m3_ban_hang.models import DonHang, ChiTietDonHang, LichSuTrangThaiDon, GioHang, DongGioHang, GiuHang
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl
from m4_kho_giao_hang.models import VanDon, TonKho
from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
from m6_hau_ban_hang.models import YeuCauHuyTra, ChiTietYeuCau


class UC09Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ,{'MAT_KHAU_DEMO':secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau',stdout=StringIO())

    def setUp(self):
        self.b = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.kh = KhachHang.objects.get(pk=self.b.pk)
        self.client.force_login(self.b)
        self.ctrl = BanHangCtrl(self.b)
        self.order = DonHang.objects.get(ma_don='DH-2610-0110')
        self.url = '/don-hang/'+self.order.ma_don

    def create_order(self,method='MUA_CHIU'):
        bt = BienThe.objects.get(sku='AO-A-DEN-M')
        self.ctrl.themGioHang(bt.san_pham_id,{bt.pk:50})
        ctrl = DatHangCtrl(self.b)
        draft = ctrl.lapDonNhap(self.b.pk,self.kh.layThongTinNhanHang(),method)
        with self.captureOnCommitCallbacks(execute=True):
            return ctrl.xacNhanDat(draft)

    def test_danh_sach_bon_mau_va_don_moi_loc_chi_trang_thai(self):
        self.assertEqual(len(self.ctrl.layDonCuaKhach()),4)
        new = self.create_order()
        response = self.client.get('/don-hang')
        orders = response.context['cac_don']
        self.assertEqual(len(orders),5)
        self.assertEqual(orders[0].pk,new.pk)
        self.assertEqual([(o.created_at,o.pk) for o in orders],sorted([(o.created_at,o.pk) for o in orders],reverse=True))
        self.assertEqual(list(response.context['form_loc'].fields),['trang_thai'])
        response = self.client.get('/don-hang',{'trang_thai':'SAN_SANG_XUAT'})
        self.assertEqual(len(response.context['cac_don']),2)
        self.assertTrue(all(o.trang_thai=='SAN_SANG_XUAT' for o in response.context['cac_don']))
        self.assertContains(response,'Sẵn sàng xuất kho')
        self.assertContains(response,'href="/don-hang" data-menu-khach="don_hang"')
        self.assertContains(self.client.get(f'/dat-hang/thanh-cong/{new.pk}'),f'href="/don-hang/{new.ma_don}"')

    def test_chi_tiet_co_nam_trang_thai_van_don_giao_dich_va_khong_ghi(self):
        models = [DonHang,ChiTietDonHang,LichSuTrangThaiDon,VanDon,GiaoDichThanhToan,YeuCauHuyTra,TonKho,GiuHang,GioHang,DongGioHang]
        before = [list(m.objects.order_by('pk').values()) for m in models]
        response = self.client.get(self.url)
        self.assertEqual(len(response.context['lich_su']),5)
        self.assertIsNotNone(response.context['van_don'])
        self.assertContains(response,response.context['van_don'].ma_van_don)
        self.assertContains(response,'Hoàn thành')
        self.assertContains(response,'Mua chịu')
        for label in ['Lịch sử trạng thái','Trạng thái thanh toán','Tiền hàng','Chiết khấu','Phí vận chuyển','Giao dịch','Yêu cầu hủy / trả / đổi']:
            self.assertContains(response,label)
        self.assertTrue(response.context['cac_giao_dich'])
        self.assertEqual([list(m.objects.order_by('pk').values()) for m in models],before)

    def test_nhan_thanh_toan_dung_cho_tra_truoc_va_cong_no_mua_chiu(self):
        # Bảng4.17/4.36: trang_thai_tt chỉ cho trả trước, mua chịu đọc khoản phải thu.
        for ma,label,balance in [('DH-2609-0051','Tất toán',0),('DH-2610-0087','Chưa đến hạn',2000000),('DH-2610-0110','Chưa đến hạn',4000000)]:
            with self.subTest(ma=ma):
                response = self.client.get('/don-hang/'+ma)
                self.assertNotContains(response,'Chưa thu')
                self.assertEqual(response.context['thanh_toan']['nhan'],label)
                self.assertEqual(response.context['thanh_toan']['so_du'],balance)
                row = next(o for o in self.ctrl.layDonCuaKhach() if o.ma_don==ma)
                self.assertEqual(row.thanh_toan['nhan'],label)
                self.assertEqual(row.thanh_toan['so_du'],balance)
        response = self.client.get('/don-hang/DH-2611-0142')
        self.assertEqual(response.context['thanh_toan']['nhan'],'—')
        self.assertNotContains(response,'Chưa thu')
        order = self.create_order('TRA_TRUOC')
        response = self.client.get('/don-hang/'+order.ma_don)
        self.assertEqual(response.context['thanh_toan']['nhan'],'Chưa thu')
        self.assertIsNone(response.context['thanh_toan']['so_du'])
        self.assertContains(response,'Chưa thu')

    def test_yeu_cau_tra_lien_quan_hien_dung_nhan(self):
        req = YeuCauHuyTra.objects.create(ma_yeu_cau='YC-UC09-001',don_hang=self.order,loai='TRA',ly_do='Kiểm tra hiển thị',
            trang_thai='CHO_DUYET',nguoi_xu_ly=None,duong_dan_anh_bang_chung='yeu_cau/test')
        ChiTietYeuCau.objects.create(yeu_cau_huy_tra=req,chi_tiet_don_hang=ChiTietDonHang.objects.filter(don_hang=self.order).first(),
            so_luong_yeu_cau=1,bien_the_doi=None)
        response = self.client.get(self.url)
        self.assertEqual(len(response.context['cac_yeu_cau']),1)
        self.assertContains(response,req.ma_yeu_cau)
        self.assertContains(response,'Chờ duyệt')
        self.assertContains(response,'Trả')

    def test_tc27_khach_khac_403_mot_dong_log_khong_lo_noi_dung(self):
        other = TaiKhoanCtrl().dangKy({'ten_dang_nhap':'khach_uc09','ten_cua_hang':'Khách khác UC09','ho_ten':'Người khác',
            'email':'khac09@example.invalid','so_dien_thoai':'0987444444','dia_chi':'Địa chỉ test', 'ma_so_thue':'','mat_khau':secrets.token_urlsafe(24)})
        self.client.force_login(other)
        self.assertEqual(self.client.get('/don-hang').context['cac_don'],[])
        with self.assertLogs('forme',level='INFO') as captured:
            response = self.client.get(self.url)
        self.assertEqual(response.status_code,403)
        self.assertEqual(len(captured.output),1)
        self.assertIn(f'nguoi_dung_id={other.pk}',captured.output[0])
        self.assertIn('ma_don='+self.order.ma_don,captured.output[0])
        for value in [self.order.ma_don,self.kh.ten_cua_hang,self.order.dia_chi_nhan]:
            self.assertNotContains(response,value,status_code=403)

    def test_nut_tra_truoc_het_han_van_duoc_tra_nhung_thu_du_thi_an(self):
        order = self.create_order('TRA_TRUOC')
        url = '/don-hang/'+order.ma_don
        response = self.client.get(url)
        self.assertTrue(response.context['hien_thanh_toan'])
        self.assertTrue(response.context['hien_yeu_cau'])
        self.assertContains(response,f'action="/thanh-toan/don/{order.ma_don}"')  # Lát 4.1: nút thật.
        # Lát 5.1: nút thật "Yêu cầu hủy đơn" (Hình 6.5) mở hộp thoại UC10.
        self.assertContains(response,f'href="/don-hang/{order.ma_don}/yeu-cau">Yêu cầu hủy đơn</a>')
        DonHang.objects.filter(pk=order.pk).update(trang_thai='CHO_XU_LY_NGOAI_LE',ly_do_ngoai_le='QUA_HAN_GIU',han_giu_hang=timezone.now()-timedelta(hours=1))
        self.assertTrue(self.client.get(url).context['hien_thanh_toan'])
        DonHang.objects.filter(pk=order.pk).update(ly_do_ngoai_le='THIEU_HANG_KHI_XUAT')
        self.assertFalse(self.client.get(url).context['hien_thanh_toan'])
        DonHang.objects.filter(pk=order.pk).update(trang_thai='CHO_THANH_TOAN',ly_do_ngoai_le=None,trang_thai_tt='DA_THU_DU')
        GiaoDichThanhToan.objects.create(ma_tham_chieu='GD-UC09-FULL',loai='THU',phuong_thuc='TIEN_MAT',so_tien=order.tong_thanh_toan,
            trang_thai='THANH_CONG',don_hang=order,thoi_diem=timezone.now())
        response = self.client.get(url)
        self.assertFalse(response.context['hien_thanh_toan'])
        self.assertNotContains(response,'Thanh toán ngay')

    def test_huy_chua_ban_giao_va_tra_doi_trong_bay_ngay(self):
        response = self.client.get(self.url)
        self.assertTrue(response.context['hien_yeu_cau'])
        self.assertEqual(response.context['loai_yeu_cau_hien'],['Trả','Đổi'])
        DonHang.objects.filter(pk=self.order.pk).update(ngay_giao_thanh_cong=timezone.now()-timedelta(days=8))
        self.assertFalse(self.client.get(self.url).context['hien_yeu_cau'])
        order = self.create_order()
        url = '/don-hang/'+order.ma_don
        DonHang.objects.filter(pk=order.pk).update(trang_thai='DA_XUAT')
        vd = VanDon.objects.create(ma_van_don='VD-UC09',don_hang=order,don_vi_van_chuyen='Giả lập',trang_thai='DA_TAO')
        self.assertEqual(self.client.get(url).context['loai_yeu_cau_hien'],['Hủy'])
        VanDon.objects.filter(pk=vd.pk).update(ngay_ban_giao=timezone.now())
        self.assertFalse(self.client.get(url).context['hien_yeu_cau'])
        DonHang.objects.filter(pk=order.pk).update(trang_thai='DA_HUY')
        self.assertFalse(self.client.get(url).context['hien_thanh_toan'])
        self.assertFalse(self.client.get(url).context['hien_yeu_cau'])

    def test_nhan_vien_403_khong_ton_tai_404(self):
        self.assertEqual(self.client.get('/don-hang/KHONG-TON-TAI').status_code,404)
        user = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.client.force_login(user)
        self.assertEqual(self.client.get('/don-hang').status_code,403)
        self.assertEqual(self.client.get(self.url).status_code,403)
        with self.assertRaises(PermissionDenied):
            BanHangCtrl(user).xemChiTietDon(self.order.ma_don)
