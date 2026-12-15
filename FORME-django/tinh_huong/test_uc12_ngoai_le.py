"""UC12 / Hình 3.5, 3.6, 6.6; BR08, BR13, BR15; UC08 A5, A6; UC19 A4. Bảng PL.1:
TC12: Khách thanh toán đủ sau khi đơn đã quá hạn giữ -> Tạo bản ghi giữ hàng mới; đủ hàng thì đơn sẵn sàng xuất, thiếu hàng
chuyển ngoại lệ.
TC13: Kết quả thanh toán về sau khi đơn đã hủy -> Ghi nhận khoản thu, không khôi phục đơn; đơn vào danh sách Tiền chờ hoàn.
TC33: Đơn đã hủy nhận thêm một khoản chuyển tiền có chứng từ hợp lệ -> Ghi THU một lần và đưa vào Tiền chờ hoàn; đơn vẫn Đã
hủy, không có giữ hàng mới hoặc lệnh Sẵn sàng xuất kho.
Thời hạn rút ngắn bằng BANSI (docs/05 mục 5.5) thay cho chờ 48/72 giờ thật.
"""
import shutil
import tempfile
from datetime import timedelta
from decimal import Decimal
from io import StringIO
from pathlib import Path

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone

from m1_tai_khoan.models import NguoiDung
from m3_ban_hang.dieu_khien import DatHangCtrl
from m3_ban_hang.models import DonHang, GiuHang, LichSuTrangThaiDon
from m4_kho_giao_hang.models import TonKho
from m5_tai_chinh_cong_no.dieu_khien import DON, ThanhToanCtrl
from m5_tai_chinh_cong_no.models import GiaoDichThanhToan, KhoanPhaiThu
from m6_hau_ban_hang.models import DeNghiHoanTien
from .test_uc08_thanh_toan import CoSoThanhToan
from .test_uc19_ghi_thu import pdf

NB01 = '/noi-bo/ban-hang/ngoai-le'
GIU_NGAN = {**settings.BANSI, 'THOI_HAN_GIU_HANG': timedelta(seconds=0)}


class UC12Tests(CoSoThanhToan):
    def setUp(self):
        super().setUp()
        self.nv = NguoiDung.objects.get(ten_dang_nhap='banhang')
        self.thu_muc = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.thu_muc, ignore_errors=True)
        cai_dat = override_settings(THU_MUC_CHUNG_TU=self.thu_muc)
        cai_dat.enable()
        self.addCleanup(cai_dat.disable)

    def ton(self):
        return {t.bien_the_id: (t.ton_thuc_te, t.ton_da_giu) for t in TonKho.objects.filter(
            bien_the_id__in=[self.den.pk, self.trang.pk])}

    def don_het_han(self):
        # BANSI["THOI_HAN_GIU_HANG"] = 0: đơn đặt xong là quá hạn giữ; tác vụ chạy một lượt (UC12 b1).
        with override_settings(BANSI=GIU_NGAN):
            order = self.dat_don()
        out = StringIO()
        call_command('tac_vu_dinh_ky', '--viec', 'het_han_giu_hang', stdout=out)
        order.refresh_from_db()
        return order, out.getvalue()

    def thieu_trang(self, kha_dung=10):
        # Dàn dựng: đơn khác đã giữ hết Trắng/M, chỉ còn `kha_dung` chiếc khả dụng.
        t = TonKho.objects.get(bien_the=self.trang)
        TonKho.objects.filter(pk=t.pk).update(ton_da_giu=t.ton_thuc_te - kha_dung)

    def nv_post(self, url, data=None, **kw):
        self.client.force_login(self.nv)
        return self.client.post(url, data or {}, **kw)

    def test_b1_het_han_vao_ngoai_le_giai_phong_ton_da_giu(self):
        truoc = self.ton()
        order, out = self.don_het_han()
        self.assertIn('het_han_giu_hang: 1', out)
        self.assertEqual((order.trang_thai, order.ly_do_ngoai_le, order.trang_thai_tt),
                         ('CHO_XU_LY_NGOAI_LE', 'QUA_HAN_GIU', 'CHUA_THU'))
        self.assertIsNotNone(order.ngay_vao_ngoai_le)
        self.assertEqual(set(GiuHang.objects.filter(don_hang=order).values_list('trang_thai', flat=True)),
                         {'DA_GIAI_PHONG'})
        self.assertEqual(self.ton(), truoc)  # Giữ 50 + 50 rồi giải phóng: ton_da_giu về như trước khi đặt.
        self.assertEqual(LichSuTrangThaiDon.objects.filter(don_hang=order, trang_thai_moi='CHO_XU_LY_NGOAI_LE',
                                                           nguoi_thuc_hien=None).count(), 1)
        self.assertFalse(DeNghiHoanTien.objects.filter(don_hang=order).exists())  # Không lập hoàn ở b1.
        # Chạy lại: không đổi gì (một transaction mỗi đơn, kiểm lại dưới khóa).
        out = StringIO()
        call_command('tac_vu_dinh_ky', '--viec', 'het_han_giu_hang', stdout=out)
        self.assertIn('het_han_giu_hang: 0', out.getvalue())
        # NB-01 (Hình 6.6): thẻ đếm, dòng đơn, tồn khả dụng Đủ, nút Giữ lại hàng, Hủy; menu "Đơn ngoại lệ" là link.
        self.client.force_login(self.nv)
        page = self.client.get(NB01)
        self.assertEqual(page.context['dem']['QUA_HAN_GIU'], 1)
        html = page.content.decode()
        for chu in ('Hàng đợi bán hàng – Đơn ngoại lệ', 'Các đơn bị dừng luồng tự động cần nhân viên bán hàng xử lý '
                    '(UC12).', 'Quá hạn giữ hàng', 'Thiếu hàng khi xuất', 'Đã thanh toán, thiếu hàng',
                    'Yêu cầu chờ duyệt', order.ma_don, 'Quá hạn giữ', 'Chưa TT', '10.820.000 đ', '>Đủ<',
                    '>Giữ lại hàng<', '>Hủy<', 'Nhân viên không được sửa số lượng hay đổi hình thức thanh toán; hủy '
                    'đơn đã thanh toán sẽ sinh đề nghị hoàn tiền chờ Kế toán duyệt.',
                    'href="/noi-bo/ban-hang/ngoai-le" data-menu="ngoai_le"'):
            self.assertIn(chu, html)
        chi_tiet = self.client.get(f'{NB01}/{order.ma_don}')
        self.assertContains(chi_tiet, 'Thời hạn xử lý còn lại')
        self.assertEqual([r['kha_dung'] >= 50 for r in chi_tiet.context['cac_sku']], [True, True])
        # Khách vẫn được thanh toán tiếp (UC12 b1, A4).
        self.assertTrue(ThanhToanCtrl.donDuocThanhToan(order))

    def test_b4_giu_lai_tao_ban_ghi_moi_a3_chan_lan_hai_a5_tu_huy(self):
        order, _ = self.don_het_han()
        truoc = self.ton()
        response = self.nv_post(f'{NB01}/{order.ma_don}/giu-lai', follow=True)
        self.assertContains(response, f'Đã giữ lại hàng cho đơn {order.ma_don}; đơn chuyển Chờ thanh toán.', count=1)
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.so_lan_giu_lai, order.ngay_vao_ngoai_le), ('CHO_THANH_TOAN', 1, None))
        self.assertAlmostEqual(order.han_giu_hang, timezone.now() + timedelta(hours=48), delta=timedelta(minutes=1))
        # Bản ghi MỚI: 2 bản đã giải phóng giữ nguyên lịch sử + 2 bản Đang giữ mới (không kích hoạt lại).
        self.assertEqual(GiuHang.objects.filter(don_hang=order).count(), 4)
        moi = GiuHang.objects.filter(don_hang=order, trang_thai='DANG_GIU')
        self.assertEqual(moi.count(), 2)
        self.assertEqual({g.het_han_luc for g in moi}, {order.han_giu_hang})
        self.assertEqual(GiuHang.objects.filter(don_hang=order, trang_thai='DA_GIAI_PHONG').count(), 2)
        sau = self.ton()
        self.assertEqual([sau[i][1] - truoc[i][1] for i in (self.den.pk, self.trang.pk)], [50, 50])
        # A5: hết hạn giữ mới vẫn chưa thu -> đợt ngoại lệ mới 72 giờ mới.
        DonHang.objects.filter(pk=order.pk).update(han_giu_hang=timezone.now() - timedelta(seconds=1))
        call_command('tac_vu_dinh_ky', '--viec', 'het_han_giu_hang', stdout=StringIO())
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.ly_do_ngoai_le), ('CHO_XU_LY_NGOAI_LE', 'QUA_HAN_GIU'))
        self.assertAlmostEqual(order.ngay_vao_ngoai_le, timezone.now(), delta=timedelta(minutes=1))
        # A3: không cho giữ lại lần hai (kiểm ở Ctrl và ẩn nút ở NB-01).
        response = self.nv_post(f'{NB01}/{order.ma_don}/giu-lai')
        self.assertContains(response, 'Đơn chưa thanh toán đã được giữ lại một lần (UC12 A3).')
        self.assertEqual(GiuHang.objects.filter(don_hang=order, trang_thai='DANG_GIU').count(), 0)
        self.assertNotContains(self.client.get(NB01), '>Giữ lại hàng<')
        # A5: hết 72 giờ mà chưa thu đồng nào -> tự hủy, không phát sinh hoàn tiền.
        DonHang.objects.filter(pk=order.pk).update(ngay_vao_ngoai_le=timezone.now() - timedelta(hours=72, seconds=1))
        call_command('tac_vu_dinh_ky', '--viec', 'het_han_giu_hang', stdout=StringIO())
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'DA_HUY')
        self.assertFalse(DeNghiHoanTien.objects.filter(don_hang=order).exists())
        self.assertEqual(self.ton(), truoc)

    def test_a5_da_thu_mot_phan_khong_tu_huy_nhac_nv(self):
        order, _ = self.don_het_han()
        # Dàn dựng UC19 A3 (đã kiểm ở test_uc19): khách chuyển thiếu 1.000.000 khi đơn đang ngoại lệ.
        ke_toan = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        ThanhToanCtrl(ke_toan).ghiThu((DON, order.pk), Decimal(1000000), 'FT-A5-1', phuongThuc='CHUYEN_KHOAN',
                                      ngayThu=timezone.localdate(), chungTu=pdf())
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.trang_thai_tt), ('CHO_XU_LY_NGOAI_LE', 'THU_MOT_PHAN'))
        DonHang.objects.filter(pk=order.pk).update(ngay_vao_ngoai_le=timezone.now() - timedelta(hours=73))
        with self.assertLogs('forme', 'WARNING') as nhat_ky, self.captureOnCommitCallbacks(execute=True):
            call_command('tac_vu_dinh_ky', '--viec', 'het_han_giu_hang', stdout=StringIO())
        self.assertIn(f'UC12 A5 nhac_nv_qtv ma_don={order.ma_don}', ' '.join(nhat_ky.output))
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'CHO_XU_LY_NGOAI_LE')  # Không tự hủy vì đã có tiền.
        self.client.force_login(self.nv)
        self.assertContains(self.client.get(NB01), '>Hủy + hoàn<')

    def test_a1_thieu_hang_hoan_tac_va_hen_kiem_tra(self):
        order, _ = self.don_het_han()
        self.thieu_trang(10)
        truoc_ton, truoc_giu = self.ton(), GiuHang.objects.filter(don_hang=order).count()
        self.client.force_login(self.nv)
        html = self.client.get(NB01).content.decode()
        self.assertIn('Thiếu 40 AO-A-TRANG-M', html)
        self.assertIn('>Hẹn kiểm tra<', html)
        response = self.nv_post(f'{NB01}/{order.ma_don}/giu-lai')
        self.assertContains(response, 'Vẫn thiếu hàng: AO-A-TRANG-M cần 50, khả dụng 10. Ghi ngày hẹn kiểm tra lại.',
                            count=1)
        # Hoàn tác toàn bộ lần giữ lại: Đen/M đủ hàng cũng không được giữ riêng.
        self.assertEqual((self.ton(), GiuHang.objects.filter(don_hang=order).count()), (truoc_ton, truoc_giu))
        han = timezone.localdate() + timedelta(days=5)
        response = self.nv_post(f'{NB01}/{order.ma_don}/giu-lai', {'ngay_hen': han.isoformat()})
        self.assertContains(response, 'Ngày hẹn phải trong thời hạn xử lý còn lại.')
        hen = timezone.localdate() + timedelta(days=1)
        response = self.nv_post(f'{NB01}/{order.ma_don}/giu-lai', {'ngay_hen': hen.isoformat()}, follow=True)
        self.assertContains(response, f'Đã ghi hẹn kiểm tra lại ngày {hen:%d/%m/%Y}')
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.so_lan_giu_lai), ('CHO_XU_LY_NGOAI_LE', 0))
        ls = LichSuTrangThaiDon.objects.filter(don_hang=order).latest('pk')
        self.assertEqual((ls.trang_thai_cu, ls.trang_thai_moi, ls.nguoi_thuc_hien_id),
                         ('CHO_XU_LY_NGOAI_LE', 'CHO_XU_LY_NGOAI_LE', self.nv.pk))  # Q6: ngày hẹn ở ly_do.
        self.assertTrue(ls.ly_do.startswith(f'Hẹn kiểm tra lại {hen:%d/%m/%Y}. Thiếu: AO-A-TRANG-M cần 50'))
        self.assertEqual(self.ton(), truoc_ton)

    def test_tc12_thanh_toan_du_khi_qua_han_giu_du_hang_va_thieu_hang(self):
        # Đủ hàng (UC08): giữ lại bằng bản ghi MỚI hetHanLuc rỗng, Sẵn sàng xuất kho.
        order, _ = self.don_het_han()
        ma, _ = self.bat_dau_thanh_toan(order)
        self.assertEqual(self.gui_ket_qua(ma, 10820000).json()['trang_thai'], 'THANH_CONG')
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.trang_thai_tt, order.ngay_vao_ngoai_le, order.han_giu_hang),
                         ('SAN_SANG_XUAT', 'DA_THU_DU', None, None))
        self.assertEqual(GiuHang.objects.filter(don_hang=order).count(), 4)
        self.assertEqual(GiuHang.objects.filter(don_hang=order, trang_thai='DANG_GIU', het_han_luc=None).count(), 2)
        # Thiếu hàng (UC08): không giữ một phần, đơn ở lại ngoại lệ với lý do DA_TT_THIEU_HANG.
        order2, _ = self.don_het_han()
        self.thieu_trang(10)
        truoc = self.ton()
        ma2, _ = self.bat_dau_thanh_toan(order2)
        self.gui_ket_qua(ma2, 10820000)
        order2.refresh_from_db()
        self.assertEqual((order2.trang_thai, order2.ly_do_ngoai_le, order2.trang_thai_tt),
                         ('CHO_XU_LY_NGOAI_LE', 'DA_TT_THIEU_HANG', 'DA_THU_DU'))
        self.assertFalse(GiuHang.objects.filter(don_hang=order2, trang_thai='DANG_GIU').exists())
        self.assertEqual(self.ton(), truoc)
        self.client.force_login(self.nv)
        html = self.client.get(NB01).content.decode()
        self.assertIn('Đã TT, thiếu hàng', html)
        self.assertIn('>Hủy + hoàn<', html)
        # Đã thu đủ nên NV giữ lại được khi có hàng (không bị A3): Sẵn sàng xuất kho, hetHanLuc rỗng.
        TonKho.objects.filter(bien_the=self.trang).update(ton_da_giu=0)
        self.nv_post(f'{NB01}/{order2.ma_don}/giu-lai')
        order2.refresh_from_db()
        self.assertEqual((order2.trang_thai, order2.han_giu_hang), ('SAN_SANG_XUAT', None))
        self.assertEqual(GiuHang.objects.filter(don_hang=order2, trang_thai='DANG_GIU', het_han_luc=None).count(), 2)

    def test_tc12_qua_ghi_thu_thu_cong_uc19(self):
        order, _ = self.don_het_han()
        ke_toan = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        kq = ThanhToanCtrl(ke_toan).ghiThu((DON, order.pk), Decimal(10820000), 'FT-TC12', phuongThuc='CHUYEN_KHOAN',
                                           ngayThu=timezone.localdate(), chungTu=pdf())
        self.assertFalse(kq['da_ghi'])
        order.refresh_from_db()
        self.assertEqual((order.trang_thai, order.trang_thai_tt), ('SAN_SANG_XUAT', 'DA_THU_DU'))
        self.assertEqual(GiuHang.objects.filter(don_hang=order, trang_thai='DANG_GIU', het_han_luc=None).count(), 2)

    def test_tc13_tc33_tien_ve_sau_huy_tien_cho_hoan_va_lap_de_nghi(self):
        order, _ = self.don_het_han()
        ma, _ = self.bat_dau_thanh_toan(order)  # Khách mở cổng khi đơn đang ngoại lệ.
        truoc = self.ton()
        response = self.nv_post(f'{NB01}/{order.ma_don}/huy', {'ly_do': 'Khách không liên lạc được'}, follow=True)
        self.assertContains(response, f'Đã hủy đơn {order.ma_don}.', count=1)
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'DA_HUY')
        self.assertEqual(LichSuTrangThaiDon.objects.filter(don_hang=order).latest('pk').ly_do,
                         'Hủy đơn ngoại lệ: Khách không liên lạc được')
        # TC13: kết quả cổng về sau khi hủy -> ghi THU một lần, đơn vẫn Đã hủy, vào Tiền chờ hoàn.
        self.assertEqual(self.gui_ket_qua(ma, 10820000).json()['trang_thai'], 'THANH_CONG')
        self.assertEqual(self.gui_ket_qua(ma, 10820000).json()['lap_lai'], True)
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'DA_HUY')
        self.assertFalse(GiuHang.objects.filter(don_hang=order, trang_thai='DANG_GIU').exists())
        self.assertEqual(self.ton(), truoc)
        self.assertEqual([r['don'].ma_don for r in DatHangCtrl.danhSachTienChoHoan()], [order.ma_don])
        # TC33: Kế toán ghi thêm khoản chuyển khoản cho đơn đã hủy (UC19 A4) -> ghi một lần, vẫn Đã hủy.
        ke_toan = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        self.client.force_login(ke_toan)
        self.assertContains(self.client.get('/noi-bo/tai-chinh/ghi-thu'), 'Đơn đã hủy (Tiền chờ hoàn)')
        ctrl = ThanhToanCtrl(ke_toan)
        for _ in range(2):
            kq = ctrl.ghiThu((DON, order.pk), Decimal(500000), 'FT-SAU-HUY', phuongThuc='CHUYEN_KHOAN',
                             ngayThu=timezone.localdate(), chungTu=pdf())
        self.assertTrue(kq['da_ghi'])  # Lần hai: UC19 A1.
        self.assertEqual(GiaoDichThanhToan.objects.filter(don_hang=order, loai='THU', trang_thai='THANH_CONG')
                         .count(), 2)
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'DA_HUY')
        self.assertFalse(GiuHang.objects.filter(don_hang=order, trang_thai='DANG_GIU').exists())
        self.assertFalse(LichSuTrangThaiDon.objects.filter(don_hang=order, trang_thai_moi='SAN_SANG_XUAT').exists())
        self.assertEqual(DatHangCtrl.tienChoHoan(order), Decimal(11320000))
        # Q2: NB-01 có danh sách Tiền chờ hoàn chỉ đọc; NV lập đề nghị trên chi tiết đơn.
        self.client.force_login(self.nv)
        self.assertContains(self.client.get(NB01), '11.320.000 đ')
        chi_tiet = self.client.get(f'{NB01}/{order.ma_don}')
        self.assertEqual(chi_tiet.context['cac_nguon'], ['THU_SAU_HUY'])  # UC08 A6: chưa thu gì lúc hủy.
        url = f'{NB01}/{order.ma_don}/lap-de-nghi-hoan'
        response = self.nv_post(url, {'so_tien': 11320001, 'nguon_phat_sinh': 'THU_SAU_HUY'})
        self.assertContains(response, 'không vượt phần chưa được đề nghị 11.320.000 đ')
        response = self.nv_post(url, {'so_tien': 1, 'nguon_phat_sinh': 'NGOAI_LE'})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(DeNghiHoanTien.objects.filter(don_hang=order).exists())
        self.nv_post(url, {'so_tien': 11320000, 'nguon_phat_sinh': 'THU_SAU_HUY'})
        de_nghi = DeNghiHoanTien.objects.get(don_hang=order)
        self.assertEqual((de_nghi.so_tien, de_nghi.trang_thai, de_nghi.nguoi_lap_id, de_nghi.nguon_phat_sinh),
                         (Decimal(11320000), 'CHO_DUYET', self.nv.pk, 'THU_SAU_HUY'))
        self.assertEqual(DatHangCtrl.danhSachTienChoHoan(), [])

    def test_a2_mua_chiu_no_qua_han_chi_huy_va_giu_phan_bo_hop_le(self):
        order = self.dat_don('MUA_CHIU')
        # Dàn dựng UC16 A1 (đã kiểm ở test_uc16): đơn mua chịu vào ngoại lệ thiếu hàng khi xuất, giữ hàng còn nguyên.
        DonHang.objects.filter(pk=order.pk).update(trang_thai='CHO_XU_LY_NGOAI_LE', ly_do_ngoai_le='THIEU_HANG_KHI_XUAT',
                                                   ngay_vao_ngoai_le=timezone.now())
        KhoanPhaiThu.objects.filter(don_hang__ma_don='DH-2610-0087').update(
            ngay_den_han=timezone.localdate() - timedelta(days=1))
        response = self.nv_post(f'{NB01}/{order.ma_don}/giu-lai')
        self.assertContains(response, 'Khách có nợ quá hạn: đơn mua chịu chỉ được hủy (UC12 A2).')
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'CHO_XU_LY_NGOAI_LE')
        # Không nợ quá hạn: giữ nguyên phân bổ Đang giữ hợp lệ, không tạo bản ghi mới; Sẵn sàng xuất kho.
        KhoanPhaiThu.objects.filter(don_hang__ma_don='DH-2610-0087').update(
            ngay_den_han=timezone.localdate() + timedelta(days=1))
        ids = set(GiuHang.objects.filter(don_hang=order).values_list('pk', flat=True))
        self.nv_post(f'{NB01}/{order.ma_don}/giu-lai')
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'SAN_SANG_XUAT')
        self.assertEqual(set(GiuHang.objects.filter(don_hang=order, trang_thai='DANG_GIU').values_list('pk', flat=True)),
                         ids)
        # Hủy đơn mua chịu ở ngoại lệ: giải phóng hàng và cam kết (Bảng 5.14). Dàn dựng lại UC16 A1 cho chính đơn.
        order2 = order
        DonHang.objects.filter(pk=order2.pk).update(trang_thai='CHO_XU_LY_NGOAI_LE', ly_do_ngoai_le='THIEU_HANG_KHI_XUAT',
                                                    ngay_vao_ngoai_le=timezone.now())
        cam_ket = self.b.khach_hang.tinhCamKet()
        self.nv_post(f'{NB01}/{order2.ma_don}/huy', {'ly_do': 'Khách hủy'})
        order2.refresh_from_db()
        self.assertEqual(order2.trang_thai, 'DA_HUY')
        self.assertEqual(self.b.khach_hang.tinhCamKet(), cam_ket - order2.tong_thanh_toan)
        self.assertEqual(set(GiuHang.objects.filter(don_hang=order2).values_list('trang_thai', flat=True)),
                         {'DA_GIAI_PHONG'})
        self.assertFalse(DatHangCtrl.danhSachTienChoHoan())  # Mua chịu chưa thu: không vào Tiền chờ hoàn.

    def test_br08_ngoai_le_khong_tu_huy_qua_72_gio_nhac_va_kho_bao_thieu(self):
        # Người soát chốt 08/12/2026: đơn mua chịu THIEU_HANG_KHI_XUAT không tự hủy; quá 72 giờ thì tác vụ nhắc NV và
        # quản trị viên (BR08 "phải được xử lý trong 72 giờ"), NB-01 hiện "Quá hạn xử lý".
        from m3_ban_hang.models import ChiTietDonHang
        from m4_kho_giao_hang.dieu_khien.kho import KhoCtrl
        order = self.dat_don('MUA_CHIU')
        dong = list(ChiTietDonHang.objects.filter(don_hang=order).select_related('bien_the').order_by('bien_the_id'))
        quet = {d.bien_the.sku: d.so_luong for d in dong}
        sku_thieu = dong[-1].bien_the.sku
        quet[sku_thieu] -= 6
        giu = {d.bien_the_id: d.so_luong for d in dong}
        # Dàn dựng UC16 A1 (đã kiểm ở test_uc16): dòng lịch sử đúng định dạng KhoCtrl ghi lúc vào ngoại lệ.
        DonHang.objects.filter(pk=order.pk).update(trang_thai='CHO_XU_LY_NGOAI_LE', ly_do_ngoai_le='THIEU_HANG_KHI_XUAT',
                                                   ngay_vao_ngoai_le=timezone.now() - timedelta(hours=73))
        LichSuTrangThaiDon.objects.create(don_hang=order, trang_thai_cu='DANG_CHUAN_BI',
                                          trang_thai_moi='CHO_XU_LY_NGOAI_LE', thoi_diem=timezone.now(),
                                          ly_do=KhoCtrl._lyDoThieuHang(dong, quet, giu))
        order.refresh_from_db()
        self.assertEqual(DatHangCtrl.skuKhoBaoThieu(order), {sku_thieu})
        with self.assertLogs('forme', 'WARNING') as nhat_ky, self.captureOnCommitCallbacks(execute=True):
            call_command('tac_vu_dinh_ky', '--viec', 'het_han_giu_hang', stdout=StringIO())
        self.assertIn(f'UC12 A5 nhac_nv_qtv ma_don={order.ma_don} ly_do=THIEU_HANG_KHI_XUAT', ' '.join(nhat_ky.output))
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'CHO_XU_LY_NGOAI_LE')
        self.client.force_login(self.nv)
        self.assertContains(self.client.get(NB01), 'Quá hạn xử lý')
        chi_tiet = self.client.get(f'{NB01}/{order.ma_don}')
        self.assertContains(chi_tiet, 'Quá hạn xử lý')
        self.assertContains(chi_tiet, 'Kho báo thiếu khi xuất – chờ kiểm kê', count=1)
        # Đơn trong hạn: không nhắc, không hiện "Quá hạn xử lý".
        DonHang.objects.filter(pk=order.pk).update(ngay_vao_ngoai_le=timezone.now())
        self.assertNotContains(self.client.get(NB01), 'Quá hạn xử lý')

    def test_quyen_nv_kho_ke_toan_403_va_ctrl(self):
        order, _ = self.don_het_han()
        for ten in ('kho', 'ketoan_mai', 'cuahangb'):
            with self.subTest(tai_khoan=ten):
                nd = NguoiDung.objects.get(ten_dang_nhap=ten)
                self.client.force_login(nd)
                self.assertEqual(self.client.get(NB01).status_code, 403)
                self.assertEqual(self.client.get(f'{NB01}/{order.ma_don}').status_code, 403)
                self.assertEqual(self.client.post(f'{NB01}/{order.ma_don}/giu-lai').status_code, 403)
                self.assertEqual(self.client.post(f'{NB01}/{order.ma_don}/huy', {'ly_do': 'x'}).status_code, 403)
                with self.assertRaises(PermissionDenied):
                    DatHangCtrl(nd).giuLaiHang(order.ma_don)
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'CHO_XU_LY_NGOAI_LE')
        self.client.force_login(self.nv)
        self.assertEqual(self.client.get(f'{NB01}/KHONG-CO').status_code, 404)
        self.assertEqual(self.client.get(f'{NB01}/{order.ma_don}/giu-lai').status_code, 405)
