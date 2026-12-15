"""Lát 5.1 – UC10 gửi, UC14 duyệt yêu cầu hủy trước xuất (UC14 b3, b7; A1; Hình 3.19; BR15). Bảng PL.1:
TC11: Khách đã chuyển 6 triệu cho đơn 10 triệu rồi đơn bị hủy -> NV lập đề nghị hoàn 6 triệu; Kế toán khác người lập mới
được duyệt.
Ví dụ xuyên suốt: đơn 50 Đen/M + 50 Trắng/M, Cửa hàng B hạng Bạc, tổng 10.820.000 đ (test_uc08).
"""
import shutil
import tempfile
from decimal import Decimal
from pathlib import Path

from django.core.exceptions import PermissionDenied
from django.test import override_settings
from django.utils import timezone

from gia_lap.cong_thanh_toan import CongThanhToanGiaLap
from m1_tai_khoan.models import KhachHang, NguoiDung
from m3_ban_hang.models import DonHang, GiuHang
from m4_kho_giao_hang.models import TonKho
from m5_tai_chinh_cong_no.dieu_khien import DON, LoiThanhToan, ThanhToanCtrl
from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl, LoiHauBanHang
from m6_hau_ban_hang.models import DeNghiHoanTien, YeuCauHuyTra
from .test_uc08_thanh_toan import CoSoThanhToan
from .test_uc19_ghi_thu import pdf

NB01 = '/noi-bo/ban-hang/yeu-cau'
HOAN = '/noi-bo/tai-chinh/hoan-tien'


class YeuCauHuy51Tests(CoSoThanhToan):
    def setUp(self):
        super().setUp()
        self.nv = NguoiDung.objects.get(ten_dang_nhap='banhang')
        self.mai = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        self.thu_muc = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.thu_muc, ignore_errors=True)
        cai_dat = override_settings(THU_MUC_CHUNG_TU=self.thu_muc)
        cai_dat.enable()
        self.addCleanup(cai_dat.disable)
        CongThanhToanGiaLap.datCheDoHoan('THANH_CONG')
        self.addCleanup(CongThanhToanGiaLap.datCheDoHoan, 'THANH_CONG')

    def gui_huy(self, order, ly_do='Khách đổi kế hoạch kinh doanh'):
        self.client.force_login(self.b)
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(f'/don-hang/{order.ma_don}/yeu-cau', {'ly_do': ly_do}, follow=True)

    def test_tc11_thu_6_trieu_khach_yeu_cau_huy_nv_duyet_lap_de_nghi_ke_toan_duyet_hoan_yeu_cau_hoan_tat(self):
        order = self.dat_don()
        self.assertEqual(order.tong_thanh_toan, Decimal(10820000))
        ThanhToanCtrl(self.mai).ghiThu((DON, order.pk), Decimal(6000000), 'FT-TC11-51', phuongThuc='CHUYEN_KHOAN',
                                       ngayThu=timezone.localdate(), chungTu=pdf())
        # KH-05: nút "Yêu cầu hủy đơn" (Hình 6.5) hiện khi đơn chưa bàn giao.
        self.client.force_login(self.b)
        page = self.client.get(f'/don-hang/{order.ma_don}')
        self.assertContains(page, f'href="/don-hang/{order.ma_don}/yeu-cau"')
        self.assertContains(page, 'Yêu cầu hủy đơn')
        self.assertNotContains(page, 'lát 5.1')
        with self.assertLogs('forme', 'INFO') as nhat_ky:
            response = self.gui_huy(order)
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        self.assertContains(response, f'Đã gửi yêu cầu hủy {yc.ma_yeu_cau}, chờ nhân viên bán hàng duyệt.', count=1)
        self.assertEqual((yc.loai, yc.trang_thai, yc.nguoi_xu_ly_id), ('HUY', 'CHO_DUYET', None))
        self.assertRegex(yc.ma_yeu_cau, r'^YC-\d{4}-\d{4}$')
        self.assertFalse(yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.exists())  # UC10 b3: Hủy không có dòng chi tiết.
        self.assertIn(f'UC10 gui_yeu_cau ma_yeu_cau={yc.ma_yeu_cau}', ' '.join(nhat_ky.output))
        self.assertContains(response, yc.ma_yeu_cau)  # KH-05 bảng "Yêu cầu hủy / trả / đổi".
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'CHO_THANH_TOAN')  # Chưa hủy, chưa hoàn khi mới gửi (UC10).
        # NB-01 tab Yêu cầu (link thật, không còn nhãn lát).
        self.client.force_login(self.nv)
        page = self.client.get(NB01)
        self.assertContains(page, f'href="{NB01}/{yc.ma_yeu_cau}"')
        self.assertContains(page, 'href="/noi-bo/ban-hang/yeu-cau" aria-current="page"')
        self.assertNotContains(page, 'lát 5.1')
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(f'{NB01}/{yc.ma_yeu_cau}/duyet', follow=True)
        self.assertContains(response, f'Đã duyệt yêu cầu {yc.ma_yeu_cau}: đơn {order.ma_don} đã hủy; đã lập đề nghị '
                                      'hoàn tiền, chờ Kế toán duyệt.', count=1)
        yc.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual((yc.trang_thai, yc.nguoi_xu_ly_id, order.trang_thai), ('CHO_HOAN_TIEN', self.nv.pk, 'DA_HUY'))
        self.assertFalse(GiuHang.objects.filter(don_hang=order, trang_thai='DANG_GIU').exists())
        # TC11: NV lập đề nghị hoàn 6 triệu (HUY_DON, gắn yêu cầu, người lập = NV duyệt).
        d = DeNghiHoanTien.objects.get(don_hang=order)
        self.assertEqual((d.so_tien, d.nguon_phat_sinh, d.yeu_cau_huy_tra_id, d.nguoi_lap_id, d.trang_thai),
                         (Decimal(6000000), 'HUY_DON', yc.pk, self.nv.pk, 'CHO_DUYET'))
        # Kế toán khác người lập mới được duyệt: NV bán hàng không duyệt được.
        self.assertEqual(self.client.post(f'{HOAN}/{d.pk}/duyet').status_code, 403)
        with self.assertRaises(PermissionDenied):
            ThanhToanCtrl(self.nv).duyetHoanTien(d.pk)
        self.client.force_login(self.mai)
        self.client.post(f'{HOAN}/{d.pk}/duyet')
        d.refresh_from_db()
        self.assertEqual((d.trang_thai, d.nguoi_duyet_id), ('DA_DUYET', self.mai.pk))
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'CHO_HOAN_TIEN')  # Chưa hoàn tiền thì chưa Hoàn tất (UC14 b7 c).
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(f'{HOAN}/{d.pk}/thuc-hien', {'ma_tham_chieu': 'HT-TC11-51', 'chung_tu': pdf()})
        d.refresh_from_db()
        yc.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual((d.trang_thai, yc.trang_thai, order.trang_thai_tt), ('DA_HOAN', 'HOAN_TAT', 'DA_HOAN'))
        self.assertEqual(GiaoDichThanhToan.objects.get(loai='HOAN').so_tien, Decimal(6000000))

    def test_chua_thu_duyet_huy_giai_phong_giu_va_cam_ket_yeu_cau_hoan_tat(self):
        order = self.dat_don('MUA_CHIU')
        kh = KhachHang.objects.get(pk=self.b.pk)
        cam_ket = kh.tinhCamKet()
        da_giu = {t.bien_the_id: t.ton_da_giu for t in TonKho.objects.filter(bien_the__in=[self.den, self.trang])}
        self.gui_huy(order)
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        kq = HauBanHangCtrl(self.nv).duyetYeuCau(yc.ma_yeu_cau)
        self.assertEqual((kq['yc'].trang_thai, kq['don'].trang_thai, kq['de_nghi']), ('HOAN_TAT', 'DA_HUY', None))
        self.assertEqual(kh.tinhCamKet(), cam_ket - order.tong_thanh_toan)  # Cam kết mua chịu giải phóng (dẫn xuất).
        for t in TonKho.objects.filter(bien_the__in=[self.den, self.trang]):
            self.assertEqual(t.ton_da_giu, da_giu[t.bien_the_id] - 50)
        self.assertFalse(DeNghiHoanTien.objects.filter(don_hang=order).exists())
        # Duyệt lặp (bấm hai lần / NV khác xử lý sau): dừng, không ghi lần hai.
        with self.assertRaisesMessage(LoiHauBanHang, 'Yêu cầu không còn ở trạng thái Chờ duyệt (đã được xử lý).'):
            HauBanHangCtrl(self.nv).duyetYeuCau(yc.ma_yeu_cau)
        self.assertEqual(order.ref_lich_su_trang_thai_don_don_hang.filter(trang_thai_moi='DA_HUY').count(), 1)

    def test_nut_huy_an_khi_dang_giao_va_gui_bi_chan(self):
        order = self.dat_don('MUA_CHIU')
        for trang_thai in ('DANG_GIAO', 'HOAN_THANH', 'DA_HUY'):
            with self.subTest(trang_thai=trang_thai):
                DonHang.objects.filter(pk=order.pk).update(trang_thai=trang_thai)  # Dàn dựng trạng thái đơn.
                self.client.force_login(self.b)
                page = self.client.get(f'/don-hang/{order.ma_don}')
                self.assertNotContains(page, 'Yêu cầu hủy đơn')
                self.assertNotContains(page, f'/don-hang/{order.ma_don}/yeu-cau')
                response = self.gui_huy(order)  # UC10 A1: không đủ điều kiện -> hiện lý do, không tạo yêu cầu.
                self.assertContains(response, 'Đơn đã bàn giao vận chuyển hoặc không còn được hủy (BR15).')
                self.assertFalse(YeuCauHuyTra.objects.filter(don_hang=order).exists())

    def test_a1_don_da_ban_giao_luc_duyet_chi_tu_choi_duoc(self):
        order = self.dat_don('MUA_CHIU')
        self.gui_huy(order)
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        DonHang.objects.filter(pk=order.pk).update(trang_thai='DANG_GIAO')  # Kho, giao hàng đi trước NV.
        self.client.force_login(self.nv)
        page = self.client.get(f'{NB01}/{yc.ma_yeu_cau}')
        self.assertContains(page, 'chọn Từ chối và nhập lý do (UC14 A1)')
        self.assertNotContains(page, f'action="{NB01}/{yc.ma_yeu_cau}/duyet"')
        response = self.client.post(f'{NB01}/{yc.ma_yeu_cau}/duyet')
        self.assertContains(response, 'chọn Từ chối và nhập lý do (UC14 A1)')
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'CHO_DUYET')

    def test_gui_lap_hai_lan_tra_ma_da_co(self):
        order = self.dat_don()
        self.gui_huy(order)
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        response = self.gui_huy(order, 'Gửi lại lần hai')  # UC10 A2.
        self.assertContains(response, f'Đơn đã có yêu cầu hủy {yc.ma_yeu_cau} (Chờ duyệt).', count=1)
        self.assertEqual(YeuCauHuyTra.objects.filter(don_hang=order).count(), 1)
        self.client.force_login(self.b)
        page = self.client.get(f'/don-hang/{order.ma_don}/yeu-cau')
        self.assertContains(page, f'Đơn đã có yêu cầu hủy {yc.ma_yeu_cau}')
        self.assertNotContains(page, '<button class="btn outline">Yêu cầu hủy đơn</button>')

    def test_tu_choi_bat_buoc_ly_do_don_khong_doi_roi_gui_lai_duoc(self):
        order = self.dat_don()
        self.gui_huy(order)
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        self.client.force_login(self.nv)
        response = self.client.post(f'{NB01}/{yc.ma_yeu_cau}/tu-choi', {'ly_do': ''})
        self.assertEqual(response.status_code, 200)  # Form báo lỗi trường bắt buộc, không đổi trạng thái.
        self.assertContains(response, 'id="tu-choi"')
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'CHO_DUYET')
        with self.assertRaisesMessage(LoiHauBanHang, 'Nhập lý do từ chối.'):
            HauBanHangCtrl(self.nv).tuChoiYeuCau(yc.ma_yeu_cau, '  ')
        with self.assertLogs('forme', 'INFO') as nhat_ky, self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(f'{NB01}/{yc.ma_yeu_cau}/tu-choi', {'ly_do': 'Hàng đã đóng gói xong'},
                                        follow=True)
        self.assertContains(response, f'Đã từ chối yêu cầu {yc.ma_yeu_cau}.', count=1)
        self.assertIn(f'UC14 A1 tu_choi ma_yeu_cau={yc.ma_yeu_cau}', ' '.join(nhat_ky.output))
        self.assertIn('ly_do=Hàng đã đóng gói xong', ' '.join(nhat_ky.output))
        yc.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual((yc.trang_thai, yc.ly_do, order.trang_thai), ('TU_CHOI', 'Khách đổi kế hoạch kinh doanh',
                                                                        'CHO_THANH_TOAN'))
        with self.assertRaisesMessage(LoiHauBanHang, 'không còn ở trạng thái Chờ duyệt'):
            HauBanHangCtrl(self.nv).duyetYeuCau(yc.ma_yeu_cau)
        # Yêu cầu bị từ chối giữ làm lịch sử; khách gửi được yêu cầu mới.
        self.gui_huy(order, 'Gửi lại sau khi bị từ chối')
        self.assertEqual(YeuCauHuyTra.objects.filter(don_hang=order).count(), 2)

    def test_uc21_b2_de_nghi_cua_yeu_cau_khong_vuot_nghia_vu_da_chot(self):
        order = self.dat_don()
        ThanhToanCtrl(self.mai).ghiThu((DON, order.pk), Decimal(6000000), 'FT-51-B2', phuongThuc='CHUYEN_KHOAN',
                                       ngayThu=timezone.localdate(), chungTu=pdf())
        self.gui_huy(order)
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        d = HauBanHangCtrl(self.nv).duyetYeuCau(yc.ma_yeu_cau)['de_nghi']
        self.assertEqual(HauBanHangCtrl.nghiaVuHoan(yc), Decimal(6000000))
        # Kế toán từ chối (UC21 A5): yêu cầu vẫn Chờ hoàn tiền để lập đề nghị mới (Hình 3.19).
        ThanhToanCtrl(self.mai).tuChoiHoanTien(d.pk, 'Sai số tài khoản')
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'CHO_HOAN_TIEN')
        self.client.force_login(self.nv)
        page = self.client.get(f'{NB01}/{yc.ma_yeu_cau}')
        self.assertContains(page, f'action="{NB01}/{yc.ma_yeu_cau}/lap-de-nghi-hoan"')
        self.assertContains(page, 'value="6000000"')  # Điền sẵn số còn phải đề nghị.
        # Danh sách NB-01: yêu cầu Chờ hoàn tiền có nút "Lập đề nghị hoàn" (người soát chốt 5.1-5.2 câu 6).
        self.assertContains(self.client.get(NB01), f'href="{NB01}/{yc.ma_yeu_cau}#lap-de-nghi-hoan">Lập đề nghị hoàn</a>')
        response = self.client.post(f'{NB01}/{yc.ma_yeu_cau}/lap-de-nghi-hoan', {'so_tien': 7000000})
        self.assertContains(response, 'không vượt nghĩa vụ hoàn còn lại 6.000.000 đ')
        self.client.post(f'{NB01}/{yc.ma_yeu_cau}/lap-de-nghi-hoan', {'so_tien': 6000000})
        moi = DeNghiHoanTien.objects.filter(yeu_cau_huy_tra=yc, trang_thai='CHO_DUYET').get()
        self.assertEqual((moi.so_tien, moi.nguon_phat_sinh), (Decimal(6000000), 'HUY_DON'))
        # Dàn dựng: khoản thu 1 đ về sau thời điểm hủy (nguồn THU_SAU_HUY, không thuộc yêu cầu) nên mức đơn còn hợp lệ,
        # và đề nghị thứ hai của cùng yêu cầu vượt nghĩa vụ đã chốt 6.000.000 đ: Kế toán duyệt bị chặn (UC21 b2).
        GiaoDichThanhToan.tao({'don_hang': order}, Decimal(1), 'THANH_CONG', ma_tham_chieu='FT-51-SAU-HUY',
                              phuong_thuc='CHUYEN_KHOAN')
        self.assertEqual(HauBanHangCtrl.nghiaVuHoan(yc), Decimal(6000000))
        thua =DeNghiHoanTien.objects.create(don_hang=order, yeu_cau_huy_tra=yc, nguon_phat_sinh='HUY_DON',
                                             so_tien=1, trang_thai='CHO_DUYET', nguoi_lap_id=self.nv.pk)
        with self.assertRaisesMessage(LoiThanhToan, f'Tổng đề nghị của yêu cầu {yc.ma_yeu_cau}'):
            ThanhToanCtrl(self.mai).duyetHoanTien(thua.pk)
        thua.refresh_from_db()
        self.assertEqual(thua.trang_thai, 'CHO_DUYET')

    def test_nghia_vu_hoan_tru_hoan_thanh_cong_khong_thuoc_yeu_cau(self):
        # Người soát chốt 5.1-5.2 câu 3: Σ THU Thành công trước lúc hủy, trừ HOAN Thành công nếu có (BR15).
        order = self.dat_don()
        ThanhToanCtrl(self.mai).ghiThu((DON, order.pk), Decimal(6000000), 'FT-51-NV', phuongThuc='CHUYEN_KHOAN',
                                       ngayThu=timezone.localdate(), chungTu=pdf())
        thu = GiaoDichThanhToan.objects.get(ma_tham_chieu='FT-51-NV')
        self.gui_huy(order)
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        d = HauBanHangCtrl(self.nv).duyetYeuCau(yc.ma_yeu_cau)['de_nghi']
        self.assertEqual(HauBanHangCtrl.nghiaVuHoan(yc), Decimal(6000000))
        # HOAN của chính yêu cầu không làm giảm nghĩa vụ (để kiểm Hoàn tất UC21 b5).
        GiaoDichThanhToan.objects.create(ma_tham_chieu='HT-51-YC', loai='HOAN', phuong_thuc='CHUYEN_KHOAN',
                                         so_tien=Decimal(2000000), trang_thai='THANH_CONG', thoi_diem=timezone.now(),
                                         de_nghi_hoan_tien=d, giao_dich_goc=thu)
        self.assertEqual(HauBanHangCtrl.nghiaVuHoan(yc), Decimal(6000000))
        # Dàn dựng: một HOAN Thành công của khoản thu đó theo đề nghị không thuộc yêu cầu -> nghĩa vụ giảm tương ứng.
        khac = DeNghiHoanTien.objects.create(don_hang=order, nguon_phat_sinh='NGOAI_LE', so_tien=Decimal(1000000),
                                             trang_thai='DA_HOAN', nguoi_lap_id=self.nv.pk)
        GiaoDichThanhToan.objects.create(ma_tham_chieu='HT-51-KHAC', loai='HOAN', phuong_thuc='CHUYEN_KHOAN',
                                         so_tien=Decimal(1000000), trang_thai='THANH_CONG', thoi_diem=timezone.now(),
                                         de_nghi_hoan_tien=khac, giao_dich_goc=thu)
        self.assertEqual(HauBanHangCtrl.nghiaVuHoan(yc), Decimal(5000000))

    def test_yeu_cau_cua_don_da_huy_qua_uc12_chi_tu_choi(self):
        # Người soát chốt 5.1-5.2 câu 1: không thêm nhánh; UC14 A1 -> NV chọn Từ chối, nhập lý do.
        order = self.dat_don()
        self.gui_huy(order)
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        DonHang.objects.filter(pk=order.pk).update(trang_thai='DA_HUY')  # Dàn dựng: đơn đã hủy qua UC12 trước khi duyệt.
        self.client.force_login(self.nv)
        page = self.client.get(f'{NB01}/{yc.ma_yeu_cau}')
        self.assertContains(page, 'Đơn đã hủy – chọn Từ chối')
        self.assertNotContains(page, f'action="{NB01}/{yc.ma_yeu_cau}/duyet"')
        self.assertContains(page, f'action="{NB01}/{yc.ma_yeu_cau}/tu-choi"')
        with self.assertRaisesMessage(LoiHauBanHang, 'chọn Từ chối và nhập lý do (UC14 A1)'):
            HauBanHangCtrl(self.nv).duyetYeuCau(yc.ma_yeu_cau)
        HauBanHangCtrl(self.nv).tuChoiYeuCau(yc.ma_yeu_cau, 'Đơn đã hủy theo xử lý ngoại lệ')
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'TU_CHOI')
        # Phía khách: đơn Đã hủy không hiện loại Hủy (UC10 b1).
        self.client.force_login(self.b)
        self.assertNotContains(self.client.get(f'/don-hang/{order.ma_don}'), 'Yêu cầu hủy đơn')

    def test_quyen(self):
        order = self.dat_don()
        self.gui_huy(order)
        yc = YeuCauHuyTra.objects.get(don_hang=order)
        khac = self.khach_khac()
        self.client.force_login(khac)
        self.assertEqual(self.client.get(f'/don-hang/{order.ma_don}/yeu-cau').status_code, 403)
        self.assertEqual(self.client.post(f'/don-hang/{order.ma_don}/yeu-cau', {'ly_do': 'x'}).status_code, 403)
        self.assertEqual(self.client.get('/don-hang/DH-KHONG-CO/yeu-cau').status_code, 404)
        for ten in ('kho', 'ketoan_mai', 'cuahangb'):
            with self.subTest(tai_khoan=ten):
                self.client.force_login(NguoiDung.objects.get(ten_dang_nhap=ten))
                self.assertEqual(self.client.get(NB01).status_code, 403)
                self.assertEqual(self.client.post(f'{NB01}/{yc.ma_yeu_cau}/duyet').status_code, 403)
                self.assertEqual(self.client.post(f'{NB01}/{yc.ma_yeu_cau}/tu-choi', {'ly_do': 'x'}).status_code, 403)
        with self.assertRaises(PermissionDenied):
            HauBanHangCtrl(self.b).duyetYeuCau(yc.ma_yeu_cau)
        with self.assertRaises(PermissionDenied):
            HauBanHangCtrl(self.nv).guiYeuCau(order.ma_don, 'HUY', 'NV không gửi thay khách')
        yc.refresh_from_db()
        self.assertEqual(yc.trang_thai, 'CHO_DUYET')
        self.client.force_login(self.nv)
        self.assertEqual(self.client.get(f'{NB01}/YC-KHONG-CO').status_code, 404)
        self.assertEqual(self.client.get(f'{NB01}/{yc.ma_yeu_cau}/duyet').status_code, 405)
