"""Lát 5.3 – Trả hàng, nhận nhiều đợt, chốt một lần (UC10, UC14 b5, A2, A5; UC17; BR16; Hình 3.18a/b, 3.19). Bảng PL.1:
TC22: Khách trả 10 áo của đơn trong ví dụ xuyên suốt -> Giảm tiền hàng 1.067.000 đ; đảo giá vốn 700.000 đ; không hoàn phí
      vận chuyển.
TC23: Trả hàng trị giá 5 triệu khi khoản phải thu còn 2 triệu -> Giảm nợ 2 triệu về 0; NV lập đề nghị hoàn 3 triệu.
TC26: Khách gửi yêu cầu trả vào ngày thứ 7, NV duyệt ngày thứ 9 -> Yêu cầu vẫn hợp lệ vì hạn được xét tại thời điểm gửi.
TC31: Nhận trả 10 áo thành hai đợt 4 và 6 áo; giá trả 100.000 đ/áo -> Đợt đầu chưa chốt tài chính. Sau đợt hai, TRA_HANG
      và nghĩa vụ trả = 1.000.000 đ một lần; gọi chốt lại không tăng số tiền.
Ví dụ xuyên suốt: đơn 50 Đen/M + 50 Trắng/M giá 110.000 đ, Bạc chiết khấu 3%, giá vốn 70.000 đ/áo, tổng 10.820.000 đ.
TC23, TC31 cần giá trả tròn: dàn dựng dòng Đen/M đơn giá 100.000 đ, chiết khấu 0% (giá trả 100.000 đ/áo).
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
from django.test import TestCase, override_settings
from django.utils import timezone

from m1_tai_khoan.models import KhachHang, NguoiDung
from m2_san_pham_gia_si.models import BienThe
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl
from m3_ban_hang.models import ChiTietDonHang, DonHang, GiuHang
from m4_kho_giao_hang.dieu_khien import GiaoHangCtrl, KhoCtrl, LoiKho
from m4_kho_giao_hang.models import PhieuNhap, TonKho
from m5_tai_chinh_cong_no.dieu_khien import KHOAN_PHAI_THU, ThanhToanCtrl
from m5_tai_chinh_cong_no.models import ButToanGhiNhan, ChiPhi, GiaoDichThanhToan, KhoanPhaiThu
from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl, LoiHauBanHang
from m6_hau_ban_hang.models import ChiTietYeuCau, DeNghiHoanTien, YeuCauHuyTra
from tich_hop.van_chuyen import VanChuyenAdapter
from .test_uc19_ghi_thu import pdf, png

NHAN = '/noi-bo/kho/nhan-hang'
YC = '/noi-bo/ban-hang/yeu-cau'
HOAN = '/noi-bo/tai-chinh/hoan-tien'


class TraHang53Tests(TestCase):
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
        for ten in ('THU_MUC_CHUNG_TU', 'THU_MUC_ANH_BANG_CHUNG'):
            thu_muc = Path(tempfile.mkdtemp()) / ten.lower()
            self.addCleanup(shutil.rmtree, thu_muc.parent, ignore_errors=True)
            cai_dat = override_settings(**{ten: thu_muc})
            cai_dat.enable()
            self.addCleanup(cai_dat.disable)
            setattr(self, ten.lower(), thu_muc)

    # ------------------------------------------------------------------ dàn dựng
    def don_hoan_thanh(self, hinh_thuc, gia_100k=False):
        # Dàn dựng UC07, UC08 (trả trước: thu đủ chuyển khoản), UC16, UC13 (giao thành công qua webhook).
        BanHangCtrl(self.b).themGioHang(self.den.san_pham_id, {self.den.pk: 50, self.trang.pk: 50})
        dat = DatHangCtrl(self.b)
        draft = dat.lapDonNhap(self.b.pk, KhachHang.objects.get(pk=self.b.pk).layThongTinNhanHang(), hinh_thuc)
        with self.captureOnCommitCallbacks(execute=True):
            order = dat.xacNhanDat(draft)
        if hinh_thuc == 'TRA_TRUOC':
            GiaoDichThanhToan.tao({'don_hang': order}, order.tong_thanh_toan, 'THANH_CONG',
                                  ma_tham_chieu=f'FT-53-{order.pk}', phuong_thuc='CHUYEN_KHOAN')
            DonHang.objects.filter(pk=order.pk).update(trang_thai='SAN_SANG_XUAT', trang_thai_tt='DA_THU_DU',
                                                       han_giu_hang=None)
            GiuHang.objects.filter(don_hang=order).update(het_han_luc=None)
        kho = KhoCtrl(self.kho)
        kho.batDauChuanBi(order.pk)
        kho.xacNhanXuat(order.pk, [{'sku': self.den.sku, 'so_luong': 50}, {'sku': self.trang.sku, 'so_luong': 50}])
        gh = GiaoHangCtrl(self.nv)
        ma_vd = f'VD-53-{order.pk}'
        gh.taoVanDonThuCong(order.pk, ma_vd)
        gh.banGiao(order.pk)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post('/tich-hop/van-chuyen/webhook', {
                'ma_van_don': ma_vd, 'trang_thai': 'THANH_CONG', 'chu_ky': VanChuyenAdapter.kyDuLieu(ma_vd, 'THANH_CONG')})
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'HOAN_THANH')
        if gia_100k:
            ChiTietDonHang.objects.filter(don_hang=order, bien_the=self.den).update(don_gia_si=100000)
            DonHang.objects.filter(pk=order.pk).update(ty_le_chiet_khau=0)
            order.refresh_from_db()
        return order

    def dong(self, order, bt):
        return ChiTietDonHang.objects.get(don_hang=order, bien_the=bt)

    def gui_tra(self, order, so_luong, ly_do='Áo lỗi đường may', anh=True):
        self.client.force_login(self.b)
        du_lieu = {'loai': 'TRA', 'ly_do': ly_do,
                   **{f'so_luong_{self.dong(order, bt).pk}': sl for bt, sl in so_luong.items()}}
        if anh:
            du_lieu['anh'] = [png('a1.png'), png('a2.png')]
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(f'/don-hang/{order.ma_don}/yeu-cau', du_lieu, follow=True)

    def duyet(self, yc):
        self.client.force_login(self.nv)
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(f'{YC}/{yc.ma_yeu_cau}/duyet', follow=True)
        self.assertContains(response, f'Đã duyệt yêu cầu {yc.ma_yeu_cau}: đã tạo lệnh nhận hàng trả cho kho.', count=1)
        yc.refresh_from_db()
        return PhieuNhap.objects.get(yeu_cau_huy_tra=yc, trang_thai='NHAP')

    def phan_loai(self, ma_phieu, cac):
        self.client.force_login(self.kho)
        du_lieu = {}
        for bt, (dat, loi, khong) in cac.items():
            du_lieu.update({f'dat_{bt.pk}': dat, f'loi_{bt.pk}': loi, f'khong_{bt.pk}': khong})
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(f'{NHAN}/{ma_phieu}', du_lieu, follow=True)

    def ton(self, bt):
        return TonKho.objects.get(bien_the=bt)

    # ------------------------------------------------------------------ TC
    def test_tc22_tra_10_ao_giam_tien_hang_1067000_dao_gia_von_700000(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        khoan = KhoanPhaiThu.objects.get(don_hang=order)
        self.assertEqual(khoan.so_du, Decimal(10820000))
        # KH-05: đơn Hoàn thành trong 7 ngày hiện "Yêu cầu trả hàng" (UC10 b1); không còn nút Hủy.
        self.client.force_login(self.b)
        page = self.client.get(f'/don-hang/{order.ma_don}')
        self.assertContains(page, 'Yêu cầu trả hàng')
        self.assertNotContains(page, 'Yêu cầu hủy đơn')
        self.assertNotContains(page, 'lát 5.3')
        response = self.gui_tra(order, {self.den: 10})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        self.assertContains(response, f'Đã gửi yêu cầu trả {yc.ma_yeu_cau}, chờ nhân viên bán hàng duyệt.', count=1)
        self.assertEqual((yc.loai, yc.trang_thai, yc.duong_dan_anh_bang_chung),
                         ('TRA', 'CHO_DUYET', f'{self.thu_muc_anh_bang_chung.name}/{yc.ma_yeu_cau}'))
        self.assertEqual(len(list((self.thu_muc_anh_bang_chung / yc.ma_yeu_cau).iterdir())), 2)
        d = ChiTietYeuCau.objects.get(yeu_cau_huy_tra=yc)
        self.assertEqual((d.chi_tiet_don_hang.bien_the_id, d.so_luong_yeu_cau), (self.den.pk, 10))
        # NB-01: chi tiết có dòng, hạn đổi trả, ảnh bằng chứng xem được.
        self.client.force_login(self.nv)
        page = self.client.get(f'{YC}/{yc.ma_yeu_cau}')
        self.assertContains(page, 'yêu cầu gửi trong hạn')
        anh = page.context['cac_anh'][0]
        self.assertEqual(self.client.get(f'{YC}/{yc.ma_yeu_cau}/anh/{anh}').status_code, 200)
        self.assertEqual(self.client.get(f'{YC}/{yc.ma_yeu_cau}/anh/..%2F..%2Fsettings.py').status_code, 404)
        ton_truoc = self.ton(self.den).ton_thuc_te
        lenh = self.duyet(yc)
        self.assertEqual((yc.trang_thai, lenh.loai, lenh.phieu_xuat_goc.don_hang_id), ('CHO_NHAN_HANG', 'HANG_TRA',
                                                                                      order.pk))
        d.refresh_from_db()
        self.assertEqual(d.gia_von_don_vi, Decimal(70000))  # Bảng 4.33: chép từ dòng phiếu xuất của SKU.
        response = self.phan_loai(lenh.ma_phieu, {self.den: (10, 0, 0)})
        yc.refresh_from_db()
        self.assertContains(response, f'Đã nhận đủ hàng trả; yêu cầu {yc.ma_yeu_cau} chuyển Hoàn tất.', count=1)
        bt = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='TRA_HANG')
        # TC22: giảm tiền hàng 1.067.000 (= 10 × 110.000 × 97%), không gồm phí vận chuyển; đảo giá vốn 700.000.
        self.assertEqual((bt.doanh_thu, bt.chiet_khau, bt.hang_tra_lai, bt.gia_von),
                         (0, 0, Decimal(1067000), Decimal(-700000)))
        # Đơn mua chịu: giảm phải thu min(1.067.000, 10.820.000); không còn nghĩa vụ hoàn -> Hoàn tất.
        khoan.refresh_from_db()
        self.assertEqual((bt.giam_cong_no, khoan.so_du), (Decimal(1067000), Decimal(9753000)))
        self.assertEqual(yc.trang_thai, 'HOAN_TAT')
        self.assertEqual(self.ton(self.den).ton_thuc_te, ton_truoc + 10)
        self.assertFalse(DeNghiHoanTien.objects.filter(yeu_cau_huy_tra=yc).exists())

    def test_tc31_hai_dot_4_va_6_chot_mot_lan_1000000(self):
        order = self.don_hoan_thanh('TRA_TRUOC', gia_100k=True)
        self.gui_tra(order, {self.den: 10})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        lenh = self.duyet(yc)
        # Đợt 1: 4 áo Đạt -> chỉ cộng dồn, nhập tồn; chưa có TRA_HANG, chưa nghĩa vụ hoàn (UC17 b6).
        self.phan_loai(lenh.ma_phieu, {self.den: (4, 0, 0)})
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'CHO_NHAN_HANG')
        self.assertFalse(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc).exists())
        self.assertEqual(ChiTietYeuCau.objects.get(yeu_cau_huy_tra=yc).so_luong_dat, 4)
        self.assertEqual(HauBanHangCtrl.nghiaVuHoan(yc), 0)
        tiep = PhieuNhap.objects.get(yeu_cau_huy_tra=yc, trang_thai='NHAP')
        self.client.force_login(self.kho)
        page = self.client.get(f'{NHAN}/{tiep.ma_phieu}')
        self.assertEqual([r['con_lai'] for r in page.context['cac_dong']], [6])
        self.assertContains(page, f'name="khong_{self.den.pk}"')  # Hàng trả giữ ba số (UC17 b2).
        # Đợt 2: 6 áo (5 Đạt, 1 Lỗi SX) -> chốt một lần trên 10 áo chấp nhận.
        self.phan_loai(tiep.ma_phieu, {self.den: (5, 1, 0)})
        yc.refresh_from_db()
        bt = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='TRA_HANG')
        self.assertEqual((bt.hang_tra_lai, bt.gia_von, bt.giam_cong_no), (Decimal(1000000), Decimal(-700000), 0))
        self.assertEqual((yc.trang_thai, HauBanHangCtrl.nghiaVuHoan(yc)), ('CHO_HOAN_TIEN', Decimal(1000000)))
        # HANG_HONG theo từng phiếu: chỉ phiếu đợt 2 có Lỗi SX 1 × 70.000; không bắt buộc biên bản với hàng trả.
        self.assertFalse(ChiPhi.objects.filter(phieu_nhap=lenh).exists())
        self.assertEqual(ChiPhi.objects.get(phieu_nhap=tiep).so_tien, Decimal(70000))
        # Gọi chốt lại: trả kết quả đã lưu, không tăng số tiền.
        with self.captureOnCommitCallbacks(execute=True):
            kq = HauBanHangCtrl.chotTraHang(order, yc, self.nv)
        self.assertTrue(kq['lap_lai'])
        self.assertEqual(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc).count(), 1)
        self.assertEqual(HauBanHangCtrl.nghiaVuHoan(yc), Decimal(1000000))
        # Đơn trả trước: hoàn toàn bộ giá trị trả. Hình 3.18b tt15: đề nghị tự lập trong giao dịch chốt (do NV kho
        # xác nhận đợt 2), nguoi_lap = NV bán hàng đã duyệt, không phải NV kho; chốt lặp không thêm đề nghị.
        d = DeNghiHoanTien.objects.get(yeu_cau_huy_tra=yc)
        self.assertEqual((d.nguon_phat_sinh, d.so_tien, d.trang_thai, d.nguoi_lap_id),
                         ('TRA_HANG', Decimal(1000000), 'CHO_DUYET', self.nv.pk))
        self.assertNotEqual(d.nguoi_lap_id, self.kho.pk)
        self.assertEqual(DeNghiHoanTien.objects.filter(yeu_cau_huy_tra=yc).count(), 1)
        self.client.force_login(self.nv)
        page = self.client.get(f'{YC}/{yc.ma_yeu_cau}')
        self.assertNotContains(page, 'id="lap-de-nghi-hoan"')  # Đã đề nghị đủ nghĩa vụ: không còn form lập.
        self.assertNotContains(self.client.get(YC), f'href="{YC}/{yc.ma_yeu_cau}#lap-de-nghi-hoan"')
        # Kế toán duyệt, thực hiện -> Hoàn tất (UC14 b7).
        self.client.force_login(self.mai)
        self.client.post(f'{HOAN}/{d.pk}/duyet')
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(f'{HOAN}/{d.pk}/thuc-hien', {'ma_tham_chieu': 'HT-TC31', 'chung_tu': pdf()})
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'HOAN_TAT')

    def test_tc23_tra_5_trieu_no_con_2_trieu_giam_no_2_trieu_de_nghi_3_trieu(self):
        order = self.don_hoan_thanh('MUA_CHIU', gia_100k=True)
        khoan = KhoanPhaiThu.objects.get(don_hang=order)
        # Dàn dựng UC19: khách đã trả 8.820.000 -> khoản phải thu còn 2.000.000.
        ThanhToanCtrl(self.mai).ghiThu((KHOAN_PHAI_THU, khoan.pk), Decimal(8820000), 'FT-TC23', phuongThuc='CHUYEN_KHOAN',
                                       ngayThu=timezone.localdate(), chungTu=pdf())
        khoan.refresh_from_db()
        self.assertEqual(khoan.so_du, Decimal(2000000))
        self.gui_tra(order, {self.den: 50})  # 50 × 100.000 = 5.000.000 đ.
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        lenh = self.duyet(yc)
        self.phan_loai(lenh.ma_phieu, {self.den: (50, 0, 0)})
        yc.refresh_from_db()
        khoan.refresh_from_db()
        bt = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='TRA_HANG')
        self.assertEqual((bt.hang_tra_lai, bt.giam_cong_no), (Decimal(5000000), Decimal(2000000)))
        self.assertEqual((khoan.so_du, khoan.trang_thai), (0, 'TAT_TOAN'))  # Giảm nợ 2 triệu về 0.
        self.assertEqual((yc.trang_thai, HauBanHangCtrl.nghiaVuHoan(yc)), ('CHO_HOAN_TIEN', Decimal(3000000)))
        # Phần vượt số dư 3 triệu: đề nghị tự lập khi chốt (Hình 3.18b tt15), nguoi_lap = NV bán hàng đã duyệt.
        d = DeNghiHoanTien.objects.get(yeu_cau_huy_tra=yc)
        self.assertEqual((d.nguon_phat_sinh, d.so_tien, d.trang_thai, d.nguoi_lap_id),
                         ('TRA_HANG', Decimal(3000000), 'CHO_DUYET', self.nv.pk))
        # Không lập thêm được: nghĩa vụ còn lại 0 (không tạo trùng nghĩa vụ hoàn).
        self.client.force_login(self.nv)
        self.client.post(f'{YC}/{yc.ma_yeu_cau}/lap-de-nghi-hoan', {'so_tien': 1})
        self.assertEqual(DeNghiHoanTien.objects.filter(yeu_cau_huy_tra=yc).count(), 1)
        with self.captureOnCommitCallbacks(execute=True):
            kq = HauBanHangCtrl.chotTraHang(order, yc, self.nv)
        self.assertTrue(kq['lap_lai'])
        self.assertEqual(DeNghiHoanTien.objects.filter(yeu_cau_huy_tra=yc).count(), 1)
        ThanhToanCtrl(self.mai).duyetHoanTien(d.pk)  # Tổng THU của đơn 8.820.000 ≥ 3.000.000.
        d.refresh_from_db()
        self.assertEqual(d.trang_thai, 'DA_DUYET')
        self.client.force_login(self.mai)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(f'{HOAN}/{d.pk}/thuc-hien', {'ma_tham_chieu': 'HT-TC23', 'chung_tu': pdf()})
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'HOAN_TAT')

    def test_tc26_gui_ngay_7_duyet_ngay_9_van_hop_le(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        # Ngày thứ 7 kể từ giao thành công.
        DonHang.objects.filter(pk=order.pk).update(ngay_giao_thanh_cong=timezone.now() - timedelta(days=7, hours=-1))
        self.gui_tra(order, {self.den: 10})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        # Hai ngày trôi qua: NV mở yêu cầu vào ngày thứ 9.
        DonHang.objects.filter(pk=order.pk).update(ngay_giao_thanh_cong=timezone.now() - timedelta(days=9, hours=-1))
        YeuCauHuyTra.objects.filter(pk=yc.pk).update(created_at=yc.created_at - timedelta(days=2))
        yc.refresh_from_db()
        self.assertTrue(yc.kiemTraThoiHan())
        self.client.force_login(self.nv)
        self.assertContains(self.client.get(f'{YC}/{yc.ma_yeu_cau}'), 'yêu cầu gửi trong hạn')
        self.duyet(yc)  # UC14 b2: không từ chối vì quá hạn với yêu cầu đã gửi trong hạn.
        self.assertEqual(yc.trang_thai, 'CHO_NHAN_HANG')
        # Gửi mới vào ngày thứ 9 thì bị chặn (UC10 A1).
        response = self.gui_tra(order, {self.trang: 5})
        self.assertNotContains(response, 'name="so_luong_')  # KH-05 không còn hiện loại Trả.
        with self.assertRaisesMessage(LoiHauBanHang, 'đã quá 7 ngày kể từ ngày giao thành công (BR16)'):
            HauBanHangCtrl(self.b).guiYeuCau(order.ma_don, 'TRA', 'Trả muộn', {self.dong(order, self.trang).pk: 5},
                                             [png()])
        self.assertEqual(YeuCauHuyTra.objects.filter(don_hang=order).count(), 1)

    def test_a5_dong_phan_thieu_chot_tren_phan_da_nhan(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        self.gui_tra(order, {self.den: 10})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        lenh = self.duyet(yc)
        self.phan_loai(lenh.ma_phieu, {self.den: (3, 1, 0)})
        tiep = PhieuNhap.objects.get(yeu_cau_huy_tra=yc, trang_thai='NHAP')
        # Chưa đủ 7 ngày khách không gửi tiếp -> chưa được đóng.
        self.client.force_login(self.nv)
        page = self.client.get(f'{YC}/{yc.ma_yeu_cau}')
        self.assertContains(page, 'Được đóng phần thiếu từ')
        self.assertNotContains(page, f'action="{YC}/{yc.ma_yeu_cau}/dong-phan-thieu"')
        with self.assertRaisesMessage(LoiHauBanHang, 'Chưa đủ 7 ngày khách không gửi tiếp'):
            HauBanHangCtrl(self.nv).dongPhanThieu(yc.ma_yeu_cau)
        PhieuNhap.objects.filter(pk=lenh.pk).update(ngay_xac_nhan=timezone.now() - timedelta(days=7, minutes=1))
        self.assertContains(self.client.get(f'{YC}/{yc.ma_yeu_cau}'),
                            f'action="{YC}/{yc.ma_yeu_cau}/dong-phan-thieu"')
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(f'{YC}/{yc.ma_yeu_cau}/dong-phan-thieu', follow=True)
        self.assertContains(response, f'Đã đóng phần thiếu yêu cầu {yc.ma_yeu_cau}; yêu cầu chuyển Hoàn tất.')
        bt = ButToanGhiNhan.objects.get(yeu_cau_huy_tra=yc, loai='TRA_HANG')
        # Chốt trên 4 áo chấp nhận (3 Đạt + 1 Lỗi SX): 4 × 110.000 × 97% = 426.800; giá vốn 4 × 70.000.
        self.assertEqual((bt.hang_tra_lai, bt.gia_von, bt.giam_cong_no),
                         (Decimal(426800), Decimal(-280000), Decimal(426800)))
        # Lệnh nhận tiếp không còn hiệu lực, không hiện ở NB-02.
        self.client.force_login(self.kho)
        self.assertNotContains(self.client.get(NHAN), f'href="{NHAN}/{tiep.ma_phieu}"')
        with self.assertRaisesMessage(LoiKho, 'đã đóng phần thiếu hoặc đã chốt'):
            KhoCtrl(self.kho).xacNhanPhanLoai(tiep.ma_phieu, {self.den.pk: (6, 0, 0)})
        self.assertEqual(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc).count(), 1)

    def test_a2_toan_bo_khong_chap_nhan_yeu_cau_tu_choi(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        self.gui_tra(order, {self.den: 5})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        lenh = self.duyet(yc)
        ton_truoc = self.ton(self.den).ton_thuc_te
        self.phan_loai(lenh.ma_phieu, {self.den: (0, 0, 5)})
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'TU_CHOI')
        self.assertFalse(ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc).exists())
        self.assertEqual(self.ton(self.den).ton_thuc_te, ton_truoc)
        self.assertEqual(KhoanPhaiThu.objects.get(don_hang=order).so_du, order.tong_thanh_toan)

    def test_uc10_dieu_kien_so_luong_anh_dong_dang_xu_ly_gui_lap(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        dong_den = self.dong(order, self.den)
        ctrl = HauBanHangCtrl(self.b)
        with self.assertRaisesMessage(LoiHauBanHang, 'không vượt 50'):
            ctrl.guiYeuCau(order.ma_don, 'TRA', 'x', {dong_den.pk: 51}, [png()])
        with self.assertRaisesMessage(LoiHauBanHang, 'Chọn ít nhất một ảnh bằng chứng.'):
            ctrl.guiYeuCau(order.ma_don, 'TRA', 'x', {dong_den.pk: 5}, [])
        with self.assertRaisesMessage(LoiHauBanHang, 'Chọn ít nhất một dòng và số lượng trả.'):
            ctrl.guiYeuCau(order.ma_don, 'TRA', 'x', {}, [png()])
        response = self.gui_tra(order, {self.den: 10}, anh=False)
        self.assertContains(response, 'Chọn ít nhất một ảnh bằng chứng.')
        self.assertFalse(YeuCauHuyTra.objects.exists())
        self.gui_tra(order, {self.den: 10})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        # A2: gửi lặp cùng dòng, cùng số lượng -> trả mã cũ.
        response = self.gui_tra(order, {self.den: 10})
        self.assertContains(response, f'Đã có yêu cầu trả {yc.ma_yeu_cau} (Chờ duyệt).', count=1)
        # Cùng dòng đang có yêu cầu khác xử lý -> chặn.
        with self.assertRaisesMessage(LoiHauBanHang, f'đang có yêu cầu {yc.ma_yeu_cau} chưa xử lý xong'):
            ctrl.guiYeuCau(order.ma_don, 'TRA', 'x', {dong_den.pk: 3}, [png()])
        self.assertEqual(YeuCauHuyTra.objects.count(), 1)
        # Sau khi chốt 10 áo: còn được trả 40 (đã mua trừ đã trả).
        lenh = self.duyet(yc)
        self.phan_loai(lenh.ma_phieu, {self.den: (10, 0, 0)})
        r = next(r for r in HauBanHangCtrl.dongDuocTra(order) if r['dong'].pk == dong_den.pk)
        self.assertEqual((r['da_xu_ly'], r['con_duoc'], r['dang_xu_ly']), (10, 40, None))
        with self.assertRaisesMessage(LoiHauBanHang, 'không vượt 40'):
            ctrl.guiYeuCau(order.ma_don, 'TRA', 'x', {dong_den.pk: 41}, [png()])

    def test_quyen(self):
        order = self.don_hoan_thanh('MUA_CHIU')
        self.gui_tra(order, {self.den: 10})
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        anh = HauBanHangCtrl.danhSachAnh(yc)[0]
        for ten in ('kho', 'ketoan_mai', 'cuahangb'):
            with self.subTest(tai_khoan=ten):
                self.client.force_login(NguoiDung.objects.get(ten_dang_nhap=ten))
                self.assertEqual(self.client.get(f'{YC}/{yc.ma_yeu_cau}/anh/{anh}').status_code, 403)
                self.assertEqual(self.client.post(f'{YC}/{yc.ma_yeu_cau}/dong-phan-thieu').status_code, 403)
        with self.assertRaises(PermissionDenied):
            HauBanHangCtrl(self.kho).dongPhanThieu(yc.ma_yeu_cau)
        with self.assertRaises(PermissionDenied):
            HauBanHangCtrl(self.nv).guiYeuCau(order.ma_don, 'TRA', 'NV không gửi thay', {}, [])
        lenh = self.duyet(yc)
        self.client.force_login(self.nv)
        self.assertEqual(self.client.post(f'{NHAN}/{lenh.ma_phieu}', {}).status_code, 403)
