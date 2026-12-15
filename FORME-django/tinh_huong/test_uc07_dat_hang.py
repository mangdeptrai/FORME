"""UC07 Bảng 2.12/Hình 3.3; kết quả TC01–05, TC08 chép Bảng PL.1.
TC01: Không tạo đơn; báo sản phẩm A còn thiếu 1 áo.
TC02: Cộng gộp thành 100 áo của sản phẩm A; áp dụng bậc giá 100–299.
TC03: Không cộng chéo giữa hai sản phẩm; cả A và B đều chưa đạt MOQ.
TC04: Tổng 10.820.000 đ; nghĩa vụ sau đặt 19.320.000 đ; hạn mức còn 680.000 đ.
TC05: Từ chối mua chịu; vẫn cho chọn trả trước.
TC08: Đơn cũ giữ nguyên tỷ lệ chiết khấu và thời hạn nợ đã chụp.
TC06/07 đồng thời thuộc 2.5, không viết tại đây.
"""
import os
import secrets
from copy import deepcopy
from datetime import timedelta
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.db import connection, IntegrityError
from django.test import TestCase, TransactionTestCase, Client
from django.utils import timezone

from m1_tai_khoan.models import NguoiDung, KhachHang
from m1_tai_khoan.dieu_khien import TaiKhoanCtrl
from m2_san_pham_gia_si.models import SanPham, BienThe, BacGiaSi, ChinhSachHang
from m3_ban_hang.models import GioHang, DongGioHang, DonHang, ChiTietDonHang, GiuHang, LichSuTrangThaiDon
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl, LoiDatHang, DonNhapThayDoi, KhongDuHanMuc, ThieuTonKho
from m4_kho_giao_hang.models import TonKho
from m5_tai_chinh_cong_no.models import KhoanPhaiThu


class UC07Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ,{'MAT_KHAU_DEMO':secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau',stdout=StringIO())

    def setUp(self):
        self.b = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.kh = KhachHang.objects.get(pk=self.b.pk)
        self.ctrl = DatHangCtrl(self.b)
        self.client.force_login(self.b)
        self.sp = SanPham.objects.get(ma_san_pham='AO-A')
        self.den = BienThe.objects.get(sku='AO-A-DEN-M')
        self.trang = BienThe.objects.get(sku='AO-A-TRANG-M')
        self.nhan = self.kh.layThongTinNhanHang()

    def add(self,a=50,b=50):
        rows = {self.den.pk:a}
        if b:
            rows[self.trang.pk]=b
        BanHangCtrl(self.b).themGioHang(self.sp.pk,rows)

    def draft(self,method='MUA_CHIU'):
        return self.ctrl.lapDonNhap(self.kh.pk,self.nhan,method)

    def finish(self,draft,convert=False):
        # TestCase có outer transaction kỹ thuật; execute callback mô phỏng commit thật tt38→39.
        with self.captureOnCommitCallbacks(execute=True):
            return self.ctrl.xacNhanChuyenTraTruoc(draft) if convert else self.ctrl.xacNhanDat(draft)

    def snapshot(self):
        return [list(m.objects.order_by('pk').values()) for m in
            [DonHang,ChiTietDonHang,GiuHang,LichSuTrangThaiDon,TonKho,GioHang,DongGioHang]]

    def test_tc01_49_ao_a_thieu1_khong_tao_don(self):
        self.add(49,0)
        before = self.snapshot()
        with self.assertRaises(LoiDatHang) as cm:
            self.draft()
        self.assertIn('Áo thun A còn thiếu 1 chiếc',str(cm.exception))
        self.assertEqual(self.snapshot(),before)

    def test_tc02_50_den_50_trang_tong100_bac100_299_nhap_chua_ghi_db(self):
        self.add()
        before = self.snapshot()
        response = self.client.post('/dat-hang/nhap',{**self.nhan,'hinh_thuc_tt':'MUA_CHIU'})
        self.assertRedirects(response,'/dat-hang/xac-nhan')
        draft = self.client.session['uc07_don_nhap']
        self.assertEqual(sum(r['so_luong'] for r in draft['cac_dong']),100)
        self.assertEqual([Decimal(r['don_gia']) for r in draft['cac_dong']],[110000,110000])
        self.assertEqual(Decimal(draft['tong_thanh_toan']),10820000)
        self.assertEqual(self.snapshot(),before)
        self.assertContains(self.client.get('/dat-hang/xac-nhan'),'Xác nhận đặt hàng')

    def test_tc03_khong_cong_cheo_30_ao_a_30_ao_b(self):
        self.add(30,0)
        sp = SanPham.objects.create(ma_san_pham='AO-B',ten_san_pham='Áo B',danh_muc=self.sp.danh_muc,trang_thai='DANG_BAN')
        bt = BienThe.objects.create(san_pham=sp,sku='AO-B-M',mau_sac='Đen',kich_thuoc='M',trang_thai='DANG_BAN')
        BacGiaSi.objects.create(san_pham=sp,so_luong_tu=50,so_luong_den=None,don_gia=100000,ngay_hieu_luc=timezone.localdate())
        BanHangCtrl(self.b).themGioHang(sp.pk,{bt.pk:30})
        before = self.snapshot()
        with self.assertRaises(LoiDatHang) as cm:
            self.draft()
        self.assertIn('Áo thun A còn thiếu 20 chiếc',str(cm.exception))
        self.assertIn('Áo B còn thiếu 20 chiếc',str(cm.exception))
        self.assertEqual(self.snapshot(),before)

    def test_tc04_10820000_nghia_vu19320000_con680000_sql_doc_lap(self):
        self.add()
        with connection.cursor() as cur:
            cur.execute('SELECT bien_the_id,ton_thuc_te,ton_da_giu FROM ton_kho ORDER BY bien_the_id')
            before = {i:(thuc,giu) for i,thuc,giu in cur.fetchall()}
        order = self.finish(self.draft())
        self.assertEqual((order.trang_thai,order.trang_thai_tt,order.tong_thanh_toan),('SAN_SANG_XUAT','CHUA_THU',10820000))
        self.assertIsNone(order.han_giu_hang)
        self.assertFalse(GiuHang.objects.filter(don_hang=order).exclude(het_han_luc=None).exists())
        with connection.cursor() as cur:
            cur.execute("SELECT coalesce(sum(so_du),0) FROM khoan_phai_thu WHERE khach_hang_id=%s",[self.kh.pk])
            debt = cur.fetchone()[0]
            cur.execute("SELECT coalesce(sum(tong_thanh_toan),0) FROM don_hang WHERE khach_hang_id=%s AND hinh_thuc_tt='MUA_CHIU' AND trang_thai NOT IN ('HOAN_THANH','DA_HUY')",[self.kh.pk])
            committed = cur.fetchone()[0]
            cur.execute('SELECT han_muc FROM chinh_sach_hang WHERE hang_khach_hang_id=%s AND ngay_hieu_luc<=CURRENT_DATE ORDER BY ngay_hieu_luc DESC,id DESC LIMIT 1',[self.kh.hang_khach_hang_id])
            cap = cur.fetchone()[0]
            self.assertEqual((debt,committed,debt+committed,cap-debt-committed),(6000000,13320000,19320000,680000))
            cur.execute('SELECT bien_the_id,ton_thuc_te,ton_da_giu FROM ton_kho ORDER BY bien_the_id')
            for i,thuc,giu in cur.fetchall():
                self.assertEqual(thuc,before[i][0])
                self.assertEqual(giu-before[i][1],50 if i in [self.den.pk,self.trang.pk] else 0)
            cur.execute('SELECT bien_the_id,so_luong,don_gia_si,thanh_tien FROM chi_tiet_don_hang WHERE don_hang_id=%s ORDER BY bien_the_id',[order.pk])
            self.assertEqual(cur.fetchall(),[(self.den.pk,50,Decimal(110000),Decimal(5500000)),(self.trang.pk,50,Decimal(110000),Decimal(5500000))])
        history = LichSuTrangThaiDon.objects.get(don_hang=order)
        self.assertIsNone(history.trang_thai_cu)
        self.assertEqual(history.trang_thai_moi,'SAN_SANG_XUAT')
        self.assertEqual(GiuHang.objects.filter(don_hang=order,trang_thai='DANG_GIU').count(),2)
        self.assertEqual(DongGioHang.objects.filter(gio_hang__khach_hang=self.kh).count(),0)
        self.assertRegex(order.ma_don,r'^DH-\d{4}-\d{4}$')

    def test_tc05_no_qua_han_tu_choi_mua_chiu_chuyen_tra_truoc_http(self):
        self.add()
        KhoanPhaiThu.objects.filter(khach_hang=self.kh,so_du__gt=0).update(
            ngay_den_han=timezone.localdate()-timedelta(days=1),trang_thai='QUA_HAN')
        self.client.post('/dat-hang/nhap',{**self.nhan,'hinh_thuc_tt':'MUA_CHIU'})
        before = self.snapshot()
        response = self.client.post('/dat-hang/xac-nhan')
        self.assertRedirects(response,'/dat-hang/xac-nhan')
        page = self.client.get('/dat-hang/xac-nhan')
        self.assertContains(page,'quá hạn')
        self.assertContains(page,'Đồng ý chuyển trả trước')
        self.assertEqual(self.snapshot(),before)
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post('/dat-hang/chuyen-tra-truoc')
        order = DonHang.objects.latest('pk')
        self.assertRedirects(response,f'/dat-hang/thanh-cong/{order.pk}')
        self.assertEqual((order.hinh_thuc_tt,order.trang_thai),('TRA_TRUOC','CHO_THANH_TOAN'))
        self.assertNotIn('uc07_don_nhap',self.client.session)
        self.assertContains(self.client.get(response.url),f'action="/thanh-toan/don/{order.ma_don}"')  # UC07 b10 -> UC08.

    def test_a2_vuot_han_muc_rollback_khong_tu_doi_phuong_thuc(self):
        self.add()
        draft = self.draft()
        # Không đổi giá/CK, chỉ giảm hạn mức để đi đúng A2 sau recheck.
        ChinhSachHang.objects.filter(hang_khach_hang=self.kh.hang_khach_hang).update(han_muc=10000000)
        before = self.snapshot()
        with self.assertRaises(KhongDuHanMuc) as cm:
            self.finish(draft)
        self.assertEqual(cm.exception.con_lai,1500000)
        self.assertEqual(draft['hinh_thuc_tt'],'MUA_CHIU')
        self.assertEqual(self.snapshot(),before)

    def test_tc08_don_chup_3_phan_tram_15_ngay_khong_doi_sau_chinh_sach(self):
        self.add()
        order = self.finish(self.draft())
        before = list(ChiTietDonHang.objects.filter(don_hang=order).values())
        ChinhSachHang.objects.create(hang_khach_hang=self.kh.hang_khach_hang,nguong_tu=50000000,nguong_den=150000000,
            ty_le_chiet_khau=4,han_muc=30000000,so_ngay_no=30,ngay_hieu_luc=timezone.localdate())
        order.refresh_from_db()
        self.assertEqual((order.ma_hang_ap_dung,order.ty_le_chiet_khau,order.so_ngay_no,order.tong_thanh_toan),('BAC',3,15,10820000))
        self.assertEqual(list(ChiTietDonHang.objects.filter(don_hang=order).values()),before)

    def test_tra_truoc_han48gio_khong_kiem_tin_dung(self):
        self.add()
        draft = self.draft('TRA_TRUOC')
        now = timezone.now()
        with patch('django.utils.timezone.now',return_value=now),patch.object(KhachHang,'khoaHoSoTinDung',side_effect=AssertionError('TRA_TRUOC không gọi khóa tín dụng')):
            order = self.finish(draft)
        self.assertEqual(order.trang_thai,'CHO_THANH_TOAN')
        self.assertEqual(order.han_giu_hang,now+timedelta(hours=48))
        self.assertTrue(all(g.het_han_luc==order.han_giu_hang for g in GiuHang.objects.filter(don_hang=order)))

    def test_a3_thieu_mot_sku_toan_bo_rollback_bao_so_kha_dung(self):
        self.add()
        draft = self.draft()
        TonKho.objects.filter(bien_the=self.trang).update(ton_thuc_te=49,ton_da_giu=0)
        before = self.snapshot()
        with self.assertRaises(ThieuTonKho) as cm:
            self.finish(draft)
        self.assertEqual(cm.exception.cac_sku,[{'sku':self.trang.sku,'kha_dung':49}])
        self.assertEqual(self.snapshot(),before)

    def test_tong_doi_giua_b4_b6_hien_lai_chua_ghi(self):
        self.add()
        draft = self.draft()
        ChinhSachHang.objects.create(hang_khach_hang=self.kh.hang_khach_hang,nguong_tu=50000000,nguong_den=150000000,
            ty_le_chiet_khau=4,han_muc=20000000,so_ngay_no=15,ngay_hieu_luc=timezone.localdate())
        before = self.snapshot()
        with self.assertRaises(DonNhapThayDoi) as cm:
            self.finish(draft)
        self.assertEqual(Decimal(cm.exception.don_moi['tong_thanh_toan']),10710000)
        self.assertEqual(self.snapshot(),before)
        order = self.finish(cm.exception.don_moi)
        self.assertEqual(order.tong_thanh_toan,10710000)

    def test_a4_loi_luu_sau_sku_dau_rollback_ca_don_giu_ton_va_gio(self):
        self.add()
        draft = self.draft()
        before = self.snapshot()
        original = TonKho.giu
        def fail(stock,qty):
            if stock.bien_the_id==self.trang.pk:
                raise IntegrityError('loi luu gia lap trong transaction')
            return original(stock,qty)
        with patch.object(TonKho,'giu',fail):
            with self.assertRaises(LoiDatHang) as cm:
                self.finish(draft)
        self.assertIn('hoàn tác',str(cm.exception))
        self.assertEqual(self.snapshot(),before)

    def test_dong_khong_thay_mua_chiu_va_nhan_vien_403(self):
        dong = TaiKhoanCtrl().dangKy({'ten_dang_nhap':'dong_uc07','ten_cua_hang':'Cửa hàng Đồng', 'ho_ten':'Khách Đồng',
            'email':'dong07@example.invalid','so_dien_thoai':'0987333333','dia_chi':'Địa chỉ test','ma_so_thue':'','mat_khau':secrets.token_urlsafe(24)})
        BanHangCtrl(dong).themGioHang(self.sp.pk,{self.den.pk:50})
        self.client.force_login(dong)
        response = self.client.get('/dat-hang')
        self.assertNotContains(response,'Mua chịu')
        self.assertEqual([c[0] for c in response.context['form'].fields['hinh_thuc_tt'].choices],['TRA_TRUOC'])
        response = self.client.post('/dat-hang/nhap',{**self.nhan,'hinh_thuc_tt':'MUA_CHIU'})
        self.assertIn('hinh_thuc_tt',response.context['form'].errors)
        nv = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.client.force_login(nv)
        self.assertEqual(self.client.get('/dat-hang').status_code,403)
        self.assertEqual(self.client.post('/dat-hang/xac-nhan').status_code,403)
        with self.assertRaises(PermissionDenied):
            DatHangCtrl(nv).moFormDatHang(self.kh.pk)
        with self.assertRaises(PermissionDenied):
            self.ctrl.moFormDatHang(dong.pk)

    def test_mac_dinh_ho_so_csrf_ket_qua_rieng_va_khong_lap_lai_post(self):
        self.add()
        response = self.client.get('/dat-hang')
        self.assertEqual(response.context['form'].initial['ten_nguoi_nhan'],self.kh.ho_ten)
        self.assertEqual(response.context['con_kha_dung'],11500000)
        self.assertContains(response,'10.820.000 đ')
        c = Client(enforce_csrf_checks=True)
        c.force_login(self.b)
        self.assertEqual(c.post('/dat-hang/xac-nhan').status_code,403)
        self.assertEqual(self.client.get('/dat-hang/chuyen-tra-truoc').status_code,405)
        self.client.post('/dat-hang/nhap',{**self.nhan,'hinh_thuc_tt':'MUA_CHIU'})
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post('/dat-hang/xac-nhan')
        order = DonHang.objects.latest('pk')
        self.assertRedirects(response,f'/dat-hang/thanh-cong/{order.pk}')
        count = DonHang.objects.count()
        self.client.post('/dat-hang/xac-nhan')
        self.assertEqual(DonHang.objects.count(),count)
        self.assertFalse(DongGioHang.objects.filter(gio_hang__khach_hang=self.kh).exists())

    def test_round_half_up_tong_don_khong_lam_tron_tung_dong(self):
        kaki = BienThe.objects.get(san_pham__ma_san_pham='QUAN-K')
        BanHangCtrl(self.b).themGioHang(kaki.san_pham_id,{kaki.pk:39})
        draft = self.draft('TRA_TRUOC')
        self.assertEqual(tuple(Decimal(draft[k]) for k in ['tien_hang','tien_chiet_khau','phi_van_chuyen','tong_thanh_toan']),
            (2422680,72680,150000,2500000))

    def test_nhap_dang_cho_van_hien_a2_khi_gio_da_duoc_giao_dich_thang_xoa(self):
        # Hồi quy2.5: DTO độc lập, request thua vẫn có nhánh A2 và được khách chọn trả trước.
        self.add(50,0)
        draft = self.draft()
        winner = self.finish(draft)
        self.assertFalse(DongGioHang.objects.filter(gio_hang__khach_hang=self.kh).exists())
        session = self.client.session
        session['uc07_don_nhap'] = draft
        session.save()
        response = self.client.post('/dat-hang/xac-nhan')
        self.assertRedirects(response,'/dat-hang/xac-nhan')
        page = self.client.get('/dat-hang/xac-nhan')
        self.assertContains(page,'Đề nghị chuyển sang trả trước')
        self.assertContains(page,'5.530.000 đ')
        self.assertNotContains(page,'Giỏ hàng trống')
        self.assertEqual(DonHang.objects.filter(khach_hang=self.kh,hinh_thuc_tt='MUA_CHIU').exclude(ma_don__in=['DH-2610-0110','DH-2610-0087','DH-2609-0051','DH-2611-0142']).count(),1)
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post('/dat-hang/chuyen-tra-truoc')
        second = DonHang.objects.latest('pk')
        self.assertNotEqual(second.pk,winner.pk)
        self.assertEqual((second.hinh_thuc_tt,second.trang_thai),('TRA_TRUOC','CHO_THANH_TOAN'))
        self.assertRedirects(response,f'/dat-hang/thanh-cong/{second.pk}')


class UC07CommitThucTeTests(TransactionTestCase):
    """Kiểm commit→xóa giỏ thật; không phải test đồng thời TC06/07."""
    def test_xoa_gio_chi_sau_commit_thuc_te(self):
        with patch.dict(os.environ,{'MAT_KHAU_DEMO':secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau',stdout=StringIO())
        user = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        bt = BienThe.objects.get(sku='AO-A-DEN-M')
        BanHangCtrl(user).themGioHang(bt.san_pham_id,{bt.pk:50})
        ctrl = DatHangCtrl(user)
        kh = KhachHang.objects.get(pk=user.pk)
        draft = ctrl.lapDonNhap(kh.pk,kh.layThongTinNhanHang(),'TRA_TRUOC')
        original = GioHang.xoaHet
        called = []
        def clear(cart):
            self.assertFalse(connection.in_atomic_block)
            self.assertTrue(DonHang.objects.filter(khach_hang=kh,trang_thai='CHO_THANH_TOAN').exists())
            called.append(True)
            return original(cart)
        with patch.object(GioHang,'xoaHet',clear):
            order = ctrl.xacNhanDat(draft)
        self.assertEqual(called,[True])
        self.assertTrue(DonHang.objects.filter(pk=order.pk).exists())
        self.assertFalse(DongGioHang.objects.filter(gio_hang__khach_hang=kh).exists())
