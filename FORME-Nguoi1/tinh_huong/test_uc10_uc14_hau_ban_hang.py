"""Lát 5.1–5.4 (phần UC10, UC14): TC11, TC22, TC23, TC24, TC25, TC26, TC31, TC32.
UC17 phía kho, UC13 giao hàng đổi và UC21 được giả lập theo đúng cột các lát đó ghi (ho_tro_nguoi2)."""
import shutil
import tempfile
from datetime import timedelta
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.utils import timezone

from m1_tai_khoan.models import KhachHang, NhanVien
from m3_ban_hang.dieu_khien import LoiNghiepVu
from m3_ban_hang.models import DonHang, GiuHang
from m4_kho_giao_hang.models import PhieuNhap, PhieuXuat, TonKho, VanDon
from m5_tai_chinh_cong_no.models import ButToanGhiNhan, ChiPhi, KhoanPhaiThu
from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
from m6_hau_ban_hang.models import DeNghiHoanTien, YeuCauHuyTra
from .ho_tro_nguoi2 import (anh_png, bt, dat_don, ghi_thu_gia_lap, kho_kiem_nhan_gia_lap, lenh_nhan_tiep, nap_mau,
                            nguoi, tao_don_hoan_thanh)

THU_MUC_ANH = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=THU_MUC_ANH)
class HauBanHangTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        nap_mau()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(THU_MUC_ANH, ignore_errors=True)

    def setUp(self):
        self.b = nguoi('cuahangb')
        self.khach = KhachHang.objects.get(pk=self.b.pk)
        self.kh = HauBanHangCtrl(self.b)
        self.nv = HauBanHangCtrl(nguoi('banhang'))

    def gui(self, don, loai, dong=None, ly_do='Hàng không vừa'):
        cac_dong = [{'chi_tiet_id': don.ref_chi_tiet_don_hang_don_hang.get(bien_the=bt(sku)).pk, 'so_luong': str(sl),
                     'bien_the_doi_id': bt(doi).pk if doi else None} for sku, sl, doi in (dong or [])]
        yc, _ = self.kh.guiYeuCau(don.ma_don, loai, ly_do, cac_dong, [anh_png()] if loai != 'HUY' else [])
        return yc

    def lenh(self, yc, loai=None):
        qs = PhieuNhap.objects.filter(yeu_cau_huy_tra=yc, trang_thai='NHAP')
        return (qs.filter(loai=loai) if loai else qs).get()

    # ------------------------------------------------ 5.1 Hủy trước xuất
    def test_huy_chi_hien_khi_chua_ban_giao(self):
        don = DonHang.objects.get(ma_don='DH-2611-0142')
        self.assertEqual(HauBanHangCtrl.loaiHopLe(don), ['HUY'])
        self.assertEqual(HauBanHangCtrl.loaiHopLe(DonHang.objects.get(ma_don='DH-2610-0110')), ['TRA', 'DOI'])
        with self.assertRaises(LoiNghiepVu):
            self.gui(DonHang.objects.get(ma_don='DH-2610-0110'), 'HUY')

    def test_huy_chua_thu_hoan_tat_va_gui_lap_tra_ma_cu(self):
        don = DonHang.objects.get(ma_don='DH-2611-0142')  # mua chịu, cam kết 2.500.000
        yc = self.gui(don, 'HUY')
        yc2, gui_lap = self.kh.guiYeuCau(don.ma_don, 'HUY', 'gửi lại', [], [])
        self.assertEqual((yc2.pk, gui_lap), (yc.pk, True))  # UC10 A2
        self.nv.duyetYeuCau(yc.ma_yeu_cau)
        yc.refresh_from_db(); don.refresh_from_db()
        self.assertEqual((yc.trang_thai, don.trang_thai), ('HOAN_TAT', 'DA_HUY'))
        self.assertEqual(self.khach.tinhCamKet(), Decimal(0))  # giải phóng cam kết
        self.assertEqual(TonKho.objects.get(bien_the=bt('QUAN-K-BE-30')).ton_da_giu, 0)

    def test_tc11_huy_don_da_thu_6_trieu_lap_de_nghi(self):
        # TC11: "NV lập đề nghị hoàn 6 triệu; Kế toán khác người lập mới được duyệt."
        don = dat_don(self.b, {'AO-A-DEN-M': 50, 'AO-A-TRANG-M': 50}, 'TRA_TRUOC')
        ghi_thu_gia_lap(don, 6000000)
        yc = self.gui(don, 'HUY')
        self.nv.duyetYeuCau(yc.ma_yeu_cau)
        yc.refresh_from_db(); don.refresh_from_db()
        self.assertEqual((yc.trang_thai, don.trang_thai), ('CHO_HOAN_TIEN', 'DA_HUY'))
        dn = DeNghiHoanTien.objects.get(yeu_cau_huy_tra=yc)
        self.assertEqual((dn.so_tien, dn.nguon_phat_sinh, dn.nguoi_lap.ten_dang_nhap), (Decimal(6000000), 'HUY_DON', 'banhang'))
        with self.assertRaises(IntegrityError), transaction.atomic():  # CHECK tách nhiệm trong CSDL
            DeNghiHoanTien.objects.filter(pk=dn.pk).update(nguoi_duyet=dn.nguoi_lap)

    # ------------------------------------------------ 5.2 (phần UC14) Hủy sau xuất chưa bàn giao
    def test_huy_sau_xuat_tao_hoan_nhap_va_chi_huy_khi_kho_xu_ly_du(self):
        don = tao_don_hoan_thanh(self.khach, [('AO-A-DEN-M', 50, 120000, 70000)], hinh_thuc='TRA_TRUOC')
        DonHang.objects.filter(pk=don.pk).update(trang_thai='DA_XUAT', ngay_giao_thanh_cong=None)
        don.refresh_from_db()
        yc = self.gui(don, 'HUY')
        self.nv.duyetYeuCau(yc.ma_yeu_cau)
        pn = self.lenh(yc, 'HOAN_NHAP')
        self.assertEqual(pn.phieu_xuat_goc, PhieuXuat.objects.get(don_hang=don))
        kho_kiem_nhan_gia_lap(pn, {'AO-A-DEN-M': (30, 0, 0)})  # chưa đủ lượng xuất
        don.refresh_from_db()
        self.assertEqual(don.trang_thai, 'DA_XUAT')
        kho_kiem_nhan_gia_lap(lenh_nhan_tiep(pn), {'AO-A-DEN-M': (19, 1, 0)})
        don.refresh_from_db(); yc.refresh_from_db()
        self.assertEqual((don.trang_thai, yc.trang_thai), ('DA_HUY', 'CHO_HOAN_TIEN'))  # đã thu → đề nghị
        self.assertEqual(DeNghiHoanTien.objects.get(yeu_cau_huy_tra=yc).so_tien, don.tong_thanh_toan)

    # ------------------------------------------------ 5.3 Trả hàng
    def test_tc22_tra_10_ao_vi_du_xuyen_suot(self):
        # TC22: "Giảm tiền hàng 1.067.000 đ; đảo giá vốn 700.000 đ; không hoàn phí vận chuyển."
        don = DonHang.objects.get(ma_don='DH-2610-0110')
        so_du = KhoanPhaiThu.objects.get(don_hang=don).so_du
        yc = self.gui(don, 'TRA', [('AO-A-DEN-M', 10, None)])
        self.assertEqual(yc.trang_thai, 'CHO_DUYET')
        self.nv.duyetYeuCau(yc.ma_yeu_cau)
        kq = kho_kiem_nhan_gia_lap(self.lenh(yc), {'AO-A-DEN-M': (10, 0, 0)})
        bt_tra = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='TRA_HANG')
        self.assertEqual((bt_tra.hang_tra_lai, bt_tra.gia_von, bt_tra.doanh_thu, bt_tra.chiet_khau),
                         (Decimal(1067000), Decimal(-700000), Decimal(0), Decimal(0)))
        self.assertEqual(bt_tra.giam_cong_no, Decimal(1067000))
        self.assertEqual(KhoanPhaiThu.objects.get(don_hang=don).so_du, so_du - Decimal(1067000))
        self.assertEqual(kq['yeu_cau'].trang_thai, 'HOAN_TAT')
        self.assertEqual(DonHang.objects.get(pk=don.pk).trang_thai, 'HOAN_THANH')  # trả không đổi trạng thái đơn

    def test_tc23_tra_5_trieu_khi_no_con_2_trieu(self):
        # TC23: "Giảm nợ 2 triệu về 0; NV lập đề nghị hoàn 3 triệu."
        don = tao_don_hoan_thanh(self.khach, [('AO-A-DEN-M', 100, 100000, 70000)], so_du=2000000)
        yc = self.gui(don, 'TRA', [('AO-A-DEN-M', 50, None)])
        self.nv.duyetYeuCau(yc.ma_yeu_cau)
        kho_kiem_nhan_gia_lap(self.lenh(yc), {'AO-A-DEN-M': (50, 0, 0)})
        kpt = KhoanPhaiThu.objects.get(don_hang=don)
        self.assertEqual((kpt.so_du, kpt.trang_thai), (Decimal(0), 'TAT_TOAN'))
        dn = DeNghiHoanTien.objects.get(yeu_cau_huy_tra=yc)
        self.assertEqual((dn.so_tien, dn.nguon_phat_sinh), (Decimal(3000000), 'TRA_HANG'))
        self.assertEqual(YeuCauHuyTra.objects.get(pk=yc.pk).trang_thai, 'CHO_HOAN_TIEN')

    def test_tc31_nhan_hai_dot_4_va_6_chot_mot_lan(self):
        # TC31: "Đợt đầu chưa chốt tài chính. Sau đợt hai, TRA_HANG và nghĩa vụ trả = 1.000.000 đ một lần;
        # gọi chốt lại không tăng số tiền."
        don = tao_don_hoan_thanh(self.khach, [('AO-A-DEN-M', 60, 100000, 70000)], hinh_thuc='TRA_TRUOC')
        yc = self.gui(don, 'TRA', [('AO-A-DEN-M', 10, None)])
        self.nv.duyetYeuCau(yc.ma_yeu_cau)
        pn1 = self.lenh(yc)
        kho_kiem_nhan_gia_lap(pn1, {'AO-A-DEN-M': (4, 0, 0)})
        self.assertFalse(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc).exists())
        self.assertEqual(YeuCauHuyTra.objects.get(pk=yc.pk).trang_thai, 'CHO_NHAN_HANG')
        kho_kiem_nhan_gia_lap(lenh_nhan_tiep(pn1), {'AO-A-DEN-M': (6, 0, 0)})
        bt_tra = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='TRA_HANG')
        self.assertEqual(bt_tra.hang_tra_lai, Decimal(1000000))
        self.assertEqual(HauBanHangCtrl.nghiaVuHoan(yc), Decimal(1000000))
        self.nv.chotYeuCau(yc.ma_yeu_cau)
        self.assertEqual(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc).count(), 1)
        self.assertEqual(sum(d.so_tien for d in DeNghiHoanTien.objects.filter(yeu_cau_huy_tra=yc)), Decimal(1000000))

    def test_tc26_gui_ngay_7_duyet_ngay_9_van_hop_le(self):
        # TC26: "Yêu cầu vẫn hợp lệ vì hạn được xét tại thời điểm gửi."
        don = tao_don_hoan_thanh(self.khach, [('AO-A-DEN-M', 60, 100000, 70000)], giao_cach=timedelta(days=6, hours=23))
        yc = self.gui(don, 'TRA', [('AO-A-DEN-M', 5, None)])
        DonHang.objects.filter(pk=don.pk).update(ngay_giao_thanh_cong=timezone.now() - timedelta(days=9))
        YeuCauHuyTra.objects.filter(pk=yc.pk).update(created_at=timezone.now() - timedelta(days=2, hours=1))
        self.nv.duyetYeuCau(yc.ma_yeu_cau)
        self.assertEqual(YeuCauHuyTra.objects.get(pk=yc.pk).trang_thai, 'CHO_NHAN_HANG')
        with self.assertRaises(LoiNghiepVu):  # ngày 9 khách không gửi mới được (A1)
            self.gui(DonHang.objects.get(pk=don.pk), 'TRA', [('AO-A-DEN-M', 1, None)])

    def test_a2_toan_bo_khong_chap_nhan_tu_choi(self):
        don = tao_don_hoan_thanh(self.khach, [('AO-A-DEN-M', 60, 100000, 70000)])
        yc = self.gui(don, 'TRA', [('AO-A-DEN-M', 3, None)])
        self.nv.duyetYeuCau(yc.ma_yeu_cau)
        kho_kiem_nhan_gia_lap(self.lenh(yc), {'AO-A-DEN-M': (0, 0, 3)})
        self.assertEqual(YeuCauHuyTra.objects.get(pk=yc.pk).trang_thai, 'TU_CHOI')
        self.assertFalse(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc).exists())

    def test_a5_dong_phan_thieu_sau_7_ngay(self):
        don = tao_don_hoan_thanh(self.khach, [('AO-A-DEN-M', 60, 100000, 70000)], hinh_thuc='TRA_TRUOC')
        yc = self.gui(don, 'TRA', [('AO-A-DEN-M', 10, None)])
        self.nv.duyetYeuCau(yc.ma_yeu_cau)
        pn = self.lenh(yc)
        kho_kiem_nhan_gia_lap(pn, {'AO-A-DEN-M': (4, 0, 0)})
        with self.assertRaises(LoiNghiepVu):
            self.nv.dongPhanThieu(yc.ma_yeu_cau)
        PhieuNhap.objects.filter(pk=pn.pk).update(ngay_xac_nhan=timezone.now() - timedelta(days=8))
        self.nv.dongPhanThieu(yc.ma_yeu_cau)
        self.assertEqual(ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='TRA_HANG').hang_tra_lai, Decimal(400000))

    # ------------------------------------------------ 5.4 Đổi hàng (Bảng 5.12: vốn gốc 70, vốn mới 75, giá 100 – nghìn đồng)
    def _don_doi(self, hinh_thuc='TRA_TRUOC'):
        TonKho.objects.filter(bien_the=bt('AO-A-DEN-L')).update(gia_von_binh_quan=Decimal(75000))
        don = tao_don_hoan_thanh(self.khach, [('AO-A-DEN-M', 50, 100000, 70000)], hinh_thuc=hinh_thuc)
        yc = self.gui(don, 'DOI', [('AO-A-DEN-M', 1, 'AO-A-DEN-L')])
        giu_truoc = TonKho.objects.get(bien_the=bt('AO-A-DEN-L')).ton_da_giu
        self.nv.duyetYeuCau(yc.ma_yeu_cau)
        self.assertEqual(TonKho.objects.get(bien_the=bt('AO-A-DEN-L')).ton_da_giu, giu_truoc + 1)  # giữ hàng thay thế
        self.assertIsNone(GiuHang.objects.get(yeu_cau_huy_tra=yc, trang_thai='DANG_GIU').het_han_luc)
        return don, yc

    def test_tc24_doi_ao_loi_sx(self):
        # TC24: "DOI_HANG +5; chi phí hỏng 70; tổng 145 theo Bảng 5.12."
        don, yc = self._don_doi()
        ton_truoc = TonKho.objects.get(bien_the=bt('AO-A-DEN-L')).ton_thuc_te
        kho_kiem_nhan_gia_lap(self.lenh(yc), {'AO-A-DEN-M': (0, 1, 0)})
        doi = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG')
        self.assertEqual(doi.gia_von, Decimal(5000))
        hong = ChiPhi.objects.get(yeu_cau_huy_tra=yc, loai_chi_phi='HANG_HONG').so_tien
        self.assertEqual(hong, Decimal(70000))
        ban = ButToanGhiNhan.objects.get(don_hang=don, loai='BAN_HANG').gia_von / 50  # giá vốn 1 áo khi bán
        self.assertEqual(ban + doi.gia_von + hong, Decimal(145000))
        self.assertEqual(TonKho.objects.get(bien_the=bt('AO-A-DEN-L')).ton_thuc_te, ton_truoc - 1)
        px = PhieuXuat.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG')
        self.assertEqual(px.tong_gia_von, Decimal(75000))
        self.assertEqual(VanDon.objects.get(yeu_cau_huy_tra=yc).trang_thai, 'DA_TAO')
        self.assertEqual(YeuCauHuyTra.objects.get(pk=yc.pk).trang_thai, 'DANG_GIAO_DOI')

    def test_tc32_giao_doi_thanh_cong_khong_ghi_tra_hang(self):
        # TC32 (nhánh thành công): "Thành công không ghi TRA_HANG."
        don, yc = self._don_doi()
        kho_kiem_nhan_gia_lap(self.lenh(yc), {'AO-A-DEN-M': (1, 0, 0)})
        HauBanHangCtrl().ketQuaGiaoDoi(yc.pk, thanh_cong=True)
        self.assertEqual(YeuCauHuyTra.objects.get(pk=yc.pk).trang_thai, 'HOAN_TAT')
        self.assertFalse(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='TRA_HANG').exists())

    def test_tc25_tc32_giao_doi_that_bai_thu_hoi(self):
        # TC25: "Áo mới nhập lại theo phiếu xuất đổi; TRA_HANG đảo giá vốn 75; giảm nợ hoặc lập đề nghị hoàn."
        # TC32 (nhánh thất bại): chưa thu hồi giữ Đang giao hàng đổi; xử lý đủ hàng mới chốt TRA_HANG.
        don, yc = self._don_doi()
        kho_kiem_nhan_gia_lap(self.lenh(yc), {'AO-A-DEN-M': (1, 0, 0)})
        HauBanHangCtrl().ketQuaGiaoDoi(yc.pk, thanh_cong=False)
        self.assertEqual(YeuCauHuyTra.objects.get(pk=yc.pk).trang_thai, 'DANG_GIAO_DOI')
        self.assertFalse(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='TRA_HANG').exists())
        pn = self.lenh(yc, 'HOAN_NHAP')
        self.assertEqual(pn.phieu_xuat_goc.loai, 'DOI_HANG')
        kho_kiem_nhan_gia_lap(pn, {'AO-A-DEN-L': (1, 0, 0)})
        tra = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='TRA_HANG')
        self.assertEqual((tra.hang_tra_lai, tra.gia_von), (Decimal(100000), Decimal(-75000)))
        dn = DeNghiHoanTien.objects.get(yeu_cau_huy_tra=yc)  # đơn trả trước → hoàn toàn bộ giá trị lượng đổi
        self.assertEqual(dn.so_tien, Decimal(100000))
        self.assertEqual(YeuCauHuyTra.objects.get(pk=yc.pk).trang_thai, 'CHO_HOAN_TIEN')

    def test_a3_doi_thieu_ton_chuyen_sang_tra(self):
        TonKho.objects.filter(bien_the=bt('AO-A-DEN-L')).update(ton_da_giu=380)  # hết khả dụng
        don = tao_don_hoan_thanh(self.khach, [('AO-A-DEN-M', 50, 100000, 70000)])
        yc = self.gui(don, 'DOI', [('AO-A-DEN-M', 2, 'AO-A-DEN-L')])
        with self.assertRaises(LoiNghiepVu):
            self.nv.duyetYeuCau(yc.ma_yeu_cau)
        self.nv.chuyenSangTra(yc.ma_yeu_cau)
        yc.refresh_from_db()
        self.assertEqual((yc.loai, yc.trang_thai), ('TRA', 'CHO_DUYET'))
        self.nv.duyetYeuCau(yc.ma_yeu_cau)
        self.assertEqual(YeuCauHuyTra.objects.get(pk=yc.pk).trang_thai, 'CHO_NHAN_HANG')

    def test_http_kh05_gui_va_nb01_duyet(self):
        don = DonHang.objects.get(ma_don='DH-2611-0142')
        self.client.force_login(self.b)
        response = self.client.post(f'/don-hang/{don.ma_don}/yeu-cau', {'loai': 'HUY', 'ly_do': 'Đặt nhầm'})
        self.assertRedirects(response, f'/don-hang/{don.ma_don}')
        yc = YeuCauHuyTra.objects.get(don_hang=don)
        self.client.force_login(nguoi('banhang'))
        self.assertContains(self.client.get('/noi-bo/ban-hang/yeu-cau'), yc.ma_yeu_cau)
        response = self.client.post(f'/noi-bo/ban-hang/yeu-cau/{yc.ma_yeu_cau}/duyet')
        self.assertRedirects(response, f'/noi-bo/ban-hang/yeu-cau/{yc.ma_yeu_cau}')
        self.assertEqual(YeuCauHuyTra.objects.get(pk=yc.pk).trang_thai, 'HOAN_TAT')
        self.assertEqual(self.client.get(f'/noi-bo/ban-hang/yeu-cau/{yc.ma_yeu_cau}/duyet').status_code, 405)
