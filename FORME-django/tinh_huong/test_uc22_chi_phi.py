"""UC22 / Bảng 2.26; BR11, BR16.
b3, A1: số tiền lớn hơn 0 và ngày phát sinh không sau ngày hiện tại; sai thì báo lỗi, không lưu.
b5: Kế toán sửa khoản chi nhập tay; lịch sử thay đổi (người sửa, thời điểm, giá trị cũ) ghi nhật ký thao tác, không lưu bảng.
Ghi chú: chi phí hao hụt (UC18) và hàng hỏng (UC17) do hệ thống tự ghi, Kế toán không sửa trực tiếp.
b5 hủy: xóa dòng nhập tay, ghi giá trị cũ ra nhật ký (người soát chốt 08/12/2026).
"""
import shutil
import tempfile
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from django.core.exceptions import PermissionDenied
from django.test import override_settings
from django.utils import timezone

from m1_tai_khoan.models import NguoiDung, NhanVien
from m5_tai_chinh_cong_no.dieu_khien import LoiThanhToan, TaiChinhCongNoCtrl
from m5_tai_chinh_cong_no.models import ChiPhi
from .test_uc08_thanh_toan import CoSoThanhToan
from .test_uc19_ghi_thu import pdf

URL = '/noi-bo/tai-chinh/chi-phi'


class UC22Tests(CoSoThanhToan):
    def setUp(self):
        super().setUp()
        self.thu_muc = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.thu_muc, ignore_errors=True)
        cai_dat = override_settings(THU_MUC_CHUNG_TU=self.thu_muc)
        cai_dat.enable()
        self.addCleanup(cai_dat.disable)
        self.mai = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        self.ctrl = TaiChinhCongNoCtrl(self.mai)
        self.client.force_login(self.mai)

    def gui(self, **kw):
        du_lieu = {'loai_chi_phi': 'VAN_HANH', 'so_tien': 1500000, 'ngay_phat_sinh': timezone.localdate().isoformat(),
                   'mo_ta': 'Tiền điện xưởng', 'chung_tu': pdf()}
        du_lieu.update(kw)
        return self.client.post(URL, du_lieu, follow=True)

    def test_b1_4_ghi_chi_phi_luu_loai_so_tien_ngay_chung_tu_nguoi_ghi(self):
        page = self.client.get(URL)
        self.assertContains(page, 'href="/noi-bo/tai-chinh/chi-phi" data-menu="chi_phi"')
        for nhan in ('Loại chi phí', 'Số tiền', 'Ngày phát sinh', 'Mô tả', 'Chứng từ', 'Ghi chi phí'):
            self.assertContains(page, nhan)
        response = self.gui()
        c = ChiPhi.objects.get()
        self.assertContains(response, f'Đã ghi chi phí #{c.pk}.', count=1)
        self.assertEqual((c.loai_chi_phi, c.so_tien, c.ngay_phat_sinh, c.mo_ta, c.nhan_vien_id),
                         ('VAN_HANH', Decimal(1500000), timezone.localdate(), 'Tiền điện xưởng', self.mai.pk))
        self.assertTrue((self.thu_muc / Path(c.chung_tu).name).exists())
        self.assertContains(response, 'Tiền điện xưởng')

    def test_a1_ngay_mai_bi_chan_khong_luu(self):
        ngay_mai = timezone.localdate() + timedelta(days=1)
        response = self.gui(ngay_phat_sinh=ngay_mai.isoformat())
        self.assertContains(response, 'Ngày phát sinh không được sau ngày hiện tại (UC22 A1).')
        with self.assertRaisesMessage(LoiThanhToan, 'Ngày phát sinh không được sau ngày hiện tại'):
            self.ctrl.ghiChiPhi('VAN_HANH', Decimal(1000), ngay_mai, '', pdf())
        self.assertFalse(ChiPhi.objects.exists())
        self.assertEqual(list(self.thu_muc.glob('*')), [])  # Không để lại tệp chứng từ.

    def test_a1_so_tien_0_bi_chan_khong_luu(self):
        response = self.gui(so_tien=0)
        self.assertContains(response, 'Số tiền phải lớn hơn 0 (UC22 A1).')
        with self.assertRaisesMessage(LoiThanhToan, 'Số tiền phải lớn hơn 0'):
            self.ctrl.ghiChiPhi('VAN_HANH', Decimal(0), timezone.localdate(), '', pdf())
        self.assertFalse(ChiPhi.objects.exists())

    def test_thieu_chung_tu_bi_chan(self):
        response = self.client.post(URL, {'loai_chi_phi': 'KHAC', 'so_tien': 1000,
                                          'ngay_phat_sinh': timezone.localdate().isoformat()})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(ChiPhi.objects.exists())

    def test_b5_sua_khoan_nhap_tay_ghi_mot_dong_log_co_gia_tri_cu(self):
        c = self.ctrl.ghiChiPhi('BAN_HANG', Decimal(800000), timezone.localdate() - timedelta(days=2), 'Quảng cáo',
                                pdf())
        chung_tu_cu = c.chung_tu
        self.assertContains(self.client.get(URL), f'href="/noi-bo/tai-chinh/chi-phi/{c.pk}/sua"')
        with self.assertLogs('forme', level='INFO') as nhat_ky, self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(f'{URL}/{c.pk}/sua', {
                'loai_chi_phi': 'BAN_HANG', 'so_tien': 850000,
                'ngay_phat_sinh': (timezone.localdate() - timedelta(days=2)).isoformat(), 'mo_ta': 'Quảng cáo T12'},
                follow=True)
        self.assertContains(response, f'Đã sửa chi phí #{c.pk}.', count=1)
        dong = [d for d in nhat_ky.output if 'UC22 sua_chi_phi' in d]
        self.assertEqual(len(dong), 1)
        self.assertIn(f'id={c.pk} nguoi_sua={self.mai.pk}', dong[0])
        self.assertIn("'so_tien': '800000'", dong[0])
        self.assertIn("'mo_ta': 'Quảng cáo'", dong[0])
        self.assertIn('thoi_diem=', dong[0])
        c.refresh_from_db()
        self.assertEqual((c.so_tien, c.mo_ta, c.chung_tu), (Decimal(850000), 'Quảng cáo T12', chung_tu_cu))
        # Sửa sai (ngày mai) -> A1: không đổi gì.
        self.client.post(f'{URL}/{c.pk}/sua', {'loai_chi_phi': 'BAN_HANG', 'so_tien': 1,
                                               'ngay_phat_sinh': (timezone.localdate() + timedelta(days=1)).isoformat()})
        c.refresh_from_db()
        self.assertEqual(c.so_tien, Decimal(850000))

    def dong_tu_sinh(self):
        # Dàn dựng dòng hệ thống ghi (UC18 b5 hao hụt gắn phiếu kiểm kê; UC17 b5 hàng hỏng gắn phiếu nhập) – Bảng 5.8.
        from m4_kho_giao_hang.models import PhieuKiemKe, PhieuNhap
        nv = NhanVien.objects.get(pk=self.mai.pk)
        kho = NhanVien.objects.get(ten_dang_nhap='kho')
        pkk = PhieuKiemKe.objects.create(ma_phieu='KK-TEST-1', trang_thai='DA_DUYET', nguoi_lap=kho, nguoi_duyet=nv)
        pn = PhieuNhap.objects.create(ma_phieu='PN-TEST-1', loai='THANH_PHAM', ngay_nhap=timezone.now(), nhan_vien=kho,
                                      trang_thai='DA_XAC_NHAN', ngay_xac_nhan=timezone.now())
        return [ChiPhi.objects.create(loai_chi_phi='HAO_HUT', so_tien=200000, ngay_phat_sinh=timezone.localdate(),
                                      nhan_vien=nv, phieu_kiem_ke=pkk),
                ChiPhi.objects.create(loai_chi_phi='HANG_HONG', so_tien=300000, ngay_phat_sinh=timezone.localdate(),
                                      nhan_vien=nv, phieu_nhap=pn)]

    def test_sua_huy_dong_tu_sinh_bi_chan_o_ctrl_va_http(self):
        for c in self.dong_tu_sinh():
            with self.subTest(loai=c.loai_chi_phi):
                loai, so_tien = c.loai_chi_phi, c.so_tien
                with self.assertRaisesMessage(LoiThanhToan, 'Kế toán không sửa, hủy trực tiếp'):
                    self.ctrl.suaChiPhi(c.pk, 'KHAC', Decimal(1), timezone.localdate(), 'x')
                with self.assertRaisesMessage(LoiThanhToan, 'Kế toán không sửa, hủy trực tiếp'):
                    self.ctrl.huyChiPhi(c.pk)
                response = self.client.post(f'{URL}/{c.pk}/sua', {
                    'loai_chi_phi': 'KHAC', 'so_tien': 1, 'ngay_phat_sinh': timezone.localdate().isoformat()})
                self.assertContains(response, 'Kế toán không sửa, hủy trực tiếp (UC22 ghi chú).')
                response = self.client.post(f'{URL}/{c.pk}/huy')
                self.assertContains(response, 'Kế toán không sửa, hủy trực tiếp (UC22 ghi chú).')
                c.refresh_from_db()
                self.assertEqual((c.loai_chi_phi, c.so_tien), (loai, so_tien))
                trang = self.client.get(URL)
                self.assertNotContains(trang, f'/noi-bo/tai-chinh/chi-phi/{c.pk}/sua')
                self.assertNotContains(trang, f'/noi-bo/tai-chinh/chi-phi/{c.pk}/huy')
        self.assertEqual(ChiPhi.objects.count(), 2)

    def test_hao_hut_nhap_tay_khong_gan_phieu_van_sua_duoc(self):
        # Người soát chốt 08/12/2026: "nhập tay" theo liên kết, không theo loại; b1 cho chọn đủ sáu loại.
        c = self.ctrl.ghiChiPhi('HAO_HUT', Decimal(50000), timezone.localdate(), 'Hao hụt ngoài kiểm kê', pdf())
        self.ctrl.suaChiPhi(c.pk, 'HANG_HONG', Decimal(60000), timezone.localdate(), 'Sửa')
        c.refresh_from_db()
        self.assertEqual((c.loai_chi_phi, c.so_tien), ('HANG_HONG', Decimal(60000)))
        self.assertContains(self.client.get(URL), f'href="/noi-bo/tai-chinh/chi-phi/{c.pk}/sua"')

    def test_b5_huy_khoan_nhap_tay_xoa_dong_ghi_mot_dong_log_gia_tri_cu(self):
        c = self.ctrl.ghiChiPhi('VAN_CHUYEN', Decimal(420000), timezone.localdate(), 'Thuê xe', pdf())
        xac_nhan = self.client.get(f'{URL}/{c.pk}/huy')
        self.assertContains(xac_nhan, 'Xác nhận hủy')
        self.assertTrue(ChiPhi.objects.filter(pk=c.pk).exists())  # GET chỉ là bước xác nhận.
        with self.assertLogs('forme', level='INFO') as nhat_ky, self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(f'{URL}/{c.pk}/huy', follow=True)
        self.assertContains(response, f'Đã hủy chi phí #{c.pk}.', count=1)
        self.assertFalse(ChiPhi.objects.filter(pk=c.pk).exists())
        self.assertNotContains(response, 'Thuê xe')
        dong = [d for d in nhat_ky.output if 'UC22 huy_chi_phi' in d]
        self.assertEqual(len(dong), 1)
        self.assertIn(f'id={c.pk} nguoi_huy={self.mai.pk}', dong[0])
        self.assertIn("'so_tien': '420000'", dong[0])
        self.assertIn("'mo_ta': 'Thuê xe'", dong[0])
        self.assertEqual(self.client.post(f'{URL}/{c.pk}/huy').status_code, 404)

    def test_quyen_nv_kho_403(self):
        c = self.ctrl.ghiChiPhi('KHAC', Decimal(1000), timezone.localdate(), '', pdf())
        for ten in ('kho', 'banhang'):
            with self.subTest(tai_khoan=ten):
                nguoi = NguoiDung.objects.get(ten_dang_nhap=ten)
                self.client.force_login(nguoi)
                self.assertEqual(self.client.get(URL).status_code, 403)
                self.assertEqual(self.gui().status_code, 403)
                self.assertEqual(self.client.post(f'{URL}/{c.pk}/huy').status_code, 403)
                with self.assertRaises(PermissionDenied):
                    TaiChinhCongNoCtrl(nguoi).huyChiPhi(c.pk)
                with self.assertRaises(PermissionDenied):
                    TaiChinhCongNoCtrl(nguoi).ghiChiPhi('KHAC', Decimal(1), timezone.localdate(), '', pdf())
        self.assertEqual(list(ChiPhi.objects.values_list('pk', flat=True)), [c.pk])
        self.client.force_login(self.mai)
        self.assertEqual(self.client.get(f'{URL}/999999/sua').status_code, 404)
