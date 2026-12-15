"""UC13 / Hình 3.10, BR12, BR14. Bảng PL.1:
TC18: Đơn vị vận chuyển báo giao thành công hai lần -> Một bút toán BAN_HANG; một khoản phải thu nếu mua chịu.
"""
import os
import re
import secrets
from datetime import timedelta
from decimal import Decimal
from html import unescape
from io import StringIO
from unittest.mock import patch

from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from m1_tai_khoan.models import NguoiDung, KhachHang
from m2_san_pham_gia_si.models import BienThe
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl
from m3_ban_hang.models import DonHang, GiuHang, LichSuTrangThaiDon
from m4_kho_giao_hang.dieu_khien import GiaoHangCtrl, KhoCtrl
from m4_kho_giao_hang.models import PhieuNhap, PhieuXuat, VanDon
from m5_tai_chinh_cong_no.models import ButToanGhiNhan, KhoanPhaiThu
from tich_hop.van_chuyen import VanChuyenAdapter

WEBHOOK = '/tich-hop/van-chuyen/webhook'


class UC13Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO':secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        cache.clear()
        self.kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.seller = NguoiDung.objects.get(ten_dang_nhap='banhang')
        self.b = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.den = BienThe.objects.get(sku='AO-A-DEN-M')
        self.trang = BienThe.objects.get(sku='AO-A-TRANG-M')
        self.order = self.don_da_xuat('MUA_CHIU')
        self.client.force_login(self.seller)
        self.url = '/noi-bo/ban-hang/giao-hang'

    def don_da_xuat(self, hinh_thuc):
        # Ví dụ xuyên suốt: 50 Đen/M + 50 Trắng/M, giá bậc 110.000, B hạng Bạc.
        BanHangCtrl(self.b).themGioHang(self.den.san_pham_id,{self.den.pk:50,self.trang.pk:50})
        dat = DatHangCtrl(self.b)
        draft = dat.lapDonNhap(self.b.pk,KhachHang.objects.get(pk=self.b.pk).layThongTinNhanHang(),hinh_thuc)
        with self.captureOnCommitCallbacks(execute=True):
            order = dat.xacNhanDat(draft)
        if hinh_thuc == 'TRA_TRUOC':
            # Dàn dựng kết quả UC08 (lát 4.1 chưa làm): đã thu đủ, giữ hàng không còn hạn (BR08).
            DonHang.objects.filter(pk=order.pk).update(trang_thai='SAN_SANG_XUAT',trang_thai_tt='DA_THU_DU',han_giu_hang=None)
            GiuHang.objects.filter(don_hang=order).update(het_han_luc=None)
        kho = KhoCtrl(self.kho)
        kho.batDauChuanBi(order.pk)
        kho.xacNhanXuat(order.pk,[{'sku':self.den.sku,'so_luong':50},{'sku':self.trang.sku,'so_luong':50}])
        order.refresh_from_db()
        self.assertEqual(order.trang_thai,'DA_XUAT')
        return order

    def tao_va_ban_giao(self, order=None):
        order = order or self.order
        self.assertRedirects(self.client.post(f'{self.url}/{order.pk}/tao-van-don'),self.url)
        self.assertRedirects(self.client.post(f'{self.url}/{order.pk}/ban-giao'),self.url)
        return VanDon.objects.get(don_hang=order)

    def webhook(self, ma, trang_thai, chu_ky=None):
        return self.client.post(WEBHOOK,{'ma_van_don':ma,'trang_thai':trang_thai,
                                         'chu_ky':chu_ky or VanChuyenAdapter.kyDuLieu(ma,trang_thai)})

    def test_luong_chinh_mua_chiu_va_tc18_gui_hai_lan(self):
        self.assertContains(self.client.get(self.url),self.order.ma_don)
        van_don = self.tao_va_ban_giao()
        self.assertEqual((van_don.trang_thai,van_don.don_vi_van_chuyen),('DANG_GIAO','Vận chuyển giả lập'))
        self.assertIsNotNone(van_don.ngay_ban_giao)
        self.order.refresh_from_db()
        self.assertEqual(self.order.trang_thai,'DANG_GIAO')
        with self.assertLogs('forme',level='INFO') as log, self.captureOnCommitCallbacks(execute=True):
            response = self.webhook(van_don.ma_van_don,'THANH_CONG')
        self.assertEqual(response.status_code,200)
        self.assertFalse(response.json()['lap_lai'])
        self.assertTrue(any('UC13 thong_bao_khach' in s for s in log.output))  # b8.
        self.order.refresh_from_db()
        van_don.refresh_from_db()
        self.assertEqual(self.order.trang_thai,'HOAN_THANH')
        self.assertEqual(self.order.ngay_giao_thanh_cong,van_don.ngay_giao_thanh_cong)
        bt = ButToanGhiNhan.objects.get(don_hang=self.order,loai='BAN_HANG')
        # docs/03 3.9 bước 8: 11.000.000 / 330.000 / 7.000.000.
        self.assertEqual((bt.doanh_thu,bt.chiet_khau,bt.hang_tra_lai,bt.gia_von,bt.giam_cong_no),
                         (Decimal(11000000),Decimal(330000),0,Decimal(7000000),0))
        self.assertEqual(bt.gia_von,PhieuXuat.objects.get(don_hang=self.order).tong_gia_von)
        ngay = timezone.localdate(van_don.ngay_giao_thanh_cong)
        self.assertEqual(bt.ngay_ghi_nhan,ngay)
        kpt = KhoanPhaiThu.objects.get(don_hang=self.order)
        self.assertEqual(self.order.so_ngay_no,15)
        self.assertEqual((kpt.so_tien_goc,kpt.so_du,kpt.trang_thai,kpt.ngay_ghi_nhan,kpt.ngay_den_han),
                         (Decimal(10820000),Decimal(10820000),'CHUA_DEN_HAN',ngay,ngay+timedelta(days=15)))
        # TC18: gửi lần hai -> trả kết quả cũ, không ghi thêm.
        history = LichSuTrangThaiDon.objects.filter(don_hang=self.order).count()
        again = self.webhook(van_don.ma_van_don,'THANH_CONG')
        self.assertEqual(again.status_code,200)
        self.assertTrue(again.json()['lap_lai'])
        self.assertEqual(again.json()['but_toan_id'],bt.pk)
        self.assertEqual(ButToanGhiNhan.objects.filter(don_hang=self.order,loai='BAN_HANG').count(),1)
        self.assertEqual(KhoanPhaiThu.objects.filter(don_hang=self.order).count(),1)
        self.assertEqual(LichSuTrangThaiDon.objects.filter(don_hang=self.order).count(),history)

    def test_webhook_sai_chu_ky_403_khong_ghi(self):
        van_don = self.tao_va_ban_giao()
        response = self.webhook(van_don.ma_van_don,'THANH_CONG',chu_ky='0'*64)
        self.assertEqual(response.status_code,403)
        response = self.webhook(van_don.ma_van_don,'THANH_CONG',chu_ky=VanChuyenAdapter.kyDuLieu(van_don.ma_van_don,'GIAO_LAI'))
        self.assertEqual(response.status_code,403)
        van_don.refresh_from_db()
        self.order.refresh_from_db()
        self.assertEqual((van_don.trang_thai,self.order.trang_thai),('DANG_GIAO','DANG_GIAO'))
        self.assertFalse(ButToanGhiNhan.objects.filter(don_hang=self.order).exists())
        self.assertEqual(self.client.get(WEBHOOK).status_code,405)

    def test_br12_mot_van_don_va_chua_ban_giao_khong_nhan_cap_nhat(self):
        ctrl = GiaoHangCtrl(self.seller)
        first = ctrl.taoVanDon(self.order.pk)
        self.assertEqual(ctrl.taoVanDon(self.order.pk).pk,first.pk)
        self.assertEqual(VanDon.objects.filter(don_hang=self.order).count(),1)
        response = self.webhook(first.ma_van_don,'THANH_CONG')  # DA_TAO: chưa bàn giao.
        self.assertEqual(response.status_code,409)
        first.refresh_from_db()
        self.assertEqual(first.trang_thai,'DA_TAO')
        self.assertFalse(ButToanGhiNhan.objects.filter(don_hang=self.order).exists())

    def test_thong_bao_tao_van_don_chi_hien_mot_lan(self):
        # Người soát 08/12 18:45: "Đã tạo vận đơn …" hiện hai lần (đầu trang và trong khung). Chỉ một lần.
        self.client.force_login(self.seller)
        page = self.client.post(f'{self.url}/{self.order.pk}/tao-van-don', follow=True)
        ma = VanDon.objects.get(don_hang=self.order).ma_van_don
        self.assertEqual(page.content.decode().count(f'Đã tạo vận đơn {ma}.'), 1)
        page = self.client.post(f'{self.url}/{self.order.pk}/tao-van-don')  # BR12: đã có vận đơn -> lỗi một lần.
        self.assertEqual(page.status_code, 302)
        page = self.client.post(f'{self.url}/{self.order.pk}/ban-giao', follow=True)
        self.assertEqual(page.content.decode().count('Đã xác nhận bàn giao.'), 1)

    def test_a1_loi_ket_noi_nhap_ma_thu_cong_va_ma_trung_bi_chan(self):
        self.client.force_login(self.kho)
        self.client.post('/gia-lap/van-chuyen/loi-ket-noi')  # Nút "Lỗi kết nối khi tạo vận đơn".
        self.client.force_login(self.seller)
        page = self.client.post(f'{self.url}/{self.order.pk}/tao-van-don')
        self.assertContains(page,'Không kết nối được đơn vị vận chuyển. Nhập mã vận đơn thủ công.',count=1)
        self.assertContains(page,'name="ma_van_don"')
        self.assertFalse(VanDon.objects.filter(don_hang=self.order).exists())
        used = VanDon.objects.exclude(don_hang=self.order).first().ma_van_don  # Vận đơn mẫu của đơn khác.
        page = self.client.post(f'{self.url}/{self.order.pk}/tao-van-don',{'ma_van_don':used})
        self.assertContains(page,f'Mã vận đơn {used} đã dùng cho đơn khác.')
        self.assertFalse(VanDon.objects.filter(don_hang=self.order).exists())
        self.assertRedirects(self.client.post(f'{self.url}/{self.order.pk}/tao-van-don',{'ma_van_don':'VD-TAY-001'}),self.url)
        self.assertEqual(VanDon.objects.get(don_hang=self.order).ma_van_don,'VD-TAY-001')
        # Cờ lỗi chỉ dùng một lần: đã bị tiêu ở lần tạo vận đơn lỗi.
        from gia_lap.van_chuyen import KHOA_LOI_KET_NOI
        self.assertIsNone(cache.get(KHOA_LOI_KET_NOI))

    def test_a2_giao_lai_don_van_dang_giao_roi_thanh_cong(self):
        van_don = self.tao_va_ban_giao()
        self.assertEqual(self.webhook(van_don.ma_van_don,'GIAO_LAI').status_code,200)
        van_don.refresh_from_db()
        self.order.refresh_from_db()
        self.assertEqual((van_don.trang_thai,self.order.trang_thai),('GIAO_LAI','DANG_GIAO'))
        self.assertFalse(ButToanGhiNhan.objects.filter(don_hang=self.order).exists())
        self.assertEqual(self.webhook(van_don.ma_van_don,'GIAO_LAI').status_code,200)
        self.assertEqual(self.webhook(van_don.ma_van_don,'THANH_CONG').status_code,200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.trang_thai,'HOAN_THANH')

    def test_a3_hoan_hang_giao_that_bai_mot_phieu_hoan_nhap_nhap(self):
        van_don = self.tao_va_ban_giao()
        self.assertEqual(self.webhook(van_don.ma_van_don,'HOAN_HANG').status_code,200)
        self.assertEqual(self.webhook(van_don.ma_van_don,'HOAN_HANG').status_code,200)  # Lặp.
        self.order.refresh_from_db()
        self.assertEqual(self.order.trang_thai,'GIAO_THAT_BAI')
        px = PhieuXuat.objects.get(don_hang=self.order,loai='BAN_HANG')
        pn = PhieuNhap.objects.get(phieu_xuat_goc=px)
        self.assertEqual((pn.loai,pn.trang_thai,pn.nhan_vien_id,pn.ngay_xac_nhan),('HOAN_NHAP','NHAP',px.nhan_vien_id,None))
        self.assertFalse(ButToanGhiNhan.objects.filter(don_hang=self.order).exists())
        self.assertFalse(KhoanPhaiThu.objects.filter(don_hang=self.order).exists())
        self.assertEqual(self.webhook(van_don.ma_van_don,'THANH_CONG').status_code,409)  # A4: giữ trạng thái gần nhất.
        # Cùng cập nhật bị từ chối, gửi từ trang giả lập (quay_lai=1): 303 về trang giả lập kèm lỗi, không đổi gì.
        response = self.client.post(WEBHOOK,{'ma_van_don':van_don.ma_van_don,'trang_thai':'THANH_CONG','quay_lai':'1',
                                             'chu_ky':VanChuyenAdapter.kyDuLieu(van_don.ma_van_don,'THANH_CONG')})
        self.assertEqual((response.status_code,response['Location']),(303,'/gia-lap/van-chuyen'))
        self.order.refresh_from_db()
        self.assertEqual(self.order.trang_thai,'GIAO_THAT_BAI')

    def test_tra_truoc_giao_xong_khong_tao_khoan_phai_thu(self):
        prepaid = self.don_da_xuat('TRA_TRUOC')
        van_don = self.tao_va_ban_giao(prepaid)
        self.assertEqual(self.webhook(van_don.ma_van_don,'THANH_CONG').status_code,200)
        prepaid.refresh_from_db()
        self.assertEqual(prepaid.trang_thai,'HOAN_THANH')
        self.assertTrue(ButToanGhiNhan.objects.filter(don_hang=prepaid,loai='BAN_HANG').exists())
        self.assertFalse(KhoanPhaiThu.objects.filter(don_hang=prepaid).exists())

    def test_a4_cap_nhat_thu_cong_bat_buoc_ly_do_bang_chung(self):
        van_don = self.tao_va_ban_giao()
        url = f'{self.url}/{self.order.pk}/cap-nhat-thu-cong'
        page = self.client.post(url,{'ma_van_don':van_don.ma_van_don,'trang_thai':'THANH_CONG','ly_do':'Mất đồng bộ'})
        self.assertContains(page,'Trường này là bắt buộc.')
        self.order.refresh_from_db()
        self.assertEqual(self.order.trang_thai,'DANG_GIAO')
        with self.assertRaisesMessage(Exception,'lý do và bằng chứng'):
            GiaoHangCtrl(self.seller).capNhatTrangThai(van_don.ma_van_don,'THANH_CONG',lyDo='x',bangChung=' ')
        self.assertRedirects(self.client.post(url,{'ma_van_don':van_don.ma_van_don,'trang_thai':'THANH_CONG',
            'ly_do':'Không đồng bộ được trạng thái','bang_chung':'Ảnh ký nhận /chung-tu/ky-nhan-01.jpg'}),self.url)
        self.order.refresh_from_db()
        self.assertEqual(self.order.trang_thai,'HOAN_THANH')
        last = LichSuTrangThaiDon.objects.filter(don_hang=self.order).latest('pk')
        self.assertEqual(last.nguoi_thuc_hien_id,self.seller.pk)
        self.assertEqual(last.ly_do,'Cập nhật thủ công: Không đồng bộ được trạng thái; bằng chứng: Ảnh ký nhận /chung-tu/ky-nhan-01.jpg')
        self.assertEqual(KhoanPhaiThu.objects.filter(don_hang=self.order).count(),1)

    def test_quyen_nv_kho_403_va_ctrl(self):
        self.client.force_login(self.kho)
        self.assertEqual(self.client.get(self.url).status_code,403)
        self.assertEqual(self.client.post(f'{self.url}/{self.order.pk}/tao-van-don').status_code,403)
        with self.assertRaises(PermissionDenied):
            GiaoHangCtrl(self.kho).taoVanDon(self.order.pk)
        self.client.force_login(self.b)
        self.assertEqual(self.client.get(self.url).status_code,403)

    def test_trang_gia_lap_du_nam_nut_va_form_gui_qua_webhook(self):
        van_don = self.tao_va_ban_giao()
        self.client.logout()
        self.assertEqual(self.client.get('/gia-lap/van-chuyen').status_code,404)  # DEBUG tắt, chưa đăng nhập.
        self.client.force_login(self.seller)
        page = self.client.get('/gia-lap/van-chuyen')
        html = page.content.decode()
        for nhan in ('Giao thành công','Giao không thành công, giao lại','Hoàn hàng',
                     'Gửi lại sự kiện giao thành công','Lỗi kết nối khi tạo vận đơn'):
            self.assertIn(nhan,html)
        # Lấy đúng form "Giao thành công" của vận đơn và gửi như trình duyệt.
        forms = re.findall(r'<form method="post" action="/tich-hop/van-chuyen/webhook">(.*?)</form>',html)
        data = None
        for f in forms:
            fields = dict(re.findall(r'name="(\w+)" value="([^"]*)"',f))
            if fields.get('ma_van_don') == van_don.ma_van_don and 'Giao thành công<' in f and 'Gửi lại' not in f:
                data = {k:unescape(v) for k,v in fields.items()}
        self.assertEqual(data['trang_thai'],'THANH_CONG')
        self.assertEqual(data['quay_lai'],'1')
        # Cách 1: form trang giả lập gửi kèm quay_lai=1 -> 303 về đúng đường cố định, kèm thông báo.
        response = self.client.post(WEBHOOK,data)
        self.assertEqual(response.status_code,303)
        self.assertEqual(response['Location'],'/gia-lap/van-chuyen')
        html = self.client.get('/gia-lap/van-chuyen').content.decode()
        self.assertIn(f'Vận đơn {van_don.ma_van_don}: Giao thành công; đơn {self.order.ma_don}: Hoàn thành.',html)
        # Không nhận URL tùy ý: trường lạ (next, quay_lai là URL) không đổi đích.
        response = self.client.post(WEBHOOK,{**data,'quay_lai':'https://vi-du.invalid/','next':'https://vi-du.invalid/'})
        self.assertEqual(response.status_code,200)  # quay_lai khác '1' -> JSON như cũ.
        self.assertEqual(response.json()['lap_lai'],True)
        response = self.client.post(WEBHOOK,{**data,'next':'https://vi-du.invalid/'})
        self.assertEqual(response['Location'],'/gia-lap/van-chuyen')
        self.assertIn('sự kiện lặp, không ghi lần hai',self.client.get('/gia-lap/van-chuyen').content.decode())
        # Sai chữ ký kèm quay_lai=1 vẫn 403 JSON, không chuyển hướng.
        response = self.client.post(WEBHOOK,{**data,'chu_ky':'0'*64})
        self.assertEqual(response.status_code,403)
        self.assertEqual(response.json()['loi'],'Sai chữ ký.')
        # Cách 2: không có quay_lai -> JSON như hiện tại (bên vận chuyển gọi máy-máy, không phiên).
        self.client.logout()
        data.pop('quay_lai')
        self.assertEqual(self.client.post(WEBHOOK,data).status_code,200)
        self.assertEqual(self.client.post(WEBHOOK,data).json()['lap_lai'],True)
        self.assertEqual(ButToanGhiNhan.objects.filter(don_hang=self.order,loai='BAN_HANG').count(),1)
