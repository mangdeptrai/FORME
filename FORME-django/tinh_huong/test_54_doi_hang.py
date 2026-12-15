"""Lát 5.4 – Đổi hàng (UC10, UC14 b6, b7, A2–A5; UC17; BR16; Hình 3.19; Bảng 5.12). Bảng PL.1:
TC24: Đổi hàng, áo cũ bị lỗi sản xuất -> DOI_HANG +5; chi phí hỏng 70; tổng 145 theo Bảng 5.12.
TC25: Giao hàng đổi thất bại, khách không nhận -> Áo mới nhập lại theo phiếu xuất đổi; TRA_HANG đảo giá vốn 75; giảm nợ
      hoặc lập đề nghị hoàn.
TC32: Giao hàng đổi thành công hoặc thất bại rồi thu hồi -> Thành công không ghi TRA_HANG. Thất bại chưa thu hồi giữ Đang
      giao hàng đổi; xử lý đủ hàng mới chốt TRA_HANG và nghĩa vụ hoàn nếu có.
Bảng 5.12 (một áo, giá vốn gốc 70, giá vốn áo mới 75, giá bán 100), đơn vị nghìn đồng:
  1. Đổi, áo cũ Đạt: DOI_HANG +5; áo cũ nhập lại 70, áo mới xuất 75; 70 + 5 = 75.
  2. Đổi, áo cũ Lỗi SX: DOI_HANG +5; chi phí hàng hỏng 70; 70 + 5 + 70 = 145.
  3. Đổi (Đạt) rồi giao đổi thất bại: thêm TRA_HANG hang_tra_lai 100, gia_von −75; 70 + 5 − 75 = 0; doanh thu thuần 0.
  4. Đổi (Lỗi SX) rồi giao đổi thất bại: giá vốn 0; chi phí hỏng 70 giữ nguyên.
Dàn dựng: đơn mẫu 50 Đen/M + 50 Trắng/M; dòng Đen/M đơn giá 100.000 đ, chiết khấu 0%; giá vốn gốc 70.000 đ (phiếu xuất);
hàng thay thế Đen/L có giá vốn bình quân 75.000 đ.
"""
import os
import secrets
import shutil
import tempfile
from datetime import timedelta
from decimal import Decimal
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.db.models import Sum
from django.test import TestCase, override_settings
from django.utils import timezone

from m1_tai_khoan.models import KhachHang, NguoiDung
from m2_san_pham_gia_si.models import BienThe
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl
from m3_ban_hang.models import ChiTietDonHang, DonHang, GiuHang
from m4_kho_giao_hang.dieu_khien import GiaoHangCtrl, KhoCtrl, LoiGiaoHang
from m4_kho_giao_hang.models import ChiTietPhieuXuat, PhieuNhap, PhieuXuat, TonKho, VanDon
from m5_tai_chinh_cong_no.models import ButToanGhiNhan, ChiPhi, GiaoDichThanhToan, KhoanPhaiThu
from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl, LoiHauBanHang
from m6_hau_ban_hang.models import ChiTietYeuCau, DeNghiHoanTien, YeuCauHuyTra
from tich_hop.van_chuyen import VanChuyenAdapter
from .test_uc19_ghi_thu import pdf, png

NHAN = '/noi-bo/kho/nhan-hang'
YC = '/noi-bo/ban-hang/yeu-cau'
HOAN = '/noi-bo/tai-chinh/hoan-tien'
WEBHOOK = '/tich-hop/van-chuyen/webhook'


class DoiHang54Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        cache.clear()
        self.kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.nv = NguoiDung.objects.get(ten_dang_nhap='banhang')
        self.mai = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        self.b = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.den = BienThe.objects.get(sku='AO-A-DEN-M')
        self.trang = BienThe.objects.get(sku='AO-A-TRANG-M')
        self.den_l = BienThe.objects.get(sku='AO-A-DEN-L')
        for ten in ('THU_MUC_CHUNG_TU', 'THU_MUC_ANH_BANG_CHUNG'):
            thu_muc = Path(tempfile.mkdtemp()) / ten.lower()
            self.addCleanup(shutil.rmtree, thu_muc.parent, ignore_errors=True)
            cai_dat = override_settings(**{ten: thu_muc})
            cai_dat.enable()
            self.addCleanup(cai_dat.disable)

    # ------------------------------------------------------------------ dàn dựng
    def don_hoan_thanh(self, hinh_thuc):
        # Dàn dựng UC07, UC08, UC16, UC13 như test_53; dòng Đen/M 100.000 đ, chiết khấu 0%; Đen/L giá vốn 75.000 đ.
        BanHangCtrl(self.b).themGioHang(self.den.san_pham_id, {self.den.pk: 50, self.trang.pk: 50})
        dat = DatHangCtrl(self.b)
        draft = dat.lapDonNhap(self.b.pk, KhachHang.objects.get(pk=self.b.pk).layThongTinNhanHang(), hinh_thuc)
        with self.captureOnCommitCallbacks(execute=True):
            order = dat.xacNhanDat(draft)
        if hinh_thuc == 'TRA_TRUOC':
            GiaoDichThanhToan.tao({'don_hang': order}, order.tong_thanh_toan, 'THANH_CONG',
                                  ma_tham_chieu=f'FT-54-{order.pk}', phuong_thuc='CHUYEN_KHOAN')
            DonHang.objects.filter(pk=order.pk).update(trang_thai='SAN_SANG_XUAT', trang_thai_tt='DA_THU_DU',
                                                       han_giu_hang=None)
            GiuHang.objects.filter(don_hang=order).update(het_han_luc=None)
        kho = KhoCtrl(self.kho)
        kho.batDauChuanBi(order.pk)
        kho.xacNhanXuat(order.pk, [{'sku': self.den.sku, 'so_luong': 50}, {'sku': self.trang.sku, 'so_luong': 50}])
        gh = GiaoHangCtrl(self.nv)
        ma_vd = f'VD-54-{order.pk}'
        gh.taoVanDonThuCong(order.pk, ma_vd)
        gh.banGiao(order.pk)
        self.webhook(ma_vd, 'THANH_CONG')
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'HOAN_THANH')
        ChiTietDonHang.objects.filter(don_hang=order, bien_the=self.den).update(don_gia_si=100000)
        DonHang.objects.filter(pk=order.pk).update(ty_le_chiet_khau=0)
        TonKho.objects.filter(bien_the=self.den_l).update(gia_von_binh_quan=Decimal(75000), ton_thuc_te=100,
                                                         ton_da_giu=0)
        order.refresh_from_db()
        return order

    def webhook(self, ma, trang_thai):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(WEBHOOK, {'ma_van_don': ma, 'trang_thai': trang_thai,
                                              'chu_ky': VanChuyenAdapter.kyDuLieu(ma, trang_thai)})

    def dong(self, order, bt):
        return ChiTietDonHang.objects.get(don_hang=order, bien_the=bt)

    def gui_doi(self, order, cac, ly_do='Khách muốn đổi cỡ'):
        # cac: {bien_the_goc: (so_luong, bien_the_moi)}.
        self.client.force_login(self.b)
        du_lieu = {'loai': 'DOI', 'ly_do': ly_do, 'anh': [png('d1.png')]}
        for bt, (sl, moi) in cac.items():
            ma = self.dong(order, bt).pk
            du_lieu.update({f'so_luong_{ma}': sl, f'bien_the_doi_{ma}': moi.pk})
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(f'/don-hang/{order.ma_don}/yeu-cau', du_lieu, follow=True)

    def duyet(self, yc, duyet=None):
        self.client.force_login(self.nv)
        du_lieu = {f'duyet_{ChiTietYeuCau.objects.get(yeu_cau_huy_tra=yc, chi_tiet_don_hang__bien_the=bt).pk}': sl
                   for bt, sl in (duyet or {}).items()}
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(f'{YC}/{yc.ma_yeu_cau}/duyet', du_lieu, follow=True)
        yc.refresh_from_db()
        return response

    def phan_loai(self, ma_phieu, cac, bien_ban=None):
        self.client.force_login(self.kho)
        du_lieu = {}
        for bt, so in cac.items():
            du_lieu.update({f'dat_{bt.pk}': so[0], f'loi_{bt.pk}': so[1]})
            if len(so) > 2:
                du_lieu[f'khong_{bt.pk}'] = so[2]
        if bien_ban is not None:
            du_lieu['bien_ban'] = bien_ban
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(f'{NHAN}/{ma_phieu}', du_lieu, follow=True)

    def lenh_nhan(self, yc, loai='HANG_TRA'):
        return PhieuNhap.objects.get(yeu_cau_huy_tra=yc, loai=loai, trang_thai='NHAP')

    def giao_doi(self, yc, ket_qua):
        # NV bán hàng lập vận đơn đổi (nhập mã thủ công như UC13 A1), bàn giao; đơn vị vận chuyển báo kết quả.
        self.client.force_login(self.nv)
        ma = f'VD-DOI-{yc.pk}'
        self.client.post(f'{YC}/{yc.ma_yeu_cau}/van-don-doi', {'ma_van_don': ma})
        response = self.client.post(f'{YC}/{yc.ma_yeu_cau}/ban-giao-doi', follow=True)
        self.assertContains(response, f'Đã bàn giao hàng đổi, vận đơn {ma}.')
        response = self.webhook(ma, ket_qua)
        self.assertEqual(response.status_code, 200, response.content)
        yc.refresh_from_db()
        return VanDon.objects.get(ma_van_don=ma)

    def ton(self, bt):
        return TonKho.objects.get(bien_the=bt)

    def doi_mot_ao(self, hinh_thuc, loai_hang):
        # Khách đổi 1 áo Đen/M sang Đen/L; kho phân loại áo cũ Đạt (1, 0, 0) hoặc Lỗi SX (0, 1, 0).
        order = self.don_hoan_thanh(hinh_thuc)
        self.gui_doi(order, {self.den: (1, self.den_l)})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        self.duyet(yc)
        self.phan_loai(self.lenh_nhan(yc).ma_phieu, {self.den: loai_hang + (0,)})
        yc.refresh_from_db()
        return order, yc

    # ------------------------------------------------------------------ Bảng 5.12
    def test_bang_512_dong_1_doi_ao_cu_dat_giao_thanh_cong_tc32(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        den_truoc, den_l_truoc = self.ton(self.den), self.ton(self.den_l)
        response = self.gui_doi(order, {self.den: (1, self.den_l)})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        self.assertContains(response, f'Đã gửi yêu cầu đổi {yc.ma_yeu_cau}, chờ nhân viên bán hàng duyệt.')
        self.assertEqual((yc.loai, yc.trang_thai), ('DOI', 'CHO_DUYET'))
        self.assertEqual(ChiTietYeuCau.objects.get(yeu_cau_huy_tra=yc).bien_the_doi_id, self.den_l.pk)
        # UC14 b6: duyệt -> giữ hàng thay thế (GiuHang gắn yêu cầu, không hạn), lệnh nhận HANG_TRA.
        response = self.duyet(yc)
        self.assertContains(response, f'Đã duyệt yêu cầu {yc.ma_yeu_cau}: đã giữ hàng thay thế và tạo lệnh nhận hàng '
                                      f'đổi cho kho.')
        giu = GiuHang.objects.get(yeu_cau_huy_tra=yc)
        self.assertEqual((giu.bien_the_id, giu.so_luong, giu.trang_thai, giu.het_han_luc, giu.don_hang_id),
                         (self.den_l.pk, 1, 'DANG_GIU', None, None))
        self.assertEqual(self.ton(self.den_l).ton_da_giu, den_l_truoc.ton_da_giu + 1)
        self.assertEqual(yc.trang_thai, 'CHO_NHAN_HANG')
        self.phan_loai(self.lenh_nhan(yc).ma_phieu, {self.den: (1, 0, 0)})
        yc.refresh_from_db()
        # Chốt đổi: phiếu xuất đổi theo giá vốn bình quân hiện tại 75.000; DOI_HANG +5.000; Đang giao hàng đổi.
        self.assertEqual(yc.trang_thai, 'DANG_GIAO_DOI')
        px = PhieuXuat.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG')
        dong_px = ChiTietPhieuXuat.objects.get(phieu_xuat=px)
        self.assertEqual((px.don_hang_id, px.trang_thai, px.tong_gia_von, dong_px.bien_the_id, dong_px.so_luong,
                          dong_px.gia_von_don_vi), (order.pk, 'DA_XAC_NHAN', Decimal(75000), self.den_l.pk, 1,
                                                   Decimal(75000)))
        bt = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG')
        self.assertEqual((bt.doanh_thu, bt.chiet_khau, bt.hang_tra_lai, bt.gia_von, bt.giam_cong_no),
                         (0, 0, 0, Decimal(5000), 0))
        # Tồn: áo cũ nhập lại theo giá vốn gốc 70.000; áo mới xuất (giữ chuyển Đã xuất).
        self.assertEqual(self.ton(self.den).ton_thuc_te, den_truoc.ton_thuc_te + 1)
        self.assertEqual((self.ton(self.den_l).ton_thuc_te, self.ton(self.den_l).ton_da_giu),
                         (den_l_truoc.ton_thuc_te - 1, den_l_truoc.ton_da_giu))
        self.assertEqual(GiuHang.objects.get(pk=giu.pk).trang_thai, 'DA_XUAT')
        # Bảng 5.12 dòng 1: 70 + 5 = 75 (giá vốn áo khách đang giữ).
        self.assertEqual(Decimal(70000) + bt.gia_von, Decimal(75000))
        self.assertFalse(ChiPhi.objects.filter(yeu_cau_huy_tra=yc).exists())
        # NB-01: yêu cầu Đang giao hàng đổi chưa có vận đơn -> nhãn "Chưa lập vận đơn đổi" (người soát chốt 5.4 câu 1).
        self.client.force_login(self.nv)
        self.assertContains(self.client.get(YC), 'Chưa lập vận đơn đổi', count=1)
        # TC32: giao đổi thành công -> Hoàn tất, không ghi TRA_HANG, công nợ không đổi.
        khoan_truoc = KhoanPhaiThu.objects.get(don_hang=order).so_du
        van_don = self.giao_doi(yc, 'THANH_CONG')
        self.assertEqual((van_don.trang_thai, van_don.don_hang_id, van_don.yeu_cau_huy_tra_id),
                         ('THANH_CONG', None, yc.pk))
        self.client.force_login(self.nv)
        self.assertNotContains(self.client.get(YC), 'Chưa lập vận đơn đổi')
        self.assertEqual(yc.trang_thai, 'HOAN_TAT')
        self.assertFalse(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='TRA_HANG').exists())
        self.assertEqual(KhoanPhaiThu.objects.get(don_hang=order).so_du, khoan_truoc)
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'HOAN_THANH')
        # Sự kiện lặp không ghi lần hai.
        self.assertEqual(self.webhook(van_don.ma_van_don, 'THANH_CONG').json()['lap_lai'], True)
        # Chốt lặp không tạo DOI_HANG, phiếu xuất đổi lần hai.
        with self.captureOnCommitCallbacks(execute=True):
            self.assertTrue(HauBanHangCtrl.chotDoiHang(order, yc, self.nv)['lap_lai'])
        self.assertEqual(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc).count(), 1)
        self.assertEqual(PhieuXuat.objects.filter(yeu_cau_huy_tra=yc).count(), 1)

    def test_bang_512_dong_2_tc24_ao_cu_loi_sx_tong_145(self):
        order, yc = self.doi_mot_ao('MUA_CHIU', (0, 1))
        self.assertEqual(yc.trang_thai, 'DANG_GIAO_DOI')
        bt = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG')
        hong = ChiPhi.objects.get(yeu_cau_huy_tra=yc, loai_chi_phi='HANG_HONG')
        # TC24: DOI_HANG +5; chi phí hỏng 70; 70 + 5 + 70 = 145 = 75 (áo mới) + 70 (áo hỏng).
        self.assertEqual((bt.gia_von, hong.so_tien), (Decimal(5000), Decimal(70000)))
        self.assertEqual(Decimal(70000) + bt.gia_von + hong.so_tien, Decimal(145000))
        self.assertEqual(PhieuXuat.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG').tong_gia_von, Decimal(75000))

    def test_bang_512_dong_3_tc25_tc32_giao_doi_that_bai_tra_truoc_tu_lap_de_nghi(self):
        order, yc = self.doi_mot_ao('TRA_TRUOC', (1, 0))
        den_l_sau_doi = self.ton(self.den_l).ton_thuc_te
        # TC32: giao đổi thất bại, khách không nhận -> lệnh HOAN_NHAP theo phiếu xuất đổi; giữ Đang giao hàng đổi.
        van_don = self.giao_doi(yc, 'HOAN_HANG')
        self.assertEqual((van_don.trang_thai, yc.trang_thai), ('HOAN_HANG', 'DANG_GIAO_DOI'))
        px = PhieuXuat.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG')
        lenh = self.lenh_nhan(yc, 'HOAN_NHAP')
        self.assertEqual((lenh.phieu_xuat_goc_id, lenh.nhan_vien_id), (px.pk, px.nhan_vien_id))
        self.assertFalse(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='TRA_HANG').exists())
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'HOAN_THANH')
        # NB-02: hàng hoàn chỉ Đạt/Lỗi, theo giá vốn phiếu xuất đổi 75.000.
        self.client.force_login(self.kho)
        page = self.client.get(f'{NHAN}/{lenh.ma_phieu}')
        self.assertEqual([(r['dong_xuat'].bien_the_id, r['con_lai']) for r in page.context['cac_dong']],
                         [(self.den_l.pk, 1)])
        self.assertNotContains(page, f'name="khong_{self.den_l.pk}"')
        self.phan_loai(lenh.ma_phieu, {self.den_l: (1, 0)})
        yc.refresh_from_db()
        # Bảng 5.12 dòng 3: TRA_HANG hang_tra_lai 100, gia_von −75; 70 + 5 − 75 = 0; doanh thu thuần 0.
        tra = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='TRA_HANG')
        doi = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG')
        self.assertEqual((tra.doanh_thu, tra.chiet_khau, tra.hang_tra_lai, tra.gia_von, tra.giam_cong_no),
                         (0, 0, Decimal(100000), Decimal(-75000), 0))
        self.assertEqual(Decimal(70000) + doi.gia_von + tra.gia_von, 0)
        self.assertEqual(Decimal(100000) - tra.hang_tra_lai, 0)
        self.assertEqual(self.ton(self.den_l).ton_thuc_te, den_l_sau_doi + 1)  # Áo mới nhập lại theo phiếu xuất đổi.
        self.assertEqual(self.ton(self.den_l).gia_von_binh_quan, Decimal(75000))
        # TC25: đơn trả trước -> tự lập đề nghị hoàn 100.000 (nguoi_lap = NV đã duyệt), Chờ hoàn tiền.
        d = DeNghiHoanTien.objects.get(yeu_cau_huy_tra=yc)
        self.assertEqual((d.nguon_phat_sinh, d.so_tien, d.trang_thai, d.nguoi_lap_id),
                         ('DOI_HANG', Decimal(100000), 'CHO_DUYET', self.nv.pk))
        self.assertEqual((yc.trang_thai, HauBanHangCtrl.nghiaVuHoan(yc)), ('CHO_HOAN_TIEN', Decimal(100000)))
        # Thu hồi lặp không ghi lần hai.
        with self.captureOnCommitCallbacks(execute=True):
            self.assertTrue(HauBanHangCtrl.chotThuHoiDoi(order, yc, self.kho)['lap_lai'])
        self.assertEqual(DeNghiHoanTien.objects.filter(yeu_cau_huy_tra=yc).count(), 1)
        # Kế toán duyệt, thực hiện -> Hoàn tất (UC14 b7).
        self.client.force_login(self.mai)
        self.client.post(f'{HOAN}/{d.pk}/duyet')
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(f'{HOAN}/{d.pk}/thuc-hien', {'ma_tham_chieu': 'HT-TC25', 'chung_tu': pdf()})
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'HOAN_TAT')

    def test_bang_512_dong_4_tc25_loi_sx_that_bai_mua_chiu_giam_no(self):
        order, yc = self.doi_mot_ao('MUA_CHIU', (0, 1))
        khoan_truoc = KhoanPhaiThu.objects.get(don_hang=order).so_du
        # Hẹn lại: giao lại trên cùng vận đơn, yêu cầu vẫn Đang giao hàng đổi (A4).
        van_don = self.giao_doi(yc, 'GIAO_LAI')
        self.assertEqual((van_don.trang_thai, yc.trang_thai), ('GIAO_LAI', 'DANG_GIAO_DOI'))
        self.webhook(van_don.ma_van_don, 'HOAN_HANG')
        yc.refresh_from_db()
        self.assertEqual(VanDon.objects.filter(yeu_cau_huy_tra=yc).count(), 1)
        self.phan_loai(self.lenh_nhan(yc, 'HOAN_NHAP').ma_phieu, {self.den_l: (1, 0)})
        yc.refresh_from_db()
        tra = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='TRA_HANG')
        doi = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG')
        # Bảng 5.12 dòng 4: giá vốn 0; chi phí hỏng 70 giữ nguyên (một dòng, của phiếu nhận hàng cũ).
        self.assertEqual(Decimal(70000) + doi.gia_von + tra.gia_von, 0)
        self.assertEqual(ChiPhi.objects.filter(yeu_cau_huy_tra=yc, loai_chi_phi='HANG_HONG')
                         .aggregate(t=Sum('so_tien'))['t'], Decimal(70000))
        # TC25: mua chịu -> giảm nợ 100.000, không có nghĩa vụ hoàn -> Hoàn tất.
        self.assertEqual((tra.hang_tra_lai, tra.giam_cong_no), (Decimal(100000), Decimal(100000)))
        self.assertEqual(KhoanPhaiThu.objects.get(don_hang=order).so_du, khoan_truoc - Decimal(100000))
        self.assertEqual(yc.trang_thai, 'HOAN_TAT')
        self.assertFalse(DeNghiHoanTien.objects.filter(yeu_cau_huy_tra=yc).exists())

    # ------------------------------------------------------------------ A2, A3, A5, duyệt một phần, BR16
    def test_a3_thieu_ton_hang_thay_the_khach_dong_y_chuyen_sang_tra(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        TonKho.objects.filter(bien_the=self.den_l).update(ton_thuc_te=2, ton_da_giu=0)
        self.gui_doi(order, {self.den: (3, self.den_l)})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        response = self.duyet(yc)
        self.assertContains(response, 'Biến thể mới AO-A-DEN-L không đủ tồn để giữ (khả dụng 2, cần 3): đề nghị khách '
                                      'chuyển sang trả hàng (UC14 A3).')
        self.assertEqual(yc.trang_thai, 'CHO_DUYET')
        self.assertFalse(GiuHang.objects.filter(yeu_cau_huy_tra=yc).exists())
        self.assertFalse(PhieuNhap.objects.filter(yeu_cau_huy_tra=yc).exists())
        self.assertContains(response, f'action="{YC}/{yc.ma_yeu_cau}/chuyen-sang-tra"')
        # Khách đồng ý (NV ghi nhận): đổi loại của chính yêu cầu, xử lý như bước 5.
        with self.assertLogs('forme', 'INFO') as nhat_ky:
            with self.captureOnCommitCallbacks(execute=True):
                response = self.client.post(f'{YC}/{yc.ma_yeu_cau}/chuyen-sang-tra', follow=True)
        self.assertContains(response, 'Khách đồng ý chuyển sang trả')
        self.assertTrue(any('UC14 A3 chuyen_sang_tra' in d and 'loai_cu=DOI' in d and f'nguoi={self.nv.pk}' in d
                            for d in nhat_ky.output))
        yc.refresh_from_db()
        self.assertEqual((yc.loai, yc.trang_thai, yc.nguoi_xu_ly_id), ('TRA', 'CHO_NHAN_HANG', self.nv.pk))
        self.assertEqual(YeuCauHuyTra.objects.filter(don_hang=order).count(), 1)
        self.phan_loai(self.lenh_nhan(yc).ma_phieu, {self.den: (3, 0, 0)})
        yc.refresh_from_db()
        tra = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='TRA_HANG')
        self.assertEqual((tra.hang_tra_lai, tra.gia_von, yc.trang_thai), (Decimal(300000), Decimal(-210000), 'HOAN_TAT'))
        self.assertFalse(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='DOI_HANG').exists())

    def test_a3_chuyen_sang_tra_khi_cho_nhan_hang_giai_phong_hang_giu(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        self.gui_doi(order, {self.den: (2, self.den_l)})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        self.duyet(yc)
        self.assertEqual(self.ton(self.den_l).ton_da_giu, 2)
        with self.captureOnCommitCallbacks(execute=True):
            HauBanHangCtrl(self.nv).chuyenSangTra(yc.ma_yeu_cau)
        yc.refresh_from_db()
        self.assertEqual((yc.loai, yc.trang_thai), ('TRA', 'CHO_NHAN_HANG'))
        self.assertEqual(self.ton(self.den_l).ton_da_giu, 0)
        self.assertEqual(GiuHang.objects.get(yeu_cau_huy_tra=yc).trang_thai, 'DA_GIAI_PHONG')
        self.phan_loai(self.lenh_nhan(yc).ma_phieu, {self.den: (2, 0, 0)})
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'HOAN_TAT')
        self.assertTrue(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='TRA_HANG').exists())
        with self.assertRaisesMessage(LoiHauBanHang, 'Chỉ chuyển sang trả cho yêu cầu đổi'):
            HauBanHangCtrl(self.nv).chuyenSangTra(yc.ma_yeu_cau)

    def test_duyet_mot_phan_giam_so_luong_yeu_cau_ghi_nhat_ky(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        self.gui_doi(order, {self.den: (5, self.den_l)})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        ctyc = ChiTietYeuCau.objects.get(yeu_cau_huy_tra=yc)
        self.client.force_login(self.nv)
        self.assertContains(self.client.get(f'{YC}/{yc.ma_yeu_cau}'), f'name="duyet_{ctyc.pk}"')
        with self.assertLogs('forme', 'INFO') as nhat_ky:
            self.duyet(yc, {self.den: 3})
        self.assertTrue(any('UC14 A3 duyet_mot_phan' in d and 'so_luong_cu=5' in d and 'so_luong_duyet=3' in d
                            and f'nguoi={self.nv.pk}' in d for d in nhat_ky.output))
        ctyc.refresh_from_db()
        self.assertEqual(ctyc.so_luong_yeu_cau, 3)
        self.assertEqual((GiuHang.objects.get(yeu_cau_huy_tra=yc).so_luong, self.ton(self.den_l).ton_da_giu), (3, 3))
        # Lệnh nhận chỉ còn 3; phần không duyệt coi như không đổi trong yêu cầu này.
        self.client.force_login(self.kho)
        page = self.client.get(f'{NHAN}/{self.lenh_nhan(yc).ma_phieu}')
        self.assertEqual([r['con_lai'] for r in page.context['cac_dong']], [3])
        # Số duyệt vượt số yêu cầu bị chặn ở Ctrl.
        self.gui_doi(order, {self.trang: (2, self.den_l)})
        yc2 = YeuCauHuyTra.objects.exclude(pk=yc.pk).get(don_hang=order)
        with self.assertRaisesMessage(LoiHauBanHang, 'Số lượng duyệt đổi dòng AO-A-TRANG-M phải từ 1 đến 2.'):
            HauBanHangCtrl(self.nv).duyetYeuCau(yc2.ma_yeu_cau, {ChiTietYeuCau.objects.get(yeu_cau_huy_tra=yc2).pk: 3})
        yc2.refresh_from_db()
        self.assertEqual(yc2.trang_thai, 'CHO_DUYET')

    def test_a5_dong_phan_thieu_doi_giai_phong_hang_thay_the_tuong_ung(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        self.gui_doi(order, {self.den: (3, self.den_l)})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        self.duyet(yc)
        lenh = self.lenh_nhan(yc)
        self.phan_loai(lenh.ma_phieu, {self.den: (1, 0, 1)})  # 1 Đạt, 1 Không chấp nhận; còn thiếu 1.
        PhieuNhap.objects.filter(pk=lenh.pk).update(ngay_xac_nhan=timezone.now() - timedelta(days=7, minutes=1))
        self.client.force_login(self.nv)
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(f'{YC}/{yc.ma_yeu_cau}/dong-phan-thieu', follow=True)
        self.assertContains(response, f'Đã đóng phần thiếu yêu cầu {yc.ma_yeu_cau}; yêu cầu chuyển Đang giao hàng đổi.')
        # Chỉ đổi 1 áo chấp nhận; 2 áo giữ thừa (Không chấp nhận + thiếu) được giải phóng.
        giu = GiuHang.objects.get(yeu_cau_huy_tra=yc)
        self.assertEqual((giu.so_luong, giu.trang_thai), (1, 'DA_XUAT'))
        self.assertEqual((self.ton(self.den_l).ton_thuc_te, self.ton(self.den_l).ton_da_giu), (99, 0))
        self.assertEqual(ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG').gia_von, Decimal(5000))
        # Phiếu xuất đổi do đóng thiếu: nhân viên phiếu xuất gốc (không phải NV bán hàng).
        px = PhieuXuat.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG')
        self.assertEqual(px.nhan_vien_id, PhieuXuat.objects.get(don_hang=order, loai='BAN_HANG').nhan_vien_id)

    def test_a2_toan_bo_khong_chap_nhan_giai_phong_hang_thay_the(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        self.gui_doi(order, {self.den: (2, self.den_l)})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        self.duyet(yc)
        self.phan_loai(self.lenh_nhan(yc).ma_phieu, {self.den: (0, 0, 2)})
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'TU_CHOI')
        self.assertEqual(GiuHang.objects.get(yeu_cau_huy_tra=yc).trang_thai, 'DA_GIAI_PHONG')
        self.assertEqual(self.ton(self.den_l).ton_da_giu, 0)
        self.assertFalse(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc).exists())
        self.assertFalse(PhieuXuat.objects.filter(yeu_cau_huy_tra=yc).exists())

    def test_br16_moi_dong_doi_mot_lan_phan_chua_doi_van_duoc_tra(self):
        order, yc = self.doi_mot_ao('MUA_CHIU', (1, 0))
        self.giao_doi(yc, 'THANH_CONG')
        self.assertEqual(yc.trang_thai, 'HOAN_TAT')
        # KH-05: dòng Đen/M không còn trong form Đổi; vẫn trả được phần chưa đổi 49 áo.
        self.client.force_login(self.b)
        page = self.client.get(f'/don-hang/{order.ma_don}/yeu-cau?loai=DOI')
        ma_den, ma_trang = self.dong(order, self.den).pk, self.dong(order, self.trang).pk
        self.assertNotContains(page, f'name="bien_the_doi_{ma_den}"')
        self.assertContains(page, f'name="bien_the_doi_{ma_trang}"')
        with self.assertRaisesMessage(LoiHauBanHang, 'Dòng AO-A-DEN-M đã được đổi; mỗi dòng chỉ được đổi một lần (BR16).'):
            HauBanHangCtrl(self.b).guiYeuCau(order.ma_don, 'DOI', 'Đổi lần hai', {ma_den: 1}, [png()],
                                             {ma_den: self.den_l.pk})
        # Biến thể mới phải khác biến thể đã mua, cùng sản phẩm.
        with self.assertRaisesMessage(LoiHauBanHang, 'phải là biến thể khác của cùng sản phẩm (BR16)'):
            HauBanHangCtrl(self.b).guiYeuCau(order.ma_don, 'DOI', 'Đổi', {ma_trang: 1}, [png()],
                                             {ma_trang: self.trang.pk})
        with self.assertRaisesMessage(LoiHauBanHang, 'không vượt 49 (đã mua trừ đã trả, đổi)'):
            HauBanHangCtrl(self.b).guiYeuCau(order.ma_don, 'TRA', 'Trả', {ma_den: 50}, [png()])
        yc_tra, lap = HauBanHangCtrl(self.b).guiYeuCau(order.ma_don, 'TRA', 'Trả phần chưa đổi', {ma_den: 49}, [png()])
        self.assertEqual((yc_tra.loai, lap), ('TRA', False))
        # Gửi lặp yêu cầu đổi (A2) trả mã cũ.
        moi, lap = HauBanHangCtrl(self.b).guiYeuCau(order.ma_don, 'DOI', 'Đổi', {ma_trang: 1}, [png()],
                                                    {ma_trang: self.den_l.pk})
        lai, lap2 = HauBanHangCtrl(self.b).guiYeuCau(order.ma_don, 'DOI', 'Đổi', {ma_trang: 1}, [png()],
                                                     {ma_trang: self.den_l.pk})
        self.assertEqual((lai.pk, lap, lap2), (moi.pk, False, True))

    def test_quyen(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        self.gui_doi(order, {self.den: (1, self.den_l)})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        ma_den = self.dong(order, self.den).pk
        # Khách khác không gửi đổi trên đơn của B; khách không duyệt, không chuyển sang trả.
        khac = KhachHang(ten_dang_nhap='khachkhac54', ho_ten='Khách kiểm thử', ten_cua_hang='khachkhac54',
                         ma_khach_hang='KH-khac54', dia_chi='Địa chỉ kiểm thử', trang_thai='HOAT_DONG', so_lan_sai=0,
                         hang_khach_hang=KhachHang.objects.get(pk=self.b.pk).hang_khach_hang,
                         phai_doi_mat_khau=False)
        khac.set_unusable_password()
        khac.save()
        with self.assertRaises(PermissionDenied):
            HauBanHangCtrl(khac).guiYeuCau(order.ma_don, 'DOI', 'x', {ma_den: 1}, [png()], {ma_den: self.den_l.pk})
        for nguoi in (self.b, self.kho, self.mai):
            with self.assertRaises(PermissionDenied):
                HauBanHangCtrl(nguoi).duyetYeuCau(yc.ma_yeu_cau)
            with self.assertRaises(PermissionDenied):
                HauBanHangCtrl(nguoi).chuyenSangTra(yc.ma_yeu_cau)
        self.client.force_login(self.kho)
        self.assertEqual(self.client.post(f'{YC}/{yc.ma_yeu_cau}/chuyen-sang-tra').status_code, 403)
        self.duyet(yc)
        self.phan_loai(self.lenh_nhan(yc).ma_phieu, {self.den: (1, 0, 0)})
        yc.refresh_from_db()
        # Chỉ NV bán hàng lập, bàn giao vận đơn đổi.
        for nguoi in (self.b, self.kho, self.mai):
            with self.assertRaises(PermissionDenied):
                GiaoHangCtrl(nguoi).taoVanDonDoi(yc.ma_yeu_cau, 'VD-X')
            with self.assertRaises(PermissionDenied):
                GiaoHangCtrl(nguoi).banGiaoDoi(yc.ma_yeu_cau)
        self.client.force_login(self.kho)
        self.assertEqual(self.client.post(f'{YC}/{yc.ma_yeu_cau}/van-don-doi', {'ma_van_don': 'VD-X'}).status_code,
                         403)
        # Webhook sai chữ ký không đổi trạng thái.
        van_don = GiaoHangCtrl(self.nv).taoVanDonDoi(yc.ma_yeu_cau, 'VD-DOI-Q')
        GiaoHangCtrl(self.nv).banGiaoDoi(yc.ma_yeu_cau)
        response = self.client.post(WEBHOOK, {'ma_van_don': van_don.ma_van_don, 'trang_thai': 'THANH_CONG',
                                              'chu_ky': 'sai'})
        self.assertEqual(response.status_code, 403)
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'DANG_GIAO_DOI')
        # Vận đơn đổi chưa có yêu cầu Đang giao hàng đổi thì không lập được.
        with self.assertRaisesMessage(LoiGiaoHang, 'Chỉ lập vận đơn đổi cho yêu cầu Đang giao hàng đổi.'):
            GiaoHangCtrl(self.nv).taoVanDonDoi(
                YeuCauHuyTra.objects.create(ma_yeu_cau='YC-TEST-54', don_hang=order, loai='DOI', ly_do='x',
                                            trang_thai='CHO_DUYET').ma_yeu_cau, 'VD-Y')
