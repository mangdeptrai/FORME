"""Lát 4.8 – Xử lý giao dịch Cần đối soát (Hình 3.15; UC08 A4; Q3 đã chốt 06/12: danh sách trên NB-03, hai nút Xác nhận /
Từ chối thuộc ThanhToanCtrl).
Hình 3.15: Cần đối soát -> Thành công "Kế toán xác nhận hợp lệ"; Cần đối soát -> Thất bại "Kế toán từ chối".
"""
import shutil
import tempfile
from decimal import Decimal
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from django.core.exceptions import PermissionDenied
from django.test import override_settings
from django.utils import timezone

from m1_tai_khoan.models import NguoiDung, NhanVien
from m3_ban_hang.models import DonHang, LichSuTrangThaiDon
from m5_tai_chinh_cong_no.dieu_khien import LoiThanhToan, ThanhToanCtrl
from m5_tai_chinh_cong_no.models import GiaoDichThanhToan, KhoanPhaiThu
from m6_hau_ban_hang.models import DeNghiHoanTien
from .test_uc08_thanh_toan import CoSoThanhToan

URL = '/noi-bo/tai-chinh/doi-soat'
GHI_THU = '/noi-bo/tai-chinh/ghi-thu'


class CongTraSaiChuKy:
    """Cổng giả trả kết quả hoàn có chữ ký sai (UC21 b5 -> HOAN Cần đối soát)."""
    def yeuCauHoanTien(self, maGD, maGDGoc, soTien):
        return {'so_tien': str(int(soTien)), 'ket_qua': 'THANH_CONG', 'chu_ky': 'chu-ky-sai'}


class CanDoiSoatTests(CoSoThanhToan):
    def setUp(self):
        super().setUp()
        self.mai = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        self.ha = NguoiDung.objects.get(ten_dang_nhap='ketoan_ha')
        self.thu_muc = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.thu_muc, ignore_errors=True)
        cai_dat = override_settings(THU_MUC_CHUNG_TU=self.thu_muc)
        cai_dat.enable()
        self.addCleanup(cai_dat.disable)

    def thu_can_doi_soat(self):
        # UC08 A4 (đã kiểm ở test_uc08): kết quả cổng sai chữ ký -> THU Cần đối soát, đơn không đổi.
        order = self.dat_don()
        ma, _ = self.bat_dau_thanh_toan(order)
        self.client.logout()
        self.assertEqual(self.gui_ket_qua(ma, 10820000, chu_ky='chu-ky-sai').json()['trang_thai'], 'CAN_DOI_SOAT')
        return order, GiaoDichThanhToan.objects.get(ma_tham_chieu=ma)

    def test_thu_sai_chu_ky_xac_nhan_hop_le_don_da_thu_du_bam_lap_khong_ghi_lan_hai(self):
        order, gd = self.thu_can_doi_soat()
        self.client.force_login(self.mai)
        page = self.client.get(GHI_THU)
        self.assertContains(page, gd.ma_tham_chieu)
        self.assertContains(page, f'action="{URL}/{gd.pk}/xac-nhan"')
        self.assertNotContains(page, 'lát 4.8')
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(f'{URL}/{gd.pk}/xac-nhan', follow=True)
        self.assertContains(response, f'Đã xác nhận giao dịch {gd.ma_tham_chieu} hợp lệ.', count=1)
        gd.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual((gd.trang_thai, gd.nguoi_xac_nhan_id), ('THANH_CONG', self.mai.pk))
        # Đúng nhánh thành công của UC08 b6: Đã thu đủ, mở điều kiện xuất kho.
        self.assertEqual((order.trang_thai, order.trang_thai_tt), ('SAN_SANG_XUAT', 'DA_THU_DU'))
        so_lich_su = LichSuTrangThaiDon.objects.filter(don_hang=order).count()
        # Bấm lặp / Kế toán khác xử lý sau: dừng, không ghi lần hai.
        response = self.client.post(f'{URL}/{gd.pk}/xac-nhan', follow=True)
        self.assertContains(response, 'Giao dịch không còn ở trạng thái Cần đối soát (đã được xử lý).')
        with self.assertRaisesMessage(LoiThanhToan, 'không còn ở trạng thái Cần đối soát'):
            ThanhToanCtrl(self.ha).tuChoiDoiSoat(gd.pk, 'Muộn')
        gd.refresh_from_db()
        self.assertEqual(gd.trang_thai, 'THANH_CONG')
        self.assertEqual(GiaoDichThanhToan.objects.filter(don_hang=order, trang_thai='THANH_CONG').count(), 1)
        self.assertEqual(LichSuTrangThaiDon.objects.filter(don_hang=order).count(), so_lich_su)

    def test_tu_choi_bat_buoc_ly_do_that_bai_khong_doi_don(self):
        order, gd = self.thu_can_doi_soat()
        self.client.force_login(self.mai)
        response = self.client.post(f'{URL}/{gd.pk}/tu-choi', {'ly_do': ' '}, follow=True)
        self.assertContains(response, 'Nhập lý do từ chối.')
        gd.refresh_from_db()
        self.assertEqual(gd.trang_thai, 'CAN_DOI_SOAT')
        with self.assertLogs('forme', 'INFO') as nhat_ky, self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(f'{URL}/{gd.pk}/tu-choi', {'ly_do': 'Không có tiền về tài khoản'}, follow=True)
        self.assertContains(response, f'Đã từ chối giao dịch {gd.ma_tham_chieu}.', count=1)
        self.assertIn(f'UC08 A4 doi_soat_tu_choi ma_tham_chieu={gd.ma_tham_chieu} nguoi={self.mai.pk} '
                      'ly_do=Không có tiền về tài khoản', ' '.join(nhat_ky.output))
        gd.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual(gd.trang_thai, 'THAT_BAI')
        self.assertEqual((order.trang_thai, order.trang_thai_tt), ('CHO_THANH_TOAN', 'CHUA_THU'))
        # Thất bại là trạng thái kết thúc: không xác nhận lại được.
        with self.assertRaisesMessage(LoiThanhToan, 'không còn ở trạng thái Cần đối soát'):
            ThanhToanCtrl(self.mai).xacNhanDoiSoat(gd.pk)

    def test_khoan_phai_thu_xac_nhan_giam_so_du_tat_toan(self):
        k = KhoanPhaiThu.objects.get(don_hang__ma_don='DH-2610-0087')
        self.client.force_login(self.b)
        response = self.client.post(f'/thanh-toan/khoan-phai-thu/{k.pk}', {'so_tien': 2000000})
        ma = parse_qs(urlparse(response.url).query)['maGD'][0]
        self.client.logout()
        self.gui_ket_qua(ma, 2000000, chu_ky='chu-ky-sai')
        gd = GiaoDichThanhToan.objects.get(ma_tham_chieu=ma)
        self.assertEqual(gd.trang_thai, 'CAN_DOI_SOAT')
        ThanhToanCtrl(self.mai).xacNhanDoiSoat(gd.pk)
        k.refresh_from_db()
        self.assertEqual((k.so_du, k.trang_thai), (Decimal(0), 'TAT_TOAN'))

    def test_hoan_can_doi_soat_xac_nhan_de_nghi_da_hoan(self):
        order = self.dat_don()
        DonHang.objects.filter(pk=order.pk).update(trang_thai='DA_HUY')
        thu = GiaoDichThanhToan.tao({'don_hang': order}, Decimal(1000000), 'THANH_CONG', ma_tham_chieu='GD-ONLINE-48',
                                    phuong_thuc='ONLINE')
        d = DeNghiHoanTien.objects.create(don_hang=order, nguon_phat_sinh='THU_SAU_HUY', so_tien=1000000,
                                          trang_thai='DA_DUYET', nguoi_lap=NhanVien.objects.get(ten_dang_nhap='banhang'),
                                          nguoi_duyet=NhanVien.objects.get(pk=self.ha.pk), ngay_duyet=timezone.now())
        hoan = ThanhToanCtrl(self.mai, adapter=CongTraSaiChuKy()).thucHienHoan(d.pk)
        self.assertEqual((hoan.trang_thai, hoan.giao_dich_goc_id), ('CAN_DOI_SOAT', thu.pk))
        d.refresh_from_db()
        self.assertEqual(d.trang_thai, 'DA_DUYET')
        self.client.force_login(self.mai)
        self.assertContains(self.client.get(GHI_THU), hoan.ma_tham_chieu)
        self.client.post(f'{URL}/{hoan.pk}/xac-nhan')
        hoan.refresh_from_db()
        d.refresh_from_db()
        order.refresh_from_db()
        # Đúng nhánh thành công UC21 b5: đề nghị Đã hoàn, đơn trả trước Đã hoàn tiền.
        self.assertEqual((hoan.trang_thai, d.trang_thai, order.trang_thai_tt), ('THANH_CONG', 'DA_HOAN', 'DA_HOAN'))

    def test_quyen_nv_kho_ban_hang_403(self):
        _, gd = self.thu_can_doi_soat()
        for ten in ('kho', 'banhang'):
            with self.subTest(tai_khoan=ten):
                nguoi = NguoiDung.objects.get(ten_dang_nhap=ten)
                self.client.force_login(nguoi)
                self.assertEqual(self.client.post(f'{URL}/{gd.pk}/xac-nhan').status_code, 403)
                self.assertEqual(self.client.post(f'{URL}/{gd.pk}/tu-choi', {'ly_do': 'x'}).status_code, 403)
                with self.assertRaises(PermissionDenied):
                    ThanhToanCtrl(nguoi).xacNhanDoiSoat(gd.pk)
        gd.refresh_from_db()
        self.assertEqual(gd.trang_thai, 'CAN_DOI_SOAT')
        self.client.force_login(self.mai)
        self.assertEqual(self.client.post(f'{URL}/999999/xac-nhan').status_code, 404)
        self.assertEqual(self.client.get(f'{URL}/{gd.pk}/xac-nhan').status_code, 405)
