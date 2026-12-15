"""UC19 / Hình 3.14a/b; BR13. Bảng PL.1:
TC14: Ghi thu 2 triệu cho khoản phải thu còn 1 triệu -> Chặn số tiền vượt số dư; số dư không âm.
TC10: Khách chuyển 6 triệu cho đơn trả trước 10 triệu -> Đơn ở Thu một phần, chưa được xuất kho; hiển thị còn phải thu
4 triệu. Đơn ví dụ xuyên suốt có tổng 10.820.000, chuyển 6.000.000 -> còn 4.820.000 (cùng quy tắc, khác số tròn).
"""
import shutil
import tempfile
from datetime import timedelta
from decimal import Decimal
from io import BytesIO
from pathlib import Path

from django.core.exceptions import PermissionDenied
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.utils import timezone
from PIL import Image

from m1_tai_khoan.models import NguoiDung
from m3_ban_hang.models import GiuHang
from m4_kho_giao_hang.dieu_khien import KhoCtrl, LoiKho
from m5_tai_chinh_cong_no.dieu_khien import DON, KHOAN_PHAI_THU, LoiThanhToan, ThanhToanCtrl
from m5_tai_chinh_cong_no.models import GiaoDichThanhToan, KhoanPhaiThu
from .test_uc08_thanh_toan import CoSoThanhToan

URL = '/noi-bo/tai-chinh/ghi-thu'


def pdf(ten='sao-ke.pdf'):
    return SimpleUploadedFile(ten, b'%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n', 'application/pdf')


def png(ten='phieu-thu.png'):
    out = BytesIO()
    Image.new('RGB', (4, 4), 'white').save(out, format='PNG')
    return SimpleUploadedFile(ten, out.getvalue(), 'image/png')


class UC19Tests(CoSoThanhToan):
    def setUp(self):
        super().setUp()
        self.thu_muc = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.thu_muc, ignore_errors=True)
        cai_dat = override_settings(THU_MUC_CHUNG_TU=self.thu_muc)
        cai_dat.enable()
        self.addCleanup(cai_dat.disable)
        self.ke_toan = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        self.ctrl = ThanhToanCtrl(self.ke_toan)

    def ghi(self, doi_tuong, so_tien, ma, tep=None, ngay=None):
        return self.ctrl.ghiThu(doi_tuong, so_tien, ma, phuongThuc='CHUYEN_KHOAN',
                                ngayThu=ngay or timezone.localdate(), chungTu=tep if tep is not None else pdf())

    def khoan(self, so_du):
        order = self.dat_don('MUA_CHIU')
        # Dàn dựng UC13 b7 (đã kiểm ở test_uc13): khoản phải thu của đơn, rồi trả bớt bằng UC19 tới số dư cần.
        khoan = KhoanPhaiThu.tao(order, order.tong_thanh_toan, timezone.localdate() + timedelta(days=15),
                                 timezone.localdate())
        if order.tong_thanh_toan > so_du:
            self.ghi((KHOAN_PHAI_THU, khoan.pk), order.tong_thanh_toan - so_du, f'FT-TRUOC-{khoan.pk}')
        khoan.refresh_from_db()
        return khoan

    def test_tc14_ghi_2_trieu_khoan_con_1_trieu_bi_chan_so_du_khong_am(self):
        khoan = self.khoan(Decimal(1000000))
        self.assertEqual(khoan.so_du, Decimal(1000000))
        self.client.force_login(self.ke_toan)
        response = self.client.post(URL, {'doi_tuong': f'{KHOAN_PHAI_THU}-{khoan.pk}', 'so_tien': 2000000,
                                          'phuong_thuc': 'CHUYEN_KHOAN', 'ngay_thu': timezone.localdate().isoformat(),
                                          'ma_tham_chieu': 'FT26318002345', 'chung_tu': pdf()})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Số tiền vượt số dư 1.000.000.')
        khoan.refresh_from_db()
        self.assertEqual((khoan.so_du, khoan.trang_thai), (Decimal(1000000), 'CHUA_DEN_HAN'))
        self.assertFalse(GiaoDichThanhToan.objects.filter(ma_tham_chieu='FT26318002345').exists())
        so_tep = len(list(self.thu_muc.iterdir()))
        # Ghi đúng 1.000.000 qua giao diện -> TAT_TOAN, người xác nhận = kế toán, có chứng từ.
        response = self.client.post(URL, {'doi_tuong': f'{KHOAN_PHAI_THU}-{khoan.pk}', 'so_tien': 1000000,
                                          'phuong_thuc': 'TIEN_MAT', 'ngay_thu': timezone.localdate().isoformat(),
                                          'ma_tham_chieu': 'FT26318002345', 'chung_tu': png()})
        self.assertRedirects(response, URL)
        khoan.refresh_from_db()
        self.assertEqual((khoan.so_du, khoan.trang_thai), (Decimal(0), 'TAT_TOAN'))
        gd = GiaoDichThanhToan.objects.get(ma_tham_chieu='FT26318002345')
        self.assertEqual((gd.trang_thai, gd.phuong_thuc, gd.nguoi_xac_nhan_id, gd.khoan_phai_thu_id),
                         ('THANH_CONG', 'TIEN_MAT', self.ke_toan.pk, khoan.pk))
        self.assertTrue((self.thu_muc / Path(gd.chung_tu).name).is_file())
        self.assertEqual(len(list(self.thu_muc.iterdir())), so_tep + 1)  # Lần bị chặn không để lại tệp.

    def test_tc10_chuyen_thieu_thu_mot_phan_khong_xuat_kho_roi_thu_du(self):
        order = self.dat_don('TRA_TRUOC')
        self.assertEqual(order.tong_thanh_toan, Decimal(10820000))
        kq = self.ghi((DON, order.pk), Decimal(6000000), 'FT-TC10-1')
        self.assertEqual((kq['da_ghi'], kq['con_lai']), (False, Decimal(4820000)))
        order.refresh_from_db()
        # UC19 A3: khoản thu vẫn ghi, Thu một phần, giữ nguyên trạng thái xử lý; hạn giữ còn nguyên.
        self.assertEqual((order.trang_thai, order.trang_thai_tt), ('CHO_THANH_TOAN', 'THU_MOT_PHAN'))
        self.assertIsNotNone(order.han_giu_hang)
        with self.assertRaises(LoiKho):  # BR13: chưa thu đủ thì không xuất kho được.
            KhoCtrl(NguoiDung.objects.get(ten_dang_nhap='kho')).batDauChuanBi(order.pk)
        self.client.force_login(self.b)
        self.assertContains(self.client.get(f'/don-hang/{order.ma_don}'), 'Còn phải thu: 4.820.000 đ')
        # Ghi vượt số còn phải thu bị chặn.
        with self.assertRaises(LoiThanhToan):
            self.ghi((DON, order.pk), Decimal(4820001), 'FT-TC10-VUOT')
        # Khách trả nốt qua cổng (UC08): số tiền = số còn phải thu, thu đủ -> bỏ hạn giữ, Sẵn sàng xuất kho.
        ma, url = self.bat_dau_thanh_toan(order)
        self.assertEqual(GiaoDichThanhToan.objects.get(ma_tham_chieu=ma).so_tien, Decimal(4820000))
        action, data = self.form_cong(url, 'Thanh toán thành công')
        self.client.post(action, data)
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.trang_thai_tt, order.han_giu_hang),
                         ('SAN_SANG_XUAT', 'DA_THU_DU', None))
        self.assertEqual(set(GiuHang.objects.filter(don_hang=order).values_list('het_han_luc', flat=True)), {None})
        self.assertEqual(order.layDaThu(), Decimal(10820000))

    def test_tc10_dung_so_rpn3_chuyen_6_trieu_cho_don_10_trieu_con_4_trieu(self):
        # Lát 8.1: đúng con số TC10. Dàn dựng trên CSDL test: đơn trả trước tổng 10.000.000
        # (tiền hàng 10.000.000 − chiết khấu 150.000 + phí vận chuyển 150.000).
        order = self.dat_don('TRA_TRUOC')
        from m3_ban_hang.models import DonHang
        DonHang.objects.filter(pk=order.pk).update(tien_hang=10000000, tien_chiet_khau=150000, phi_van_chuyen=150000,
                                                   tong_thanh_toan=10000000)
        order.refresh_from_db()
        kq = self.ghi((DON, order.pk), Decimal(6000000), 'FT-TC10-RPN3')
        self.assertEqual((kq['da_ghi'], kq['con_lai']), (False, Decimal(4000000)))
        order.refresh_from_db()
        # Kết quả mong đợi: Đơn ở Thu một phần, chưa được xuất kho; hiển thị còn phải thu 4 triệu.
        self.assertEqual((order.trang_thai, order.trang_thai_tt), ('CHO_THANH_TOAN', 'THU_MOT_PHAN'))
        with self.assertRaises(LoiKho):
            KhoCtrl(NguoiDung.objects.get(ten_dang_nhap='kho')).batDauChuanBi(order.pk)
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'CHO_THANH_TOAN')
        self.client.force_login(self.b)
        self.assertContains(self.client.get(f'/don-hang/{order.ma_don}'), 'Còn phải thu: 4.000.000 đ')

    def test_a1_trung_ma_tham_chieu_hien_giao_dich_cu_khong_ghi_lai(self):
        order = self.dat_don('TRA_TRUOC')
        self.ghi((DON, order.pk), Decimal(2000000), 'FT-A1')
        kq = self.ghi((DON, order.pk), Decimal(2000000), 'FT-A1')
        self.assertTrue(kq['da_ghi'])
        self.assertEqual(GiaoDichThanhToan.objects.filter(ma_tham_chieu='FT-A1').count(), 1)
        self.assertEqual(order.layDaThu(), Decimal(2000000))
        # Mã đã THANH_CONG qua UC08 cũng là A1.
        ma, _ = self.bat_dau_thanh_toan(order)
        self.gui_ket_qua(ma, 8820000)
        self.client.force_login(self.ke_toan)
        response = self.client.post(URL, {'doi_tuong': f'{DON}-{order.pk}', 'so_tien': 100,
                                          'phuong_thuc': 'CHUYEN_KHOAN', 'ngay_thu': timezone.localdate().isoformat(),
                                          'ma_tham_chieu': ma, 'chung_tu': pdf()})
        self.assertContains(response, 'đã được ghi nhận thành công; không ghi lại')
        self.assertContains(response, ma)
        self.assertEqual(GiaoDichThanhToan.objects.filter(ma_tham_chieu=ma).count(), 1)

    def test_a2_thieu_chung_tu_sai_dinh_dang_so_tien_khong_hop_le(self):
        order = self.dat_don('TRA_TRUOC')
        self.client.force_login(self.ke_toan)
        co_ban = {'doi_tuong': f'{DON}-{order.pk}', 'so_tien': 1000000, 'phuong_thuc': 'CHUYEN_KHOAN',
                  'ngay_thu': timezone.localdate().isoformat(), 'ma_tham_chieu': 'FT-A2'}
        self.assertContains(self.client.post(URL, co_ban), 'Trường này là bắt buộc.')
        txt = SimpleUploadedFile('a.txt', b'khong phai chung tu', 'text/plain')
        self.assertContains(self.client.post(URL, {**co_ban, 'chung_tu': txt}), 'Chứng từ không hợp lệ.')
        to = SimpleUploadedFile('to.pdf', b'%PDF-' + b'0' * (5 * 1024 * 1024), 'application/pdf')
        self.assertContains(self.client.post(URL, {**co_ban, 'chung_tu': to}), 'Chứng từ vượt quá 5 MiB.')
        self.assertContains(self.client.post(URL, {**co_ban, 'so_tien': 0, 'chung_tu': pdf()}),
                            'lớn hơn hoặc bằng với 1')
        self.assertFalse(GiaoDichThanhToan.objects.filter(don_hang=order).exists())
        self.assertEqual(list(self.thu_muc.iterdir()), [])
        with self.assertRaises(LoiThanhToan):
            self.ghi((DON, order.pk), Decimal(0), 'FT-A2-0')

    def test_trang_ghi_thu_danh_sach_can_doi_soat_va_quyen(self):
        order = self.dat_don('TRA_TRUOC')
        ma, _ = self.bat_dau_thanh_toan(order)
        self.gui_ket_qua(ma, 10820000, chu_ky='0' * 64)  # A4 -> CAN_DOI_SOAT.
        self.client.force_login(self.ke_toan)
        html = self.client.get(URL).content.decode()
        for chu in ('Ghi nhận thanh toán thủ công', 'Xác nhận ghi thu', 'Mã tham chiếu ngân hàng', 'Chứng từ',
                    'Ngày thu', f'{order.ma_don} · còn 10.820.000 đ', 'Giao dịch cần đối soát', ma,
                    '>Xác nhận</button>', '>Từ chối</button>', 'name="ly_do"'):  # Lát 4.8: hai nút thật.
            self.assertIn(chu, html)
        self.assertIn('href="/noi-bo/tai-chinh/ghi-thu"', html)  # Menu Kế toán "Ghi nhận thu" bật thật.
        self.assertIn('selected', self.client.get(f'{URL}?doi_tuong={DON}-{order.pk}').content.decode())
        kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.client.force_login(kho)
        self.assertEqual(self.client.get(URL).status_code, 403)
        self.assertEqual(self.client.post(URL, {}).status_code, 403)
        with self.assertRaises(PermissionDenied):
            ThanhToanCtrl(kho).ghiThu((DON, order.pk), Decimal(1), 'X', phuongThuc='TIEN_MAT',
                                      ngayThu=timezone.localdate(), chungTu=pdf())
        with self.assertRaises(PermissionDenied):
            ThanhToanCtrl(self.b).layTrangGhiThu()
