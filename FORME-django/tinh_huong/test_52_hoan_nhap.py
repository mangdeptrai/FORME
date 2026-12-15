"""Lát 5.2 – Hủy sau xuất chưa bàn giao (UC14 b4); giao thất bại hoàn hàng (UC13 A3); nhận hàng hoàn UC17 (Hình 3.18a,
Hình 3.19; BR10, BR15). Kết quả mong đợi chép từ RPN3:
- UC17 b5: "tăng tồn thực tế bằng phần Đạt ... gia_von_don_vi = giá vốn trên dòng phiếu xuất gốc"; "ghi tối đa một ChiPhi
  cho mỗi phiếu nhập ... HANG_HONG = Σ (so_luong_loi × gia_von_don_vi)".
- UC14 b4 / BR15: "Khi toàn bộ số lượng trên phiếu xuất đã được kiểm nhận, phân loại và xử lý ... chuyển đơn sang Đã hủy".
Dữ liệu mẫu: áo A giá vốn 70.000 đ/cái (cùng giá vốn phiếu xuất DH-2612-0001); đơn 50 Đen/M + 50 Trắng/M.
"""
import os
import secrets
import shutil
import tempfile
from decimal import Decimal
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.test import TestCase, override_settings

from m1_tai_khoan.models import KhachHang, NguoiDung
from m2_san_pham_gia_si.models import BienThe
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl
from m3_ban_hang.models import DonHang, GiuHang
from m4_kho_giao_hang.dieu_khien import GiaoHangCtrl, KhoCtrl, LoiGiaoHang, LoiKho
from m4_kho_giao_hang.models import ChiTietPhieuNhap, PhieuNhap, PhieuXuat, TonKho, VanDon
from m5_tai_chinh_cong_no.dieu_khien import TaiChinhCongNoCtrl
from m5_tai_chinh_cong_no.models import ChiPhi, GiaoDichThanhToan
from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
from m6_hau_ban_hang.models import DeNghiHoanTien, YeuCauHuyTra
from tich_hop.van_chuyen import VanChuyenAdapter
from .test_uc19_ghi_thu import pdf

NHAN = '/noi-bo/kho/nhan-hang'
YC = '/noi-bo/ban-hang/yeu-cau'
HOAN = '/noi-bo/tai-chinh/hoan-tien'
GIA_VON_GOC = Decimal(70000)


class HoanNhap52Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def setUp(self):
        cache.clear()
        self.kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.mai = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        self.nv = NguoiDung.objects.get(ten_dang_nhap='banhang')
        self.b = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.den = BienThe.objects.get(sku='AO-A-DEN-M')
        self.trang = BienThe.objects.get(sku='AO-A-TRANG-M')
        self.thu_muc = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.thu_muc, ignore_errors=True)
        cai_dat = override_settings(THU_MUC_CHUNG_TU=self.thu_muc)
        cai_dat.enable()
        self.addCleanup(cai_dat.disable)

    def don_da_xuat(self, hinh_thuc):
        BanHangCtrl(self.b).themGioHang(self.den.san_pham_id, {self.den.pk: 50, self.trang.pk: 50})
        dat = DatHangCtrl(self.b)
        draft = dat.lapDonNhap(self.b.pk, KhachHang.objects.get(pk=self.b.pk).layThongTinNhanHang(), hinh_thuc)
        with self.captureOnCommitCallbacks(execute=True):
            order = dat.xacNhanDat(draft)
        if hinh_thuc == 'TRA_TRUOC':
            # Dàn dựng kết quả UC08 (đã kiểm ở test_uc08): thu đủ qua cổng, đơn Sẵn sàng xuất kho.
            GiaoDichThanhToan.tao({'don_hang': order}, order.tong_thanh_toan, 'THANH_CONG', ma_tham_chieu='GD-52-THU',
                                  phuong_thuc='ONLINE')
            DonHang.objects.filter(pk=order.pk).update(trang_thai='SAN_SANG_XUAT', trang_thai_tt='DA_THU_DU',
                                                       han_giu_hang=None)
            GiuHang.objects.filter(don_hang=order).update(het_han_luc=None)
        kho = KhoCtrl(self.kho)
        kho.batDauChuanBi(order.pk)
        kho.xacNhanXuat(order.pk, [{'sku': self.den.sku, 'so_luong': 50}, {'sku': self.trang.sku, 'so_luong': 50}])
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'DA_XUAT')
        return order

    def ton(self, bt):
        return TonKho.objects.get(bien_the=bt)

    def phan_loai(self, ma_phieu, den, trang, **them):
        # NB-02 "Nhận hàng trả/hoàn": ba số Đạt, Lỗi, Không chấp nhận mỗi SKU.
        self.client.force_login(self.kho)
        du_lieu = {f'dat_{self.den.pk}': den[0], f'loi_{self.den.pk}': den[1], f'khong_{self.den.pk}': den[2],
                   f'dat_{self.trang.pk}': trang[0], f'loi_{self.trang.pk}': trang[1],
                   f'khong_{self.trang.pk}': trang[2], **them}
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(f'{NHAN}/{ma_phieu}', du_lieu, follow=True)

    def duyet_huy(self, order):
        yc, _ = HauBanHangCtrl(self.b).guiYeuCau(order.ma_don, 'HUY', 'Khách hủy trước khi giao')
        self.client.force_login(self.nv)
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(f'{YC}/{yc.ma_yeu_cau}/duyet', follow=True)
        self.assertContains(response, f'Đã duyệt yêu cầu {yc.ma_yeu_cau}: đã tạo lệnh nhận hàng cho kho.', count=1)
        yc.refresh_from_db()
        return yc

    def test_huy_sau_xuat_nhan_hai_dot_gia_von_goc_don_chi_huy_sau_dot_du(self):
        order = self.don_da_xuat('TRA_TRUOC')
        px = PhieuXuat.objects.get(don_hang=order, loai='BAN_HANG')
        self.assertEqual({d.gia_von_don_vi for d in px.ref_chi_tiet_phieu_xuat_phieu_xuat.all()}, {GIA_VON_GOC})
        # Sau khi xuất, nhập thành phẩm giá 90.000 làm giá vốn bình quân hiện tại khác giá vốn đã xuất.
        kho = KhoCtrl(self.kho)
        pn_tp = kho.taoPhieuNhap()
        kho.xacNhanNhapKho(pn_tp.ma_phieu, [{'sku': self.den.sku, 'so_luong': 100, 'gia_von_don_vi': Decimal(90000)}])
        den_truoc = self.ton(self.den)
        self.assertNotEqual(den_truoc.gia_von_binh_quan, GIA_VON_GOC)
        trang_truoc = self.ton(self.trang)
        # KH-05 vẫn hiện "Yêu cầu hủy đơn" khi Đã xuất chưa bàn giao (UC10 b1).
        self.client.force_login(self.b)
        self.assertContains(self.client.get(f'/don-hang/{order.ma_don}'), 'Yêu cầu hủy đơn')
        yc = self.duyet_huy(order)
        order.refresh_from_db()
        self.assertEqual((yc.trang_thai, order.trang_thai), ('CHO_NHAN_HANG', 'DA_XUAT'))
        lenh = PhieuNhap.objects.get(yeu_cau_huy_tra=yc)
        self.assertEqual((lenh.loai, lenh.trang_thai, lenh.phieu_xuat_goc_id, lenh.nhan_vien_id),
                         ('HOAN_NHAP', 'NHAP', px.pk, px.nhan_vien_id))
        # BR15: đơn chờ hoàn nhập không được tạo vận đơn hay bàn giao.
        with self.assertRaisesMessage(LoiGiaoHang, 'đang chờ kho hoàn nhập'):
            GiaoHangCtrl(self.nv).taoVanDonThuCong(order.pk, 'VD-52-TAY')
        self.assertFalse(VanDon.objects.filter(don_hang=order).exists())
        # NB-02 tab Nhận hàng trả/hoàn: lệnh hiện với giá vốn đã xuất 70.000 đ.
        self.client.force_login(self.kho)
        page = self.client.get(NHAN)
        self.assertContains(page, f'href="{NHAN}/{lenh.ma_phieu}"')
        self.assertNotContains(page, 'lát 5.2')
        chi_tiet = self.client.get(f'{NHAN}/{lenh.ma_phieu}')
        self.assertContains(chi_tiet, '70.000 đ')
        # b3: tổng ba số vượt số còn được nhận -> báo lỗi, không ghi gì.
        response = self.phan_loai(lenh.ma_phieu, (51, 0, 0), (0, 0, 0))
        self.assertContains(response, 'vượt số còn được nhận 50')
        self.assertEqual(PhieuNhap.objects.get(pk=lenh.pk).trang_thai, 'NHAP')
        # Đợt 1: Đen Đạt 30; Trắng Đạt 20, Lỗi 5. UC17 A1: có Lỗi mà thiếu biên bản -> chặn, không ghi gì.
        response = self.phan_loai(lenh.ma_phieu, (30, 0, 0), (20, 5, 0))
        self.assertContains(response, 'Có hàng Lỗi: đính kèm biên bản hàng hỏng (UC17 A1).')
        self.assertEqual(PhieuNhap.objects.get(pk=lenh.pk).trang_thai, 'NHAP')
        self.assertFalse(ChiPhi.objects.filter(phieu_nhap=lenh).exists())
        response = self.phan_loai(lenh.ma_phieu, (30, 0, 0), (20, 5, 0), bien_ban=pdf('bien-ban.pdf'))
        lenh.refresh_from_db()
        lenh_tiep = PhieuNhap.objects.get(yeu_cau_huy_tra=yc, trang_thai='NHAP')
        self.assertContains(response, f'Còn hàng chưa nhận: đã tạo lệnh nhận tiếp {lenh_tiep.ma_phieu}.', count=1)
        self.assertEqual((lenh.trang_thai, lenh_tiep.phieu_xuat_goc_id, lenh_tiep.nhan_vien_id),
                         ('DA_XAC_NHAN', px.pk, px.nhan_vien_id))
        dong_den = ChiTietPhieuNhap.objects.get(phieu_nhap=lenh, bien_the=self.den)
        self.assertEqual((dong_den.so_luong, dong_den.gia_von_don_vi), (30, GIA_VON_GOC))  # Giá vốn phiếu xuất gốc.
        den_sau = self.ton(self.den)
        self.assertEqual(den_sau.ton_thuc_te, den_truoc.ton_thuc_te + 30)
        # BR10: bình quân gia quyền với giá vốn đã xuất 70.000 đ, không phải giá vốn bình quân hiện tại.
        mong_doi = ((den_truoc.ton_thuc_te * den_truoc.gia_von_binh_quan + 30 * GIA_VON_GOC)
                    / (den_truoc.ton_thuc_te + 30)).quantize(Decimal('0.01'))
        self.assertEqual(den_sau.gia_von_binh_quan, mong_doi)
        self.assertEqual(self.ton(self.trang).ton_thuc_te, trang_truoc.ton_thuc_te + 20)  # Phần Lỗi không nhập tồn.
        hong = ChiPhi.objects.get(phieu_nhap=lenh)
        self.assertEqual((hong.loai_chi_phi, hong.so_tien, hong.yeu_cau_huy_tra_id), ('HANG_HONG', 350000, yc.pk))
        self.assertRegex(hong.chung_tu, r'^chung_tu/[0-9a-f]{32}\.pdf$')  # Đường dẫn như UC19, UC22.
        self.assertTrue((self.thu_muc / Path(hong.chung_tu).name).is_file())
        self.assertFalse(TaiChinhCongNoCtrl.coTheSuaChiPhi(hong))  # Dòng tự sinh: UC22 không sửa, hủy.
        order.refresh_from_db()
        yc.refresh_from_db()
        self.assertEqual((order.trang_thai, yc.trang_thai), ('DA_XUAT', 'CHO_NHAN_HANG'))  # Chưa đủ: chưa hủy.
        # Xác nhận lặp phiếu đợt 1: trả kết quả cũ, không thêm chi phí, không tăng tồn.
        response = self.phan_loai(lenh.ma_phieu, (30, 0, 0), (20, 5, 0))
        self.assertContains(response, f'Phiếu {lenh.ma_phieu} đã xác nhận trước đó; giữ kết quả cũ.')
        self.assertEqual(ChiPhi.objects.filter(loai_chi_phi='HANG_HONG', yeu_cau_huy_tra=yc).count(), 1)
        self.assertEqual(self.ton(self.den).ton_thuc_te, den_sau.ton_thuc_te)
        # Đợt 2 trên lệnh nhận tiếp: số còn được nhận Đen 20, Trắng 25.
        page = self.client.get(f'{NHAN}/{lenh_tiep.ma_phieu}')
        self.assertEqual([r['con_lai'] for r in page.context['cac_dong']], [20, 25])
        # Hàng hoàn chỉ hai số Đạt, Lỗi: không có ô Không chấp nhận (người soát chốt 5.1-5.2 câu 4).
        self.assertNotContains(page, f'name="khong_{self.den.pk}"')
        self.assertNotContains(page, '<th>Không chấp nhận</th>')
        with self.assertRaisesMessage(LoiKho, 'Kiểm tra số lượng kiểm nhận.'):
            KhoCtrl(self.kho).xacNhanPhanLoai(lenh_tiep.ma_phieu, {self.den.pk: (20, 0, 0), self.trang.pk: (24, 0, 1)})
        self.assertEqual(PhieuNhap.objects.get(pk=lenh_tiep.pk).trang_thai, 'NHAP')
        response = self.phan_loai(lenh_tiep.ma_phieu, (20, 0, 0), (25, 0, 0))
        self.assertContains(response, f'Đã nhận và xử lý đủ hàng; đơn {order.ma_don} chuyển Đã hủy.', count=1)
        order.refresh_from_db()
        yc.refresh_from_db()
        self.assertEqual((order.trang_thai, yc.trang_thai), ('DA_HUY', 'CHO_HOAN_TIEN'))
        self.assertFalse(ChiPhi.objects.filter(phieu_nhap=lenh_tiep).exists())  # Đợt 2 không có Lỗi.
        self.assertFalse(PhieuNhap.objects.filter(yeu_cau_huy_tra=yc, trang_thai='NHAP').exists())
        # Đơn đã thu: cùng giao dịch hủy đơn tự lập đề nghị HUY_DON (UC14 b4 "như bước 3"), nguoi_lap = NV bán hàng
        # đã duyệt yêu cầu, không phải NV kho xác nhận phiếu (người soát chốt 5.3-dong câu 2).
        d = DeNghiHoanTien.objects.get(yeu_cau_huy_tra=yc)
        self.assertEqual((d.so_tien, d.nguon_phat_sinh, d.trang_thai, d.nguoi_lap_id),
                         (order.tong_thanh_toan, 'HUY_DON', 'CHO_DUYET', self.nv.pk))
        # Xử lý lặp (gọi lại sau nhận đủ) không thêm đề nghị.
        with self.captureOnCommitCallbacks(execute=True):
            HauBanHangCtrl.sauNhanDuHuySauXuat(order, yc, self.kho)
        self.assertEqual(DeNghiHoanTien.objects.filter(yeu_cau_huy_tra=yc).count(), 1)
        self.client.force_login(self.mai)
        self.client.post(f'{HOAN}/{d.pk}/duyet')
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(f'{HOAN}/{d.pk}/thuc-hien', {'ma_tham_chieu': 'HT-52', 'chung_tu': pdf()})
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'HOAN_TAT')

    def test_huy_sau_xuat_mua_chiu_chua_thu_nhan_du_yeu_cau_hoan_tat(self):
        order = self.don_da_xuat('MUA_CHIU')
        kh = KhachHang.objects.get(pk=self.b.pk)
        cam_ket = kh.tinhCamKet()
        yc = self.duyet_huy(order)
        self.assertEqual(kh.tinhCamKet(), cam_ket)  # Chưa hoàn nhập: cam kết chưa giải phóng.
        lenh = PhieuNhap.objects.get(yeu_cau_huy_tra=yc)
        self.phan_loai(lenh.ma_phieu, (50, 0, 0), (50, 0, 0))
        order.refresh_from_db()
        yc.refresh_from_db()
        self.assertEqual((order.trang_thai, yc.trang_thai), ('DA_HUY', 'HOAN_TAT'))
        self.assertEqual(kh.tinhCamKet(), cam_ket - order.tong_thanh_toan)

    def test_uc13_a3_giao_that_bai_don_chi_huy_sau_khi_kho_nhan_du(self):
        order = self.don_da_xuat('MUA_CHIU')
        gh = GiaoHangCtrl(self.nv)
        gh.taoVanDonThuCong(order.pk, 'VD-52-A3')
        gh.banGiao(order.pk)
        self.client.post('/tich-hop/van-chuyen/webhook', {
            'ma_van_don': 'VD-52-A3', 'trang_thai': 'HOAN_HANG',
            'chu_ky': VanChuyenAdapter.kyDuLieu('VD-52-A3', 'HOAN_HANG')})
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'GIAO_THAT_BAI')
        lenh = PhieuNhap.objects.get(phieu_xuat_goc__don_hang=order, trang_thai='NHAP')
        # UC17 A1: hàng hoàn hỏng do vận chuyển ghi Lỗi; chi phí gắn phiếu nhập hoàn, không có yêu cầu.
        self.phan_loai(lenh.ma_phieu, (40, 10, 0), (25, 0, 0), bien_ban=pdf('bien-ban-a3.pdf'))
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'GIAO_THAT_BAI')  # Chưa xử lý đủ lượng xuất.
        hong = ChiPhi.objects.get(phieu_nhap=lenh)
        self.assertEqual((hong.so_tien, hong.yeu_cau_huy_tra_id), (700000, None))
        tiep = PhieuNhap.objects.get(phieu_xuat_goc__don_hang=order, trang_thai='NHAP')
        self.phan_loai(tiep.ma_phieu, (0, 0, 0), (25, 0, 0))
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'DA_HUY')

    def test_hang_hong_lam_tron_mot_lan_tren_tong_round_half_up(self):
        # Người soát chốt 5.1-5.2 câu 7: so_tien DECIMAL(15,0), làm tròn một lần trên Σ(so_luong_loi × gia_von_don_vi).
        order = self.don_da_xuat('MUA_CHIU')
        px = PhieuXuat.objects.get(don_hang=order, loai='BAN_HANG')
        # Dàn dựng giá vốn có phần lẻ (giá vốn bình quân gia quyền lưu 2 chữ số lẻ, BR10).
        px.ref_chi_tiet_phieu_xuat_phieu_xuat.filter(bien_the=self.trang).update(gia_von_don_vi=Decimal('70000.50'))
        yc = self.duyet_huy(order)
        lenh = PhieuNhap.objects.get(yeu_cau_huy_tra=yc)
        self.phan_loai(lenh.ma_phieu, (50, 0, 0), (47, 3, 0), bien_ban=pdf())
        # 3 × 70.000,50 = 210.001,50 -> 210.002 (làm tròn từng dòng đơn vị sẽ ra 210.003; HALF_EVEN cũng ra 210.002,
        # nên kiểm thêm 1 × 70.000,50 ở đơn sau).
        self.assertEqual(ChiPhi.objects.get(phieu_nhap=lenh).so_tien, Decimal(210002))
        order2 = self.don_da_xuat('MUA_CHIU')
        px2 = PhieuXuat.objects.get(don_hang=order2, loai='BAN_HANG')
        px2.ref_chi_tiet_phieu_xuat_phieu_xuat.filter(bien_the=self.trang).update(gia_von_don_vi=Decimal('70000.50'))
        lenh2 = PhieuNhap.objects.get(yeu_cau_huy_tra=self.duyet_huy(order2))
        self.phan_loai(lenh2.ma_phieu, (50, 0, 0), (49, 1, 0), bien_ban=pdf())
        self.assertEqual(ChiPhi.objects.get(phieu_nhap=lenh2).so_tien, Decimal(70001))  # ROUND_HALF_UP, không HALF_EVEN.

    def test_quyen_chi_nv_kho(self):
        order = self.don_da_xuat('MUA_CHIU')
        yc = self.duyet_huy(order)
        lenh = PhieuNhap.objects.get(yeu_cau_huy_tra=yc)
        for ten in ('banhang', 'ketoan_mai', 'cuahangb'):
            with self.subTest(tai_khoan=ten):
                nguoi = NguoiDung.objects.get(ten_dang_nhap=ten)
                self.client.force_login(nguoi)
                self.assertEqual(self.client.get(NHAN).status_code, 403)
                self.assertEqual(self.client.post(f'{NHAN}/{lenh.ma_phieu}', {}).status_code, 403)
                with self.assertRaises(PermissionDenied):
                    KhoCtrl(nguoi).xacNhanPhanLoai(lenh.ma_phieu, {self.den.pk: (50, 0, 0)})
        lenh.refresh_from_db()
        self.assertEqual(lenh.trang_thai, 'NHAP')
        with self.assertRaisesMessage(LoiKho, 'Nhập kết quả kiểm nhận cho ít nhất một SKU.'):
            KhoCtrl(self.kho).xacNhanPhanLoai(lenh.ma_phieu, {self.den.pk: (0, 0, 0)})
        self.client.force_login(self.kho)
        self.assertEqual(self.client.get(f'{NHAN}/PN-KHONG-CO').status_code, 404)
