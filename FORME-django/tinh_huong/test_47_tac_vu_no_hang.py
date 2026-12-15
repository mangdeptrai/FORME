"""Lát 4.7 – Tác vụ chuyển nợ quá hạn (Hình 3.16, UC20) và xét hạng (UC27 b5, BR04). BR04 "trả trễ" theo cách hiểu người soát chốt 08/12/2026 (docs/07 7.6). Bảng PL.1:
TC05: Khách có nợ quá hạn chọn mua chịu -> Từ chối mua chịu; vẫn cho chọn trả trước.
TC08: Chính sách hạng thay đổi sau khi khách đã đặt đơn -> Đơn cũ giữ nguyên tỷ lệ chiết khấu và thời hạn nợ đã chụp.
Dữ liệu mẫu (docs/07 mục 0.3): Cửa hàng B hạng Bạc, ba đơn Hoàn thành giao D−2, D−4, D−6, doanh thu thuần 51.216.000 đ;
ngưỡng Đồng 0–50 triệu, Bạc 50–150 triệu, Vàng từ 150 triệu. Ngày giả lập truyền bằng --ngay.
"""
from datetime import datetime, time, timedelta
from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.db.models import F
from django.utils import timezone

from m1_tai_khoan.models import KhachHang, LichSuHang
from m3_ban_hang.dieu_khien import KhongDuHanMuc
from m5_tai_chinh_cong_no.models import ButToanGhiNhan, GiaoDichThanhToan, KhoanPhaiThu
from .test_uc08_thanh_toan import CoSoThanhToan

DOANH_SO_MAU = Decimal(51216000)


class TacVu47Tests(CoSoThanhToan):
    def setUp(self):
        super().setUp()
        self.kh = KhachHang.objects.get(pk=self.b.pk)
        # Dữ liệu mẫu đặt ngay_xet_hang = D−8; xóa để mọi lần chạy trong test là lần đầu của tháng.
        KhachHang.objects.filter(pk=self.kh.pk).update(ngay_xet_hang=None)
        self.hom_nay = timezone.localdate()

    def chay(self, viec, ngay):
        out = StringIO()
        call_command('tac_vu_dinh_ky', '--viec', viec, '--ngay', ngay.isoformat(), stdout=out)
        return out.getvalue()

    def hang(self):
        return KhachHang.objects.select_related('hang_khach_hang').get(pk=self.kh.pk).hang_khach_hang.ma_hang

    def lich_su_tu_dong(self):
        return LichSuHang.objects.filter(khach_hang=self.kh, nguoi_thuc_hien__isnull=True)

    def them_doanh_so(self, so_tien):
        # Dàn dựng: tăng doanh thu bút toán BAN_HANG của một đơn mẫu Hoàn thành (UC13 b6 đã kiểm ở test_uc13).
        but_toan = ButToanGhiNhan.objects.filter(don_hang__khach_hang=self.kh, loai='BAN_HANG').order_by('pk').first()
        ButToanGhiNhan.objects.filter(pk=but_toan.pk).update(doanh_thu=F('doanh_thu') + so_tien)

    def tra_khoan_tat_toan(self, so_ngay_truoc, tre, so_tien=Decimal(1000000)):
        # Dàn dựng giao dịch THU Thành công cho khoản DH-2609-0051 (đã Tất toán, số dư 0 nên không thành nợ quá hạn):
        # ngày thu = hôm nay − so_ngay_truoc; hạn khoản đặt trước (tre) hoặc sau ngày thu một ngày.
        k = KhoanPhaiThu.objects.get(don_hang__ma_don='DH-2609-0051')
        ngay_thu = self.hom_nay - timedelta(days=so_ngay_truoc)
        KhoanPhaiThu.objects.filter(pk=k.pk).update(
            ngay_den_han=ngay_thu - timedelta(days=1) if tre else ngay_thu + timedelta(days=1))
        thoi_diem = timezone.make_aware(datetime.combine(ngay_thu, time(9)))
        # Giao dịch thu sẵn có của khoản trong dữ liệu mẫu dời về cùng ngày thu để chỉ một mốc quyết định trễ/đúng hạn.
        GiaoDichThanhToan.objects.filter(khoan_phai_thu=k).update(thoi_diem=thoi_diem)
        GiaoDichThanhToan.tao({'khoan_phai_thu': k}, so_tien, 'THANH_CONG', ma_tham_chieu=f'GD-TT-{so_ngay_truoc}-{tre}',
                              phuong_thuc='CHUYEN_KHOAN', thoi_diem=thoi_diem)
        return k

    def test_doanh_so_12_thang_la_doanh_thu_thuan_don_hoan_thanh(self):
        self.assertEqual(self.kh.tinhDoanhSo12Thang(self.hom_nay), DOANH_SO_MAU)
        # Quá 12 tháng sau mốc giao thành công: không còn tính.
        self.assertEqual(self.kh.tinhDoanhSo12Thang(self.hom_nay + timedelta(days=400)), 0)

    def test_nang_hang_khi_dat_nguong_khong_no_qua_han(self):
        self.them_doanh_so(Decimal(100000000))  # 151.216.000 ≥ 150 triệu.
        self.assertIn('xet_hang: 1', self.chay('xet_hang', self.hom_nay))
        self.assertEqual(self.hang(), 'VANG')
        ls = self.lich_su_tu_dong().get()
        self.assertEqual((ls.hang_cu.ma_hang, ls.hang_moi.ma_hang), ('BAC', 'VANG'))
        self.assertIn('doanh số 12 tháng 151.216.000 đ – nâng hạng (BR04).', ls.ly_do)
        self.assertEqual(KhachHang.objects.get(pk=self.kh.pk).ngay_xet_hang, self.hom_nay)

    def test_khong_nang_vi_co_no_qua_han(self):
        self.them_doanh_so(Decimal(100000000))
        KhoanPhaiThu.objects.filter(khach_hang=self.kh, so_du__gt=0).update(
            ngay_den_han=self.hom_nay - timedelta(days=1))
        self.assertIn('xet_hang: 0', self.chay('xet_hang', self.hom_nay))
        self.assertEqual(self.hang(), 'BAC')
        self.assertFalse(self.lich_su_tu_dong().exists())
        self.assertEqual(KhachHang.objects.get(pk=self.kh.pk).ngay_xet_hang, self.hom_nay)  # Đã xét tháng này.

    def test_khong_nang_vi_tra_tre(self):
        # BR04 (cách hiểu "trả trễ" người soát chốt 08/12/2026, docs/07 7.6): đủ ngưỡng, không nợ quá hạn, có một
        # khoản trả sau hạn cách đây 1 tháng -> không nâng, giữ hạng.
        self.them_doanh_so(Decimal(100000000))
        self.tra_khoan_tat_toan(30, tre=True)
        self.assertFalse(self.kh.coNoQuaHan(self.hom_nay))
        self.assertTrue(self.kh.coTraTre3Thang(self.hom_nay))
        self.assertIn('xet_hang: 0', self.chay('xet_hang', self.hom_nay))
        self.assertEqual(self.hang(), 'BAC')
        self.assertFalse(self.lich_su_tu_dong().exists())

    def test_tra_tre_mot_phan_cung_chan_nang(self):
        self.them_doanh_so(Decimal(100000000))
        self.tra_khoan_tat_toan(10, tre=True, so_tien=Decimal(500000))  # Chỉ trả một phần mà trễ.
        self.assertIn('xet_hang: 0', self.chay('xet_hang', self.hom_nay))
        self.assertEqual(self.hang(), 'BAC')

    def test_tra_tre_qua_3_thang_duoc_nang(self):
        self.them_doanh_so(Decimal(100000000))
        self.tra_khoan_tat_toan(100, tre=True)  # Ngày thu đã ra khỏi cửa sổ 3 tháng.
        self.assertFalse(self.kh.coTraTre3Thang(self.hom_nay))
        self.assertIn('xet_hang: 1', self.chay('xet_hang', self.hom_nay))
        self.assertEqual(self.hang(), 'VANG')

    def test_tra_dung_han_duoc_nang(self):
        self.them_doanh_so(Decimal(100000000))
        self.tra_khoan_tat_toan(30, tre=False)
        self.assertFalse(self.kh.coTraTre3Thang(self.hom_nay))
        self.assertIn('xet_hang: 1', self.chay('xet_hang', self.hom_nay))
        self.assertEqual(self.hang(), 'VANG')

    def test_tra_tre_khong_lam_ha_hang(self):
        # Trả trễ chỉ chặn nâng; khách vẫn đạt ngưỡng Bạc thì giữ Bạc.
        self.tra_khoan_tat_toan(30, tre=True)
        self.assertIn('xet_hang: 0', self.chay('xet_hang', self.hom_nay))
        self.assertEqual(self.hang(), 'BAC')

    def test_ha_hang_khi_khong_con_dat_nguong_va_chay_lap_khong_ghi_lan_hai(self):
        ngay = self.hom_nay + timedelta(days=400)  # Đơn mẫu đã ra khỏi cửa sổ 12 tháng: doanh số 0.
        self.assertIn('xet_hang: 1', self.chay('xet_hang', ngay))
        self.assertEqual(self.hang(), 'DONG')
        ls = self.lich_su_tu_dong().get()
        self.assertEqual((ls.hang_cu.ma_hang, ls.hang_moi.ma_hang, ls.nguoi_thuc_hien_id), ('BAC', 'DONG', None))
        self.assertIn('không còn đạt ngưỡng, hạ hạng (BR04)', ls.ly_do)
        # Chạy lại cùng tháng (ngày khác): không xét lại, không ghi lich_su_hang lần hai.
        self.assertIn('xet_hang: 0', self.chay('xet_hang', ngay + timedelta(days=1) if ngay.day < 28 else ngay))
        self.assertIn('xet_hang: 0', self.chay('xet_hang', ngay))
        self.assertEqual(self.lich_su_tu_dong().count(), 1)
        # Tháng sau: xét lại, hạng không đổi -> không ghi lịch sử.
        thang_sau = (ngay.replace(day=1) + timedelta(days=32)).replace(day=1)
        self.assertIn('xet_hang: 0', self.chay('xet_hang', thang_sau))
        self.assertEqual(KhachHang.objects.get(pk=self.kh.pk).ngay_xet_hang, thang_sau)
        self.assertEqual(self.lich_su_tu_dong().count(), 1)

    def test_tc08_don_tao_truoc_khi_doi_hang_giu_chiet_khau_cu(self):
        cu = self.dat_don()
        self.assertEqual((cu.ma_hang_ap_dung, cu.ty_le_chiet_khau), ('BAC', Decimal(3)))
        tong_cu, so_ngay_no_cu = cu.tong_thanh_toan, cu.so_ngay_no
        self.them_doanh_so(Decimal(100000000))
        self.chay('xet_hang', self.hom_nay)
        self.assertEqual(self.hang(), 'VANG')
        cu.refresh_from_db()
        self.assertEqual((cu.ma_hang_ap_dung, cu.ty_le_chiet_khau, cu.tong_thanh_toan, cu.so_ngay_no),
                         ('BAC', Decimal(3), tong_cu, so_ngay_no_cu))
        moi = self.dat_don()  # Hạng mới chỉ áp dụng cho đơn mới (BR04).
        self.assertEqual((moi.ma_hang_ap_dung, moi.ty_le_chiet_khau), ('VANG', Decimal(5)))

    def test_chuyen_no_qua_han_va_tc05_chan_mua_chiu(self):
        cac = {k.don_hang.ma_don: k for k in KhoanPhaiThu.objects.filter(khach_hang=self.kh, so_du__gt=0)}
        k87, k110 = cac['DH-2610-0087'], cac['DH-2610-0110']
        ngay = k87.ngay_den_han + timedelta(days=1)  # Qua hạn khoản 0087, khoản 0110 chưa đến hạn.
        self.assertIn('chuyen_no_qua_han: 1', self.chay('chuyen_no_qua_han', ngay))
        k87.refresh_from_db()
        k110.refresh_from_db()
        self.assertEqual((k87.trang_thai, k110.trang_thai), ('QUA_HAN', 'CHUA_DEN_HAN'))
        self.assertEqual(k87.so_du, Decimal(2000000))  # Số dư không đổi.
        # Chạy lặp: không chuyển lần hai; khoản Tất toán (số dư 0) không bao giờ chuyển.
        self.assertIn('chuyen_no_qua_han: 0', self.chay('chuyen_no_qua_han', ngay))
        self.assertEqual(KhoanPhaiThu.objects.get(don_hang__ma_don='DH-2609-0051').trang_thai, 'TAT_TOAN')
        # TC05: khách có nợ Quá hạn chọn mua chịu -> từ chối; trả trước vẫn đặt được.
        with self.assertRaisesMessage(KhongDuHanMuc, 'Khách hàng có khoản phải thu quá hạn.'):
            self.dat_don('MUA_CHIU')
        self.assertEqual(self.dat_don('TRA_TRUOC').hinh_thuc_tt, 'TRA_TRUOC')
