"""UC18 Kiểm kê kho (lát 6.1, 6.2). Bảng PL.1:
TC19: Kiểm kê thiếu hàng đang được giữ cho đơn -> giải phóng phần giữ bị ảnh hưởng trong cùng giao dịch; đơn chuyển
      ngoại lệ.
TC20: Chốt đếm xong, cho SKU hoạt động lại rồi xuất thêm trước khi duyệt -> cộng chênh lệch vào tồn hiện tại, không
      ghi đè; duyệt lần hai bị chặn. Không cho di chuyển SKU trong lượt đếm.
TC21: Người lập phiếu kiểm kê tự duyệt -> chặn thao tác theo kiểm soát tách nhiệm.
TC34: Bắt đầu đếm SKU có 100 áo; yêu cầu xuất 20 áo đến trong lượt đếm -> yêu cầu xuất chờ đến khi chốt số đếm 100.
      Sau đó xuất 20, tồn còn 80; chênh lệch kiểm kê bằng 0.
"""
import os
import secrets
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from m1_tai_khoan.models import KhachHang, NguoiDung
from m2_san_pham_gia_si.models import BienThe
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl
from m3_ban_hang.models import DonHang, GiuHang, LichSuTrangThaiDon
from m6_hau_ban_hang.models import YeuCauHuyTra
from m4_kho_giao_hang.dieu_khien import KhoCtrl, LoiKho
from m4_kho_giao_hang.models import (ChiTietKiemKe, ChiTietPhieuNhap, ChiTietPhieuXuat, PhieuKiemKe, PhieuNhap,
                                     PhieuXuat, TonKho)
from m5_tai_chinh_cong_no.dieu_khien import TaiChinhCongNoCtrl
from m5_tai_chinh_cong_no.models import ChiPhi


class KiemKe61Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        self.kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.kt = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        self.nv = NguoiDung.objects.get(ten_dang_nhap='banhang')
        self.b = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.den = BienThe.objects.get(sku='AO-A-DEN-M')
        self.trang = BienThe.objects.get(sku='AO-A-TRANG-M')
        # Dàn dựng: tồn sạch, đúng con số TC34 (100 áo), giá vốn BQ 70.000 đ.
        GiuHang.objects.filter(bien_the__in=[self.den, self.trang], trang_thai='DANG_GIU').update(
            trang_thai='DA_GIAI_PHONG')
        TonKho.objects.filter(bien_the=self.den).update(ton_thuc_te=100, ton_da_giu=0, gia_von_binh_quan=70000)
        TonKho.objects.filter(bien_the=self.trang).update(ton_thuc_te=200, ton_da_giu=0, gia_von_binh_quan=70000)
        self.ctrl = KhoCtrl(self.kho)
        self.ktc = KhoCtrl(self.kt)

    def ton(self, bt):
        t = TonKho.objects.get(bien_the=bt)
        return t.ton_thuc_te, t.ton_da_giu

    def dat_don(self, den=20, trang=30, chuan_bi=True, hinh_thuc='MUA_CHIU'):
        # Đơn mua chịu giữ `den` áo đen (MOQ 50 tính trên sản phẩm), kho bắt đầu chuẩn bị.
        BanHangCtrl(self.b).themGioHang(self.den.san_pham_id, {k: v for k, v in ((self.den.pk, den),
                                                                                  (self.trang.pk, trang)) if v})
        dat = DatHangCtrl(self.b)
        nhap = dat.lapDonNhap(self.b.pk, KhachHang.objects.get(pk=self.b.pk).layThongTinNhanHang(), hinh_thuc)
        with self.captureOnCommitCallbacks(execute=True):
            order = dat.xacNhanDat(nhap)
        if chuan_bi:
            self.ctrl.batDauChuanBi(order.pk)
        return order, [{'sku': self.den.sku, 'so_luong': den}, {'sku': self.trang.sku, 'so_luong': trang}]

    def lap_va_chot(self, so_dem, ids=None):
        ids = ids or list(so_dem)
        with self.captureOnCommitCallbacks(execute=True):
            phieu = self.ctrl.lapPhieuKiemKe(ids)
            self.ctrl.chotDem(phieu.ma_phieu, so_dem)
        phieu.refresh_from_db()
        return phieu

    # ------------------------------------------------------------------ TC34
    def test_tc34_xuat_trong_luot_dem_phai_cho_chot(self):
        order, rows = self.dat_don()
        self.assertEqual(self.ton(self.den), (100, 20))
        with self.captureOnCommitCallbacks(execute=True):
            phieu = self.ctrl.lapPhieuKiemKe([self.den.pk])
        dong = ChiTietKiemKe.objects.get(phieu_kiem_ke=phieu)
        self.assertEqual((phieu.trang_thai, dong.ton_so_sach), ('NHAP', 100))  # Chụp tồn sổ sách 100.
        # Yêu cầu xuất 20 áo đến trong lượt đếm -> phải chờ; không trừ tồn, đơn giữ Đang chuẩn bị.
        with self.assertRaisesMessage(LoiKho, 'SKU đang trong lượt đếm kiểm kê'):
            self.ctrl.xacNhanXuat(order.pk, rows)
        self.assertEqual(self.ton(self.den), (100, 20))
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'DANG_CHUAN_BI')
        self.assertFalse(PhieuXuat.objects.filter(don_hang=order).exists())
        # Nhập thành phẩm SKU đang đếm cũng chờ (BR11 "nhập, xuất").
        pn = self.ctrl.taoPhieuNhap()
        with self.assertRaisesMessage(LoiKho, 'SKU đang trong lượt đếm kiểm kê'):
            self.ctrl.xacNhanNhapKho(pn.ma_phieu, [{'sku': self.den.sku, 'so_luong': 5,
                                                   'gia_von_don_vi': Decimal(70000)}])
        self.assertEqual(self.ton(self.den), (100, 20))
        # SKU khác không bị dừng (không dừng toàn kho).
        self.assertIsNone(KhoCtrl._kiemTraLuotDem([self.trang.pk]))
        # Chốt số đếm 100 -> SKU hoạt động lại; xuất 20, tồn còn 80.
        with self.captureOnCommitCallbacks(execute=True):
            self.ctrl.chotDem(phieu.ma_phieu, {self.den.pk: 100})
            self.ctrl.xacNhanXuat(order.pk, rows)
        self.assertEqual(self.ton(self.den), (80, 0))
        phieu.refresh_from_db()
        self.assertEqual(phieu.trang_thai, 'CHO_DUYET')
        self.assertEqual([cl for _, cl in phieu.tinhChenhLech()], [0])  # Chênh lệch kiểm kê bằng 0.
        with self.captureOnCommitCallbacks(execute=True):
            kq = self.ktc.duyetKiemKe(phieu.ma_phieu)
        self.assertEqual((kq['loi'], kq['phieu_nhap'], kq['phieu_xuat'], kq['chi_phi']), (None, None, None, None))
        self.assertEqual(self.ton(self.den), (80, 0))
        phieu.refresh_from_db()
        self.assertEqual((phieu.trang_thai, phieu.nguoi_duyet_id), ('DA_DUYET', self.kt.pk))

    # ------------------------------------------------------------------ TC20
    def test_tc20_cong_chenh_lech_vao_ton_hien_tai_duyet_lan_hai_bi_chan(self):
        order, rows = self.dat_don()
        # Đếm áo đen 95 (thiếu 5), áo trắng 203 (thừa 3).
        phieu = self.lap_va_chot({self.den.pk: 95, self.trang.pk: 203})
        self.assertEqual(phieu.trang_thai, 'CHO_DUYET')
        # SKU hoạt động lại ngay sau chốt: xuất 20 áo đen, 30 áo trắng trước khi duyệt.
        with self.captureOnCommitCallbacks(execute=True):
            self.ctrl.xacNhanXuat(order.pk, rows)
        self.assertEqual((self.ton(self.den), self.ton(self.trang)), ((80, 0), (170, 0)))
        self.client.force_login(self.kt)
        trang = self.client.get(f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}')
        self.assertContains(trang, '-350.000')  # b3: giá trị chênh lệch theo giá vốn bình quân.
        self.assertContains(trang, '210.000')
        with self.assertLogs('forme', level='INFO') as log, self.captureOnCommitCallbacks(execute=True):
            kq = self.ktc.duyetKiemKe(phieu.ma_phieu)
        self.assertTrue(any('UC18 b5 duyet' in s for s in log.output))
        # Tồn mới = tồn hiện tại + chênh lệch (80 − 5 = 75; 170 + 3 = 173), không ghi đè bằng số đếm 95/203.
        self.assertEqual((self.ton(self.den), self.ton(self.trang)), ((75, 0), (173, 0)))
        px, pn, cp = kq['phieu_xuat'], kq['phieu_nhap'], kq['chi_phi']
        self.assertEqual((px.loai, px.trang_thai, px.tong_gia_von, px.don_hang_id), ('DIEU_CHINH_GIAM', 'DA_XAC_NHAN',
                                                                                    350000, None))
        self.assertEqual(list(ChiTietPhieuXuat.objects.filter(phieu_xuat=px).values_list('bien_the_id', 'so_luong',
                                                                                           'gia_von_don_vi')),
                         [(self.den.pk, 5, Decimal(70000))])
        self.assertEqual((pn.loai, pn.trang_thai), ('DIEU_CHINH_TANG', 'DA_XAC_NHAN'))
        self.assertEqual(list(ChiTietPhieuNhap.objects.filter(phieu_nhap=pn).values_list(
            'bien_the_id', 'so_luong', 'gia_von_don_vi', 'gia_von_binh_quan_sau')),
            [(self.trang.pk, 3, Decimal(70000), Decimal(70000))])
        # HAO_HUT chỉ phần thiếu: 5 × 70.000 = 350.000 đ, gắn phiếu kiểm kê, UC22 không sửa/hủy được.
        self.assertEqual((cp.loai_chi_phi, cp.so_tien, cp.phieu_kiem_ke_id, cp.nhan_vien_id),
                         ('HAO_HUT', 350000, phieu.pk, self.kt.pk))
        self.assertFalse(TaiChinhCongNoCtrl.coTheSuaChiPhi(cp))
        # Duyệt lần hai bị chặn, không điều chỉnh lần hai (A4).
        so = (PhieuXuat.objects.count(), PhieuNhap.objects.count(), ChiPhi.objects.count())
        with self.assertRaisesMessage(LoiKho, 'không điều chỉnh lần hai'):
            self.ktc.duyetKiemKe(phieu.ma_phieu)
        self.assertEqual((self.ton(self.den), self.ton(self.trang)), ((75, 0), (173, 0)))
        self.assertEqual((PhieuXuat.objects.count(), PhieuNhap.objects.count(), ChiPhi.objects.count()), so)
        # UNIQUE HAO_HUT theo phiếu kiểm kê (Bảng 5.13).
        with self.assertRaises(IntegrityError), transaction.atomic():
            ChiPhi.objects.create(loai_chi_phi='HAO_HUT', so_tien=1, ngay_phat_sinh=timezone.localdate(),
                                  nhan_vien_id=self.kt.pk, phieu_kiem_ke=phieu)

    # ------------------------------------------------------------------ TC21
    def test_tc21_nguoi_lap_tu_duyet_bi_chan(self):
        phieu = PhieuKiemKe.objects.create(ma_phieu='KK-TC21', trang_thai='CHO_DUYET', nguoi_lap_id=self.kt.pk)
        ChiTietKiemKe.objects.create(phieu_kiem_ke=phieu, bien_the=self.den, ton_so_sach=100, ton_thuc_dem=90)
        with self.assertRaisesMessage(LoiKho, 'Người duyệt phải khác người lập'):
            self.ktc.duyetKiemKe('KK-TC21')
        with self.assertRaisesMessage(LoiKho, 'Người duyệt phải khác người lập'):
            self.ktc.tuChoiKiemKe('KK-TC21', 'x')
        phieu.refresh_from_db()
        self.assertEqual((phieu.trang_thai, phieu.nguoi_duyet_id), ('CHO_DUYET', None))
        self.assertEqual(self.ton(self.den), (100, 0))
        # Lớp CSDL: CHECK nguoi_duyet_id ≠ nguoi_lap_id.
        with self.assertRaises(IntegrityError), transaction.atomic():
            PhieuKiemKe.objects.filter(pk=phieu.pk).update(nguoi_duyet_id=self.kt.pk)
        # NV kho (người lập thông thường) không có quyền duyệt.
        phieu2 = self.lap_va_chot({self.trang.pk: 190})
        with self.assertRaises(PermissionDenied):
            self.ctrl.duyetKiemKe(phieu2.ma_phieu)
        self.assertEqual(self.ton(self.trang), (200, 0))

    # ------------------------------------------------------------------ A1, A2, A4, b3
    def test_a1_tu_choi_kem_ly_do_ton_khong_doi(self):
        phieu = self.lap_va_chot({self.den.pk: 90})
        with self.assertRaisesMessage(LoiKho, 'Nhập lý do từ chối'):
            self.ktc.tuChoiKiemKe(phieu.ma_phieu, '  ')
        with self.assertLogs('forme', level='INFO') as log, self.captureOnCommitCallbacks(execute=True):
            self.ktc.tuChoiKiemKe(phieu.ma_phieu, 'Đếm thiếu kệ B')
        self.assertTrue(any('UC18 A1 tu_choi' in s and 'Đếm thiếu kệ B' in s for s in log.output))
        phieu.refresh_from_db()
        self.assertEqual((phieu.trang_thai, phieu.nguoi_duyet_id), ('TU_CHOI', self.kt.pk))
        self.assertEqual(self.ton(self.den), (100, 0))  # Thất bại: tồn không đổi.
        with self.assertRaisesMessage(LoiKho, 'không còn ở Chờ duyệt'):
            self.ktc.duyetKiemKe(phieu.ma_phieu)
        with self.assertRaisesMessage(LoiKho, 'không còn ở Chờ duyệt'):
            self.ktc.tuChoiKiemKe(phieu.ma_phieu, 'lần hai')
        # Đếm lại: lập phiếu mới cùng phạm vi SKU được.
        self.client.force_login(self.kho)
        r = self.client.get(f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}')
        self.assertContains(r, f'/noi-bo/kho/kiem-ke?sku={self.den.pk}')
        moi = self.lap_va_chot({self.den.pk: 100})
        self.assertEqual(moi.trang_thai, 'CHO_DUYET')

    def test_a4_dieu_chinh_giam_lam_ton_am_tra_phieu_ve(self):
        order, rows = self.dat_don()
        phieu = self.lap_va_chot({self.den.pk: 10})  # Chênh lệch −90.
        with self.captureOnCommitCallbacks(execute=True):
            self.ctrl.xacNhanXuat(order.pk, rows)  # Xuất 20 sau thời điểm đếm: tồn 80.
        so = (PhieuXuat.objects.count(), ChiPhi.objects.count())
        with self.captureOnCommitCallbacks(execute=True):
            kq = self.ktc.duyetKiemKe(phieu.ma_phieu)
        self.assertIn('tồn thực tế âm', kq['loi'])
        self.assertIn('trả về để đếm lại', kq['loi'])
        phieu.refresh_from_db()
        self.assertEqual(phieu.trang_thai, 'TU_CHOI')
        self.assertEqual(self.ton(self.den), (80, 0))
        self.assertEqual((PhieuXuat.objects.count(), ChiPhi.objects.count()), so)

    def test_a2_phieu_chua_xac_nhan_va_sku_dang_kiem_ke(self):
        # Lệnh nhận hàng (phiếu nhập NHAP) còn dòng áo đen -> hoàn tất trước khi chụp tồn.
        pn = PhieuNhap.objects.create(ma_phieu='PN-A2', loai='DIEU_CHINH_TANG', ngay_nhap=timezone.now(),
                                      nhan_vien_id=self.kho.pk, trang_thai='NHAP')
        ChiTietPhieuNhap.objects.create(phieu_nhap=pn, bien_the=self.den, so_luong=1, gia_von_don_vi=70000,
                                        gia_von_binh_quan_sau=70000)
        with self.assertRaisesMessage(LoiKho, 'PN-A2 (AO-A-DEN-M). Hoàn tất phiếu trước khi chụp tồn (UC18 A2)'):
            self.ctrl.lapPhieuKiemKe([self.den.pk])
        self.assertFalse(PhieuKiemKe.objects.exists())
        PhieuNhap.objects.filter(pk=pn.pk).update(trang_thai='DA_XAC_NHAN')
        phieu = self.ctrl.lapPhieuKiemKe([self.den.pk, self.trang.pk])
        # Cùng SKU không mở phiếu thứ hai khi phiếu trước chưa duyệt (Nháp hoặc Chờ duyệt).
        with self.assertRaisesMessage(LoiKho, 'SKU đang có phiếu kiểm kê chưa duyệt: AO-A-DEN-M'):
            self.ctrl.lapPhieuKiemKe([self.den.pk])
        # b3: di chuyển ngoài quy trình -> chốt bị chặn, hủy lượt đếm và chụp lại.
        TonKho.objects.filter(bien_the=self.den).update(ton_thuc_te=98)
        with self.assertRaisesMessage(LoiKho, 'Hủy lượt đếm và đếm lại'):
            self.ctrl.chotDem(phieu.ma_phieu, {self.den.pk: 98, self.trang.pk: 200})
        with self.assertRaisesMessage(LoiKho, 'Nhập tồn đếm cho mọi SKU'):
            self.ctrl.chotDem(phieu.ma_phieu, {self.den.pk: 98})
        self.ctrl.demLai(phieu.ma_phieu)
        self.assertEqual(ChiTietKiemKe.objects.get(phieu_kiem_ke=phieu, bien_the=self.den).ton_so_sach, 98)
        self.ctrl.chotDem(phieu.ma_phieu, {self.den.pk: 98, self.trang.pk: 200})
        with self.assertRaisesMessage(LoiKho, 'Phiếu đã chốt số đếm'):
            self.ctrl.chotDem(phieu.ma_phieu, {self.den.pk: 1, self.trang.pk: 1})
        with self.assertRaisesMessage(LoiKho, 'Chỉ hủy lượt đếm'):
            self.ctrl.demLai(phieu.ma_phieu)
        with self.assertRaisesMessage(LoiKho, 'Chọn ít nhất một SKU'):
            self.ctrl.lapPhieuKiemKe([])

    # ------------------------------------------------------------------ 6.2: UC18 A3, TC19
    def kiem_bat_bien(self):
        for t in TonKho.objects.all():
            self.assertLessEqual(t.ton_da_giu, t.ton_thuc_te)  # BR07, A3: tồn đã giữ không vượt tồn thực tế.

    def test_tc19_giam_giai_phong_phan_giu_don_vao_ngoai_le(self):
        order, _ = self.dat_don(chuan_bi=False)  # Mua chịu, Sẵn sàng xuất kho, giữ 20 đen + 30 trắng.
        self.assertEqual(order.trang_thai, 'SAN_SANG_XUAT')
        phieu = self.lap_va_chot({self.den.pk: 10})  # Tồn mới 10 < đang giữ 20.
        with self.assertLogs('forme', level='INFO') as log, self.captureOnCommitCallbacks(execute=True):
            kq = self.ktc.duyetKiemKe(phieu.ma_phieu)
        self.assertTrue(any('UC18 A3 giai_phong' in s and order.ma_don in s for s in log.output))
        self.assertEqual(kq['giai_phong'], [{'ma_don': order.ma_don, 'sku': self.den.sku, 'so_luong': 20,
                                             'ly_do_ngoai_le': 'THIEU_HANG_KHI_XUAT'}])
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.ly_do_ngoai_le), ('CHO_XU_LY_NGOAI_LE', 'THIEU_HANG_KHI_XUAT'))
        self.assertIsNotNone(order.ngay_vao_ngoai_le)
        ls = LichSuTrangThaiDon.objects.filter(don_hang=order).order_by('-pk').first()
        self.assertEqual((ls.trang_thai_cu, ls.trang_thai_moi, ls.nguoi_thuc_hien_id),
                         ('SAN_SANG_XUAT', 'CHO_XU_LY_NGOAI_LE', self.kt.pk))
        self.assertIn(f'Kiểm kê {phieu.ma_phieu}', ls.ly_do)
        # Phân bổ SKU bị ảnh hưởng giải phóng; SKU khác của đơn vẫn giữ.
        self.assertEqual(GiuHang.objects.get(don_hang=order, bien_the=self.den).trang_thai, 'DA_GIAI_PHONG')
        self.assertEqual(GiuHang.objects.get(don_hang=order, bien_the=self.trang).trang_thai, 'DANG_GIU')
        self.assertEqual((self.ton(self.den), self.ton(self.trang)), ((10, 0), (200, 30)))
        self.assertEqual(ChiPhi.objects.get(phieu_kiem_ke=phieu).so_tien, 6300000)  # 90 × 70.000.
        self.kiem_bat_bien()
        # NB-01 Đơn ngoại lệ hiện đơn; nhập thêm hàng rồi "Giữ lại hàng" (UC12 b4) chạy được.
        self.client.force_login(self.nv)
        self.assertContains(self.client.get('/noi-bo/ban-hang/ngoai-le'), order.ma_don)
        pn = self.ctrl.taoPhieuNhap()
        self.ctrl.xacNhanNhapKho(pn.ma_phieu, [{'sku': self.den.sku, 'so_luong': 20, 'gia_von_don_vi': Decimal(70000)}])
        with self.captureOnCommitCallbacks(execute=True):
            kq = DatHangCtrl(self.nv).giuLaiHang(order.ma_don)
        self.assertTrue(kq['giu_lai'])
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.ngay_vao_ngoai_le), ('SAN_SANG_XUAT', None))
        self.assertEqual((self.ton(self.den), self.ton(self.trang)), ((30, 20), (200, 30)))
        self.assertEqual(GiuHang.objects.filter(don_hang=order, trang_thai='DANG_GIU').count(), 2)

    def test_don_ngoai_le_do_kiem_ke_khong_vao_de_nghi_kiem_ke(self):
        # Đề nghị kiểm kê chỉ sinh từ UC16 A1 (kho báo thiếu khi xuất); đơn vào ngoại lệ do kiểm kê giảm thì không.
        do_kk, _ = self.dat_don(chuan_bi=False, hinh_thuc='TRA_TRUOC')  # Hạn mức mua chịu để cho đơn UC16 A1.
        phieu = self.lap_va_chot({self.den.pk: 10})
        with self.captureOnCommitCallbacks(execute=True):
            self.ktc.duyetKiemKe(phieu.ma_phieu)
        do_kk.refresh_from_db()
        self.assertEqual((do_kk.trang_thai, do_kk.ly_do_ngoai_le), ('CHO_XU_LY_NGOAI_LE', 'THIEU_HANG_KHI_XUAT'))
        self.assertEqual(self.ctrl.layDeNghiKiemKe(), [])
        # Đơn UC16 A1 (quét thiếu khi xuất) vẫn là đề nghị kiểm kê, kể cả khi sau đó kiểm kê ghi thêm lịch sử.
        TonKho.objects.filter(bien_the=self.den).update(ton_thuc_te=100)
        a1, _ = self.dat_don(den=50, trang=0)
        with self.assertRaisesMessage(LoiKho, 'Không xuất SKU nào'):
            self.ctrl.xacNhanXuat(a1.pk, [{'sku': self.den.sku, 'so_luong': 45}])
        de_nghi = self.ctrl.layDeNghiKiemKe()
        self.assertEqual([d['ma_don'] for d in de_nghi], [a1.ma_don])
        self.assertTrue(de_nghi[0]['ly_do'].startswith('Thiếu hàng khi xuất: AO-A-DEN-M cần 50, quét 45'))
        self.client.force_login(self.kho)
        r = self.client.get('/noi-bo/kho/kiem-ke')
        self.assertContains(r, a1.ma_don)
        self.assertNotContains(r, do_kk.ma_don)
        self.assertContains(r, 'muốn dừng riêng một SKU thì lập phiếu chỉ gồm SKU đó')

    def test_tra_truoc_da_thu_du_ly_do_da_tt_thieu_hang(self):
        order, _ = self.dat_don(chuan_bi=False, hinh_thuc='TRA_TRUOC')
        # Dàn dựng: đơn trả trước đã thu đủ, Sẵn sàng xuất kho (UC08 b6).
        DonHang.objects.filter(pk=order.pk).update(trang_thai='SAN_SANG_XUAT', trang_thai_tt='DA_THU_DU',
                                                   han_giu_hang=None)
        phieu = self.lap_va_chot({self.den.pk: 5})
        with self.captureOnCommitCallbacks(execute=True):
            self.ktc.duyetKiemKe(phieu.ma_phieu)
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.ly_do_ngoai_le), ('CHO_XU_LY_NGOAI_LE', 'DA_TT_THIEU_HANG'))
        self.assertEqual(self.ton(self.den), (5, 0))
        self.kiem_bat_bien()

    def test_tra_truoc_chua_thu_du_vao_ngoai_le_thieu_hang(self):
        order, _ = self.dat_don(chuan_bi=False, hinh_thuc='TRA_TRUOC')
        self.assertEqual(order.trang_thai, 'CHO_THANH_TOAN')
        phieu = self.lap_va_chot({self.den.pk: 5})
        with self.captureOnCommitCallbacks(execute=True):
            self.ktc.duyetKiemKe(phieu.ma_phieu)
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.ly_do_ngoai_le), ('CHO_XU_LY_NGOAI_LE', 'THIEU_HANG_KHI_XUAT'))
        self.kiem_bat_bien()

    def test_hai_don_cung_sku_chi_don_giu_sau_bi_giai_phong(self):
        truoc, _ = self.dat_don(chuan_bi=False)
        sau, _ = self.dat_don(chuan_bi=False, hinh_thuc='TRA_TRUOC')  # Hạn mức mua chịu chỉ đủ một đơn.
        self.assertEqual(self.ton(self.den), (100, 40))
        phieu = self.lap_va_chot({self.den.pk: 30})  # Tồn mới 30: giải phóng 20 của đơn giữ sau là đủ.
        with self.captureOnCommitCallbacks(execute=True):
            kq = self.ktc.duyetKiemKe(phieu.ma_phieu)
        self.assertEqual([r['ma_don'] for r in kq['giai_phong']], [sau.ma_don])
        truoc.refresh_from_db()
        sau.refresh_from_db()
        self.assertEqual((truoc.trang_thai, sau.trang_thai), ('SAN_SANG_XUAT', 'CHO_XU_LY_NGOAI_LE'))
        self.assertEqual(GiuHang.objects.get(don_hang=truoc, bien_the=self.den).trang_thai, 'DANG_GIU')
        self.assertEqual(self.ton(self.den), (30, 20))
        self.kiem_bat_bien()

    def test_chi_con_hang_giu_cho_yeu_cau_doi_thi_chan(self):
        goc = DonHang.objects.filter(trang_thai='HOAN_THANH').first()
        yc = YeuCauHuyTra.objects.create(ma_yeu_cau='YC-KK-DOI', don_hang=goc, loai='DOI', ly_do='Đổi cỡ',
                                         trang_thai='CHO_NHAN_HANG')
        GiuHang.objects.create(yeu_cau_huy_tra=yc, bien_the=self.den, so_luong=20, trang_thai='DANG_GIU')
        TonKho.objects.filter(bien_the=self.den).update(ton_da_giu=20)
        phieu = self.lap_va_chot({self.den.pk: 10})
        so = (PhieuXuat.objects.count(), ChiPhi.objects.count())
        with self.assertRaisesMessage(LoiKho, 'hàng đang giữ cho yêu cầu đổi YC-KK-DOI'):
            self.ktc.duyetKiemKe(phieu.ma_phieu)
        phieu.refresh_from_db()
        self.assertEqual((phieu.trang_thai, phieu.nguoi_duyet_id), ('CHO_DUYET', None))
        self.assertEqual(self.ton(self.den), (100, 20))
        self.assertEqual(GiuHang.objects.get(yeu_cau_huy_tra=yc).trang_thai, 'DANG_GIU')
        self.assertEqual((PhieuXuat.objects.count(), ChiPhi.objects.count()), so)
        self.kiem_bat_bien()

    def test_don_dang_chuan_bi_giu_sku_bi_giam_thi_chan(self):
        order, _ = self.dat_don()  # Đang chuẩn bị hàng (UC16 b1).
        phieu = self.lap_va_chot({self.den.pk: 10})
        with self.assertRaisesMessage(LoiKho, f'Đơn {order.ma_don} đang chuẩn bị hàng'):
            self.ktc.duyetKiemKe(phieu.ma_phieu)
        phieu.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual((phieu.trang_thai, order.trang_thai), ('CHO_DUYET', 'DANG_CHUAN_BI'))
        self.assertEqual(self.ton(self.den), (100, 20))

    # ------------------------------------------------------------------ Giao diện, quyền
    def test_giao_dien_va_quyen(self):
        self.client.force_login(self.kho)
        r = self.client.get('/noi-bo/kho/kiem-ke')
        self.assertContains(r, 'Bắt đầu đếm')
        self.assertContains(r, 'href="/noi-bo/kho/kiem-ke"')  # Tab Kiểm kê đã mở.
        r = self.client.post('/noi-bo/kho/kiem-ke', {'bien_the': [self.den.pk]})
        phieu = PhieuKiemKe.objects.get()
        self.assertRedirects(r, f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}')
        r = self.client.get(f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}')
        self.assertContains(r, 'Chốt số đếm và gửi duyệt')
        r = self.client.post(f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}/chot-dem', {f'dem_{self.den.pk}': ''})
        self.assertContains(r, 'Nhập tồn đếm.')
        r = self.client.post(f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}/chot-dem', {f'dem_{self.den.pk}': '97'})
        self.assertRedirects(r, f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}')
        # NV kho thấy lập/đếm/chốt, không có Duyệt; Ctrl chặn nếu gửi thẳng.
        self.assertNotContains(self.client.get(f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}'), '>Duyệt</button>')
        with self.assertRaises(PermissionDenied):
            self.ctrl.duyetKiemKe(phieu.ma_phieu)
        self.assertEqual(self.client.post(f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}/duyet').status_code, 403)
        for user in (self.nv, self.b):
            self.client.force_login(user)
            self.assertIn(self.client.get('/noi-bo/kho/kiem-ke').status_code, (302, 403))
            self.assertIn(self.client.post(f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}/duyet').status_code, (302, 403))
        for user in (self.nv, self.b):
            with self.assertRaises(PermissionDenied):
                KhoCtrl(user).lapPhieuKiemKe([self.den.pk])
            with self.assertRaises(PermissionDenied):
                KhoCtrl(user).duyetKiemKe(phieu.ma_phieu)
        with self.assertRaises(PermissionDenied):
            self.ktc.lapPhieuKiemKe([self.trang.pk])
        # Kế toán: vào tab Kiểm kê NB-02 (Bảng 6.3), thấy Duyệt/Từ chối, không thấy lập phiếu; các tab kho khác 403.
        self.client.force_login(self.kt)
        r = self.client.get('/noi-bo/kho/kiem-ke')
        self.assertContains(r, phieu.ma_phieu)
        self.assertNotContains(r, 'Bắt đầu đếm')
        self.assertNotContains(r, 'Nhập thành phẩm')  # Tab chỉ còn Kiểm kê.
        for duong in ('/noi-bo/kho/xuat-kho', '/noi-bo/kho/nhap-thanh-pham', '/noi-bo/kho/nhan-hang'):
            self.assertEqual(self.client.get(duong).status_code, 403)
        self.assertEqual(self.client.post('/noi-bo/kho/kiem-ke', {'bien_the': [self.trang.pk]}).status_code, 403)
        self.assertRedirects(self.client.get('/noi-bo/tai-chinh/kiem-ke'), '/noi-bo/kho/kiem-ke')
        self.assertRedirects(self.client.get(f'/noi-bo/tai-chinh/kiem-ke/{phieu.ma_phieu}'),
                             f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}')
        r = self.client.get(f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}')
        self.assertContains(r, '>Duyệt</button>')
        self.assertContains(r, 'Từ chối')
        self.assertNotContains(r, 'Chốt số đếm và gửi duyệt')
        r = self.client.post(f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}/tu-choi', {'ly_do': ''})
        self.assertContains(r, 'Nhập lý do từ chối.')
        r = self.client.post(f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}/duyet')
        self.assertRedirects(r, f'/noi-bo/kho/kiem-ke/{phieu.ma_phieu}')
        self.assertEqual(self.ton(self.den), (97, 0))
        self.assertEqual(ChiPhi.objects.get(phieu_kiem_ke=phieu).so_tien, 210000)
