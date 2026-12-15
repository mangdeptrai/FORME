"""UC16/Hình3.9. Bảng PL.1:
TC16: Chặn xuất nguyên đơn; không trừ tồn SKU nào.
TC17: Trả phiếu đã có; không trừ tồn lần hai.
"""
import os
import secrets
from io import StringIO
from unittest.mock import patch

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase

from m1_tai_khoan.models import NguoiDung, KhachHang
from m2_san_pham_gia_si.models import BienThe
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl
from m3_ban_hang.models import DonHang, GiuHang, LichSuTrangThaiDon
from m4_kho_giao_hang.dieu_khien import KhoCtrl, LoiKho
from m4_kho_giao_hang.models import TonKho, PhieuXuat, ChiTietPhieuXuat, PhieuKiemKe


class UC16Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO':secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        self.kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.ctrl = KhoCtrl(self.kho)
        b = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.den = BienThe.objects.get(sku='AO-A-DEN-M')
        self.trang = BienThe.objects.get(sku='AO-A-TRANG-M')
        BanHangCtrl(b).themGioHang(self.den.san_pham_id,{self.den.pk:50,self.trang.pk:50})
        dat = DatHangCtrl(b)
        draft = dat.lapDonNhap(b.pk,KhachHang.objects.get(pk=b.pk).layThongTinNhanHang(),'MUA_CHIU')
        with self.captureOnCommitCallbacks(execute=True):
            self.order = dat.xacNhanDat(draft)
        self.rows = [{'sku':self.den.sku,'so_luong':50},{'sku':self.trang.sku,'so_luong':50}]
        self.client.force_login(self.kho)
        self.url = f'/noi-bo/kho/xuat-kho/{self.order.pk}'

    def stocks(self):
        return list(TonKho.objects.order_by('bien_the_id').values())

    def test_xuat_du_gia_von_giu_hang_lich_su_va_khong_doi_lich_su_giu_cu(self):
        old = GiuHang.objects.create(don_hang=self.order,bien_the=self.den,so_luong=50,
                                     trang_thai='DA_GIAI_PHONG',het_han_luc=None)
        self.ctrl.batDauChuanBi(self.order.pk)
        before = {t.bien_the_id:(t.ton_thuc_te,t.ton_da_giu) for t in TonKho.objects.all()}
        with self.assertLogs('forme',level='INFO') as log, self.captureOnCommitCallbacks(execute=True):
            phieu = self.ctrl.xacNhanXuat(self.order.pk,self.rows)
        self.assertTrue(any('UC16 da_xuat' in s for s in log.output))
        self.assertEqual((phieu.loai,phieu.trang_thai,phieu.tong_gia_von),('BAN_HANG','DA_XAC_NHAN',7000000))
        self.assertIsNotNone(phieu.ngay_xac_nhan)
        self.assertEqual(list(ChiTietPhieuXuat.objects.filter(phieu_xuat=phieu)
                             .values_list('gia_von_don_vi',flat=True)),[70000,70000])
        for bt in [self.den,self.trang]:
            t = TonKho.objects.get(bien_the=bt)
            self.assertEqual((t.ton_thuc_te,t.ton_da_giu),(before[bt.pk][0]-50,before[bt.pk][1]-50))
        old.refresh_from_db()
        self.assertEqual(old.trang_thai,'DA_GIAI_PHONG')
        self.assertEqual(GiuHang.objects.filter(don_hang=self.order,trang_thai='DA_XUAT').count(),2)
        self.order.refresh_from_db()
        self.assertEqual(self.order.trang_thai,'DA_XUAT')
        self.assertEqual(list(LichSuTrangThaiDon.objects.filter(don_hang=self.order).order_by('pk')
            .values_list('trang_thai_moi',flat=True)),['SAN_SANG_XUAT','DANG_CHUAN_BI','DA_XUAT'])
        TonKho.objects.filter(bien_the__in=[self.den,self.trang]).update(gia_von_binh_quan=90000)
        response = self.client.get(self.url)
        self.assertContains(response,phieu.ma_phieu)
        self.assertContains(response,'70.000 đ')
        self.assertNotContains(response,'90.000 đ')

    def test_tc16_thieu_mot_sku_khong_tru_bat_ky_sku_ngoai_le_q5(self):
        self.ctrl.batDauChuanBi(self.order.pk)
        before = self.stocks()
        kk = PhieuKiemKe.objects.count()
        with self.assertRaisesMessage(LoiKho,'Không xuất SKU nào'):
            self.ctrl.xacNhanXuat(self.order.pk,self.rows[:1])
        self.assertEqual(self.stocks(),before)
        self.assertFalse(PhieuXuat.objects.filter(don_hang=self.order).exists())
        self.order.refresh_from_db()
        self.assertEqual((self.order.trang_thai,self.order.ly_do_ngoai_le),('CHO_XU_LY_NGOAI_LE','THIEU_HANG_KHI_XUAT'))
        self.assertIsNotNone(self.order.ngay_vao_ngoai_le)
        self.assertEqual(GiuHang.objects.filter(don_hang=self.order,trang_thai='DANG_GIU').count(),2)
        self.assertEqual(PhieuKiemKe.objects.count(),kk)  # Q5 không tạo số đếm giả.
        last = LichSuTrangThaiDon.objects.filter(don_hang=self.order).latest('pk')
        self.assertEqual(last.trang_thai_moi,'CHO_XU_LY_NGOAI_LE')
        # Chỉ SKU thiếu (Trắng/M) được ghi, đúng dạng GIAO-VIEC 3.3 B1.
        self.assertEqual(last.ly_do,'Thiếu hàng khi xuất: AO-A-TRANG-M cần 50, quét 0')
        self.assertEqual(self.ctrl.layDeNghiKiemKe(),[{'ma_don':self.order.ma_don,'ly_do':last.ly_do}])

    def test_tc17_xac_nhan_hai_lan_mot_phieu_chi_tru_mot_lan(self):
        self.ctrl.batDauChuanBi(self.order.pk)
        first = self.ctrl.xacNhanXuat(self.order.pk,self.rows)
        before = self.stocks()
        holds = list(GiuHang.objects.filter(don_hang=self.order).values())
        history = LichSuTrangThaiDon.objects.filter(don_hang=self.order).count()
        second = self.ctrl.xacNhanXuat(self.order.pk,self.rows)
        self.assertEqual(first.pk,second.pk)
        self.assertEqual(PhieuXuat.objects.filter(don_hang=self.order,loai='BAN_HANG').count(),1)
        self.assertEqual(self.stocks(),before)
        self.assertEqual(list(GiuHang.objects.filter(don_hang=self.order).values()),holds)
        self.assertEqual(LichSuTrangThaiDon.objects.filter(don_hang=self.order).count(),history)

    def test_a2_don_da_huy_trong_luc_chuan_bi(self):
        self.ctrl.batDauChuanBi(self.order.pk)
        # Dàn dựng sự kiện hủy; không hiện thực UC14 ở lát này.
        DonHang.objects.filter(pk=self.order.pk).update(trang_thai='DA_HUY')
        before = self.stocks()
        with self.assertRaisesMessage(LoiKho,'đưa hàng về vị trí cũ'):
            self.ctrl.xacNhanXuat(self.order.pk,self.rows)
        self.assertEqual(self.stocks(),before)
        self.assertFalse(PhieuXuat.objects.filter(don_hang=self.order).exists())

    def test_kiem_lai_giu_hang_hien_hanh_va_sku_lech(self):
        self.ctrl.batDauChuanBi(self.order.pk)
        GiuHang.objects.filter(don_hang=self.order,bien_the=self.den).update(so_luong=49)
        before = self.stocks()
        with self.assertRaises(LoiKho):
            self.ctrl.xacNhanXuat(self.order.pk,self.rows)
        self.assertEqual(self.stocks(),before)
        self.assertFalse(PhieuXuat.objects.filter(don_hang=self.order).exists())

    def test_loi_luu_sku_thu_hai_rollback_toan_bo(self):
        self.ctrl.batDauChuanBi(self.order.pk)
        before = self.stocks()
        original = PhieuXuat.themDong
        calls = 0
        def fail_second(phieu,*args):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise IntegrityError('Giả lập lỗi dòng xuất thứ hai.')
            return original(phieu,*args)
        with patch.object(PhieuXuat,'themDong',new=fail_second), self.assertRaisesMessage(LoiKho,'hoàn tác'):
            self.ctrl.xacNhanXuat(self.order.pk,self.rows)
        self.assertEqual(self.stocks(),before)
        self.order.refresh_from_db()
        self.assertEqual(self.order.trang_thai,'DANG_CHUAN_BI')
        self.assertFalse(PhieuXuat.objects.filter(don_hang=self.order).exists())
        self.assertEqual(GiuHang.objects.filter(don_hang=self.order,trang_thai='DANG_GIU').count(),2)

    def quet(self, sku, so_luong=None):
        data = {'sku':sku} if so_luong is None else {'sku':sku,'so_luong':so_luong}
        return self.client.post(self.url+'/quet',data)

    def test_http_quet_cong_don_mo_nut_va_quyen(self):
        self.assertEqual(self.client.get(self.url+'/bat-dau').status_code,405)
        self.assertRedirects(self.client.post(self.url+'/bat-dau'),self.url)
        page = self.client.get(self.url)
        self.assertContains(page,'placeholder="Quét mã vạch SKU…"')
        self.assertContains(page,'value="xac_nhan" disabled')
        self.assertNotContains(page,'Đối chiếu SKU')
        before = self.stocks()
        # Hai lần quét Đen/M (49 + 1) cộng dồn trong session; Trắng/M quét 50.
        self.assertRedirects(self.quet(self.den.sku,49),self.url)
        self.assertContains(self.client.get(self.url),'Thiếu 1')
        self.assertRedirects(self.quet(self.den.sku,1),self.url)
        self.assertRedirects(self.quet(self.trang.sku,50),self.url)
        self.assertEqual(self.client.session[f'uc16_quet_{self.order.pk}'],
                         [{'sku':self.den.sku,'so_luong':50},{'sku':self.trang.sku,'so_luong':50}])
        page = self.client.get(self.url)
        self.assertContains(page,'value="xac_nhan">')
        self.assertEqual(self.stocks(),before)  # Quét không ghi tồn/trạng thái.
        self.assertFalse(PhieuXuat.objects.filter(don_hang=self.order).exists())
        page = self.client.post(self.url+'/xac-nhan',{'thao_tac':'xac_nhan'},follow=True)
        self.assertRedirects(page,self.url)
        self.assertEqual(page.content.decode().count('Đã xác nhận xuất kho nguyên đơn.'),1)
        self.assertTrue(PhieuXuat.objects.filter(don_hang=self.order,loai='BAN_HANG').exists())
        self.assertNotIn(f'uc16_quet_{self.order.pk}',self.client.session)
        # Người soát 08/12 18:45: đơn đã xuất không còn "Đã quét 0 / Thiếu 50", ô quét, nút, cột Tình trạng;
        # bảng hiện số đã xuất theo chi tiết phiếu xuất. Thông báo thành công hiện một lần.
        page = self.client.get(self.url)
        html = page.content.decode()
        phieu = PhieuXuat.objects.get(don_hang=self.order,loai='BAN_HANG')
        self.assertIn(f'Phiếu xuất {phieu.ma_phieu}</h2>',html)
        for chu in ('Thiếu 50','Tình trạng','Đã quét','Quét mã vạch SKU','Xác nhận xuất kho</button>',
                    'Báo thiếu hàng</button>','Quét từng SKU; chỉ xuất khi đủ toàn bộ'):
            self.assertNotIn(chu,html)
        self.assertEqual([r['da_xuat'] for r in page.context['cac_dong']],[50,50])
        self.assertIn('<th>Đã xuất</th>',html)
        self.assertEqual(html.count('Đã xác nhận xuất kho nguyên đơn.'),0)  # Đã hiện ở lần chuyển hướng trước.
        seller = NguoiDung.objects.get(ten_dang_nhap='banhang')
        self.client.force_login(seller)
        self.assertEqual(self.client.get('/noi-bo/kho/xuat-kho').status_code,403)
        self.assertEqual(self.client.post(self.url+'/quet',{'sku':self.den.sku,'so_luong':1}).status_code,403)
        self.assertEqual(self.client.post(self.url+'/xac-nhan',{'thao_tac':'xac_nhan'}).status_code,403)
        with self.assertRaises(PermissionDenied):
            KhoCtrl(seller).xacNhanXuat(self.order.pk,self.rows)

    def test_o_so_luong_mac_dinh_1_va_sku_khong_thuoc_don(self):
        self.ctrl.batDauChuanBi(self.order.pk)
        self.assertContains(self.client.get(self.url),'name="so_luong" value="1"')
        self.assertRedirects(self.quet(self.den.sku,1),self.url)
        response = self.quet('QUAN-K-BE-30',5)
        self.assertContains(response,f'SKU QUAN-K-BE-30 không thuộc đơn {self.order.ma_don}. Không cộng vào số đã quét.')
        self.assertEqual(self.client.session[f'uc16_quet_{self.order.pk}'],[{'sku':self.den.sku,'so_luong':1}])
        self.assertContains(self.quet(self.den.sku,0),'Đảm bảo giá trị này lớn hơn hoặc bằng với 1')

    def test_bao_thieu_http_ghi_ly_do_va_chan_buoc_nhay_trang_thai(self):
        with self.assertRaises(ValidationError):
            self.order.chuyenTrangThai('DA_XUAT')
        self.ctrl.batDauChuanBi(self.order.pk)
        self.quet(self.den.sku,45)
        self.quet(self.trang.sku,50)
        before = self.stocks()
        self.assertContains(self.client.post(self.url+'/xac-nhan',{'thao_tac':'bao_thieu'}),'Không xuất SKU nào')
        self.assertEqual(self.stocks(),before)
        last = LichSuTrangThaiDon.objects.filter(don_hang=self.order).latest('pk')
        self.assertEqual(last.ly_do,'Thiếu hàng khi xuất: AO-A-DEN-M cần 50, quét 45')
        self.assertNotIn(f'uc16_quet_{self.order.pk}',self.client.session)

    def test_ly_do_lech_nhieu_sku_va_cat_255(self):
        lines = [type('D',(),{'bien_the':type('B',(),{'sku':f'SKU-DAI-{i:03d}-XXXXXXXXXXXX'})(),
                              'bien_the_id':i,'so_luong':50})() for i in range(20)]
        text = KhoCtrl._lyDoThieuHang(lines,{},{i:50 for i in range(20)})
        self.assertEqual(len(text),255)
        self.assertTrue(text.endswith('…'))
        text = KhoCtrl._lyDoThieuHang(lines[:2],{'SKU-DAI-000-XXXXXXXXXXXX':55,'SKU-DAI-001-XXXXXXXXXXXX':50},{0:50,1:49})
        self.assertEqual(text,'Thiếu hàng khi xuất: SKU-DAI-000-XXXXXXXXXXXX cần 50, quét 55; '
                              'SKU-DAI-001-XXXXXXXXXXXX cần 50, quét 50, giữ 49')

    def test_nb02_chu_hien_thi_theo_hinh_6_7(self):
        # Hình 6.7: cột Tình trạng "Đủ" / "Thiếu N"; thông báo "Còn N SKU chưa đủ..."
        self.ctrl.batDauChuanBi(self.order.pk)
        self.quet(self.den.sku,50)
        self.quet(self.trang.sku,43)
        response = self.client.get(self.url)
        self.assertContains(response,'<span class="nhan ok">Đủ</span>',html=False)
        self.assertContains(response,'Thiếu 7')
        self.assertContains(response,'Còn 1 SKU chưa đủ. Nút xác nhận chỉ mở khi đủ toàn bộ; nếu không lấy đủ, '
                            'chọn "Báo thiếu hàng" để chuyển đơn sang Chờ xử lý ngoại lệ và lập đề nghị kiểm kê.')
        self.assertNotContains(response, 'Quét từng SKU; chỉ xuất khi đủ toàn bộ')
        self.assertContains(response,'value="xac_nhan" disabled')
        self.quet(self.trang.sku,9)
        self.assertContains(self.client.get(self.url),'Lệch 2')
