"""UC21 / Hình 3.15; BR13, BR15; Q2. Bảng PL.1:
TC11: Khách đã chuyển 6 triệu cho đơn 10 triệu rồi đơn bị hủy -> NV lập đề nghị hoàn 6 triệu; Kế toán khác người lập mới
được duyệt.
TC15: Hoàn qua cổng không nhận được kết quả -> Giao dịch HOAN Chờ xác minh; không cho hoàn lại đến khi đối soát xác nhận chưa
hoàn.
TC30: Đã thu 1.000.000 đ; đề nghị A 600.000 đ đã hoàn 400.000 đ; đề nghị B 400.000 đ -> Tổng nghĩa vụ A + B = 1.000.000 đ;
B hợp lệ. Không cộng lại 400.000 đ HOAN của A. Phần A còn thực hiện tối đa 200.000 đ.
"""
import shutil
import tempfile
from decimal import Decimal
from io import StringIO
from pathlib import Path

from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone

from gia_lap.cong_thanh_toan import CongThanhToanGiaLap
from m1_tai_khoan.models import NguoiDung, NhanVien
from m3_ban_hang.dieu_khien import DatHangCtrl
from m3_ban_hang.models import DonHang
from m5_tai_chinh_cong_no.dieu_khien import DON, LoiThanhToan, ThanhToanCtrl
from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
from m6_hau_ban_hang.models import DeNghiHoanTien
from .test_uc08_thanh_toan import CoSoThanhToan
from .test_uc12_ngoai_le import GIU_NGAN, NB01
from .test_uc19_ghi_thu import pdf

URL = '/noi-bo/tai-chinh/hoan-tien'


class UC21Tests(CoSoThanhToan):
    def setUp(self):
        super().setUp()
        self.nv = NguoiDung.objects.get(ten_dang_nhap='banhang')
        self.mai = NguoiDung.objects.get(ten_dang_nhap='ketoan_mai')
        self.ha = NguoiDung.objects.get(ten_dang_nhap='ketoan_ha')
        self.thu_muc = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.thu_muc, ignore_errors=True)
        cai_dat = override_settings(THU_MUC_CHUNG_TU=self.thu_muc)
        cai_dat.enable()
        self.addCleanup(cai_dat.disable)
        CongThanhToanGiaLap.datCheDoHoan('THANH_CONG')
        self.addCleanup(CongThanhToanGiaLap.datCheDoHoan, 'THANH_CONG')

    def don_ngoai_le(self):
        with override_settings(BANSI=GIU_NGAN):
            order = self.dat_don()
        call_command('tac_vu_dinh_ky', '--viec', 'het_han_giu_hang', stdout=StringIO())
        order.refresh_from_db()
        return order

    def huy(self, order):
        self.client.force_login(self.nv)
        self.client.post(f'{NB01}/{order.ma_don}/huy', {'ly_do': 'Khách hủy'})
        order.refresh_from_db()
        self.assertEqual(order.trang_thai, 'DA_HUY')

    def lap_de_nghi(self, order, so_tien, nguon):
        self.client.force_login(self.nv)
        self.client.post(f'{NB01}/{order.ma_don}/lap-de-nghi-hoan', {'so_tien': so_tien, 'nguon_phat_sinh': nguon})
        return DeNghiHoanTien.objects.filter(don_hang=order).latest('pk')

    def test_tc11_thu_6_trieu_huy_lap_de_nghi_ke_toan_khac_nguoi_lap_duyet_hoan_thu_cong(self):
        order = self.don_ngoai_le()
        ThanhToanCtrl(self.mai).ghiThu((DON, order.pk), Decimal(6000000), 'FT-TC11', phuongThuc='CHUYEN_KHOAN',
                                       ngayThu=timezone.localdate(), chungTu=pdf())
        self.huy(order)
        self.assertEqual(DatHangCtrl.tienChoHoan(order), Decimal(6000000))
        de_nghi = self.lap_de_nghi(order, 6000000, 'NGOAI_LE')
        self.assertEqual((de_nghi.so_tien, de_nghi.trang_thai, de_nghi.nguoi_lap_id), (Decimal(6000000), 'CHO_DUYET',
                                                                                      self.nv.pk))
        # NB-03 danh sách đề nghị (menu "Đề nghị hoàn tiền" là link thật).
        self.client.force_login(self.mai)
        page = self.client.get(URL)
        self.assertContains(page, 'href="/noi-bo/tai-chinh/hoan-tien" data-menu="hoan_tien"')
        self.assertContains(page, f'#{de_nghi.pk}')
        chi_tiet = self.client.get(f'{URL}/{de_nghi.pk}')
        self.assertContains(chi_tiet, 'FT-TC11')  # b1: các giao dịch thu gốc.
        # A1: NV bán hàng (không phải Kế toán) không duyệt được.
        self.client.force_login(self.nv)
        self.assertEqual(self.client.post(f'{URL}/{de_nghi.pk}/duyet').status_code, 403)
        with self.assertRaises(PermissionDenied):
            ThanhToanCtrl(self.nv).duyetHoanTien(de_nghi.pk)
        # Kế toán khác người lập duyệt được: ghi người và thời điểm duyệt.
        self.client.force_login(self.mai)
        response = self.client.post(f'{URL}/{de_nghi.pk}/duyet', follow=True)
        self.assertContains(response, f'Đã duyệt đề nghị hoàn tiền #{de_nghi.pk}.', count=1)
        de_nghi.refresh_from_db()
        self.assertEqual((de_nghi.trang_thai, de_nghi.nguoi_duyet_id), ('DA_DUYET', self.mai.pk))
        self.assertIsNotNone(de_nghi.ngay_duyet)
        # A5: không từ chối đề nghị Đã duyệt.
        response = self.client.post(f'{URL}/{de_nghi.pk}/tu-choi', {'ly_do': 'Thử'})
        self.assertContains(response, 'Chỉ từ chối đề nghị đang Chờ duyệt (UC21 A5).')
        # b4: thu gốc chuyển khoản -> Kế toán nhập mã tham chiếu và chứng từ.
        response = self.client.post(f'{URL}/{de_nghi.pk}/thuc-hien', {'ma_tham_chieu': 'HT-TAY-1'})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(GiaoDichThanhToan.objects.filter(loai='HOAN').exists())
        self.client.post(f'{URL}/{de_nghi.pk}/thuc-hien', {'ma_tham_chieu': 'HT-TAY-1', 'chung_tu': pdf()})
        hoan = GiaoDichThanhToan.objects.get(loai='HOAN')
        self.assertEqual((hoan.so_tien, hoan.trang_thai, hoan.phuong_thuc, hoan.giao_dich_goc.ma_tham_chieu,
                          hoan.de_nghi_hoan_tien_id, hoan.nguoi_xac_nhan_id),
                         (Decimal(6000000), 'THANH_CONG', 'CHUYEN_KHOAN', 'FT-TC11', de_nghi.pk, self.mai.pk))
        de_nghi.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual((de_nghi.trang_thai, order.trang_thai_tt, order.trang_thai), ('DA_HOAN', 'DA_HOAN', 'DA_HUY'))
        # Thực hiện lần nữa: không còn phần được hoàn, không tạo HOAN thứ hai.
        response = self.client.post(f'{URL}/{de_nghi.pk}/thuc-hien', {'ma_tham_chieu': 'HT-TAY-2', 'chung_tu': pdf()})
        self.assertContains(response, 'Chỉ thực hiện hoàn cho đề nghị Đã duyệt.')
        self.assertEqual(GiaoDichThanhToan.objects.filter(loai='HOAN').count(), 1)

    def test_a1_nguoi_lap_tu_duyet_bi_chan_ck_tach_nhiem(self):
        order = self.dat_don()
        DonHang.objects.filter(pk=order.pk).update(trang_thai='DA_HUY')
        GiaoDichThanhToan.tao({'don_hang': order}, Decimal(1000000), 'THANH_CONG', ma_tham_chieu='FT-A1',
                              phuong_thuc='CHUYEN_KHOAN')
        # Dàn dựng đề nghị do chính Kế toán Mai lập (người lập là người thực hiện thao tác – UC21 mô tả).
        de_nghi = DeNghiHoanTien.objects.create(don_hang=order, nguon_phat_sinh='THU_SAU_HUY', so_tien=1000000,
                                                trang_thai='CHO_DUYET', nguoi_lap=NhanVien.objects.get(pk=self.mai.pk))
        self.client.force_login(self.mai)
        self.assertContains(self.client.get(f'{URL}/{de_nghi.pk}'), 'người duyệt phải khác người lập (UC21 A1)')
        response = self.client.post(f'{URL}/{de_nghi.pk}/duyet')
        self.assertContains(response, 'Người duyệt phải khác người lập đề nghị (UC21 A1).')
        de_nghi.refresh_from_db()
        self.assertEqual((de_nghi.trang_thai, de_nghi.nguoi_duyet_id), ('CHO_DUYET', None))
        ThanhToanCtrl(self.ha).duyetHoanTien(de_nghi.pk)
        de_nghi.refresh_from_db()
        self.assertEqual((de_nghi.trang_thai, de_nghi.nguoi_duyet_id), ('DA_DUYET', self.ha.pk))

    def test_tc30_dung_tung_con_so(self):
        order = self.dat_don()
        DonHang.objects.filter(pk=order.pk).update(trang_thai='DA_HUY')
        thu = GiaoDichThanhToan.tao({'don_hang': order}, Decimal(1000000), 'THANH_CONG', ma_tham_chieu='FT-TC30',
                                    phuong_thuc='CHUYEN_KHOAN')
        nv = NhanVien.objects.get(pk=self.nv.pk)
        a = DeNghiHoanTien.objects.create(don_hang=order, nguon_phat_sinh='THU_SAU_HUY', so_tien=600000,
                                          trang_thai='DA_DUYET', nguoi_lap=nv,
                                          nguoi_duyet=NhanVien.objects.get(pk=self.ha.pk), ngay_duyet=timezone.now())
        GiaoDichThanhToan.objects.create(ma_tham_chieu='HT-A-1', loai='HOAN', phuong_thuc='CHUYEN_KHOAN',
                                         so_tien=400000, trang_thai='THANH_CONG', de_nghi_hoan_tien=a,
                                         giao_dich_goc=thu, thoi_diem=timezone.now())
        b = DeNghiHoanTien.objects.create(don_hang=order, nguon_phat_sinh='THU_SAU_HUY', so_tien=400000,
                                          trang_thai='CHO_DUYET', nguoi_lap=nv)
        ctrl = ThanhToanCtrl(self.mai)
        # Tổng nghĩa vụ A + B = 1.000.000 (không cộng lại 400.000 HOAN của A) -> B hợp lệ.
        self.assertEqual(ThanhToanCtrl.tongNghiaVu(order), Decimal(1000000))
        ctrl.duyetHoanTien(b.pk)
        b.refresh_from_db()
        self.assertEqual(b.trang_thai, 'DA_DUYET')
        # Phần A còn thực hiện tối đa 200.000.
        xem = ctrl.xemDeNghiHoan(a.pk)
        self.assertEqual((xem['con_duoc_hoan'], xem['so_tien_tiep'], xem['cac_goc'][0]['con']),
                         (Decimal(200000), Decimal(200000), Decimal(600000)))
        hoan_a = ctrl.thucHienHoan(a.pk, maThamChieu='HT-A-2', chungTu=pdf())
        self.assertEqual((hoan_a.so_tien, hoan_a.trang_thai), (Decimal(200000), 'THANH_CONG'))
        hoan_b = ctrl.thucHienHoan(b.pk, maThamChieu='HT-B-1', chungTu=pdf())
        self.assertEqual(hoan_b.so_tien, Decimal(400000))
        a.refresh_from_db()
        b.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual((a.trang_thai, b.trang_thai, order.trang_thai_tt), ('DA_HOAN', 'DA_HOAN', 'DA_HOAN'))
        self.assertEqual(ThanhToanCtrl.daHoanTheoGoc(thu), Decimal(1000000))
        # Đề nghị thêm 1 đồng vượt tổng đã thu -> A1 chặn khi duyệt.
        c = DeNghiHoanTien.objects.create(don_hang=order, nguon_phat_sinh='THU_SAU_HUY', so_tien=1,
                                          trang_thai='CHO_DUYET', nguoi_lap=nv)
        with self.assertRaisesMessage(LoiThanhToan, 'vượt tổng đã thu'), \
                self.assertLogs('forme', level='WARNING') as nhat_ky:
            ctrl.duyetHoanTien(c.pk)
        self.assertIn(f'UC21 A1 vuot_muc ma_don={order.ma_don} de_nghi={c.pk}', nhat_ky.output[0])
        c.refresh_from_db()
        self.assertEqual(c.trang_thai, 'CHO_DUYET')
        # A5: từ chối đề nghị Chờ duyệt có lý do.
        ctrl.tuChoiHoanTien(c.pk, 'Vượt số đã thu')
        c.refresh_from_db()
        self.assertEqual(c.trang_thai, 'TU_CHOI')

    def test_a1_vuot_muc_hien_canh_bao_a5_bat_buoc_ly_do(self):
        # Người soát chốt 08/12/2026: "còn được hoàn" dẫn xuất lúc hiển thị; Chờ duyệt vượt mức hiện dòng cảnh báo ở
        # NB-03 và chi tiết đơn NB-01. Lý do từ chối bắt buộc, chỉ ghi nhật ký.
        order = self.dat_don()
        DonHang.objects.filter(pk=order.pk).update(trang_thai='DA_HUY')
        GiaoDichThanhToan.tao({'don_hang': order}, Decimal(1000000), 'THANH_CONG', ma_tham_chieu='FT-VM',
                              phuong_thuc='CHUYEN_KHOAN')
        nv = NhanVien.objects.get(pk=self.nv.pk)
        a = DeNghiHoanTien.objects.create(don_hang=order, nguon_phat_sinh='THU_SAU_HUY', so_tien=600000,
                                          trang_thai='CHO_DUYET', nguoi_lap=nv)
        CHU = 'Vượt mức được hoàn – cần NV lập xem lại'
        self.client.force_login(self.mai)
        self.assertNotContains(self.client.get(URL), CHU)
        b = DeNghiHoanTien.objects.create(don_hang=order, nguon_phat_sinh='THU_SAU_HUY', so_tien=600000,
                                          trang_thai='CHO_DUYET', nguoi_lap=nv)
        self.assertContains(self.client.get(URL), CHU, count=2)
        self.assertContains(self.client.get(f'{URL}/{a.pk}'), CHU)
        self.client.force_login(self.nv)
        self.assertContains(self.client.get(f'{NB01}/{order.ma_don}'), CHU, count=2)
        # A5: lý do rỗng -> báo lỗi, không đổi trạng thái; có lý do -> Từ chối, lý do vào nhật ký.
        self.client.force_login(self.mai)
        response = self.client.post(f'{URL}/{b.pk}/tu-choi', {'ly_do': '  '})
        self.assertEqual(response.status_code, 200)
        with self.assertRaisesMessage(LoiThanhToan, 'Nhập lý do từ chối.'):
            ThanhToanCtrl(self.mai).tuChoiHoanTien(b.pk, '')
        b.refresh_from_db()
        self.assertEqual(b.trang_thai, 'CHO_DUYET')
        with self.assertLogs('forme', 'INFO') as nhat_ky, self.captureOnCommitCallbacks(execute=True):
            self.client.post(f'{URL}/{b.pk}/tu-choi', {'ly_do': 'Lập trùng'})
        b.refresh_from_db()
        self.assertEqual(b.trang_thai, 'TU_CHOI')
        self.assertIn(f'UC21 A5 tu_choi de_nghi={b.pk} nguoi={self.mai.pk} ly_do=Lập trùng', ' '.join(nhat_ky.output))
        # Còn A trong mức: hết cảnh báo, duyệt được.
        self.assertNotContains(self.client.get(URL), CHU)
        ThanhToanCtrl(self.ha).duyetHoanTien(a.pk)

    def don_huy_co_thu_online(self):
        # TC13: thanh toán online về sau khi đơn đã hủy -> THU_SAU_HUY 10.820.000.
        order = self.don_ngoai_le()
        ma, _ = self.bat_dau_thanh_toan(order)
        self.huy(order)
        self.gui_ket_qua(ma, 10820000)
        de_nghi = self.lap_de_nghi(order, 10820000, 'THU_SAU_HUY')
        ThanhToanCtrl(self.mai).duyetHoanTien(de_nghi.pk)
        return order, de_nghi

    def test_tc15_khong_nhan_ket_qua_cho_xac_minh_doi_soat_roi_thu_lai(self):
        order, de_nghi = self.don_huy_co_thu_online()
        CongThanhToanGiaLap.datCheDoHoan('KHONG_PHAN_HOI')
        self.client.force_login(self.mai)
        response = self.client.post(f'{URL}/{de_nghi.pk}/thuc-hien', follow=True)
        self.assertContains(response, 'chưa nhận được kết quả – chờ đối soát')
        hoan = GiaoDichThanhToan.objects.get(loai='HOAN')
        self.assertEqual((hoan.trang_thai, hoan.phuong_thuc, hoan.so_tien), ('CHO_XAC_MINH', 'ONLINE', Decimal(10820000)))
        # TC15: không cho hoàn lại khi chưa đối soát.
        response = self.client.post(f'{URL}/{de_nghi.pk}/thuc-hien')
        self.assertContains(response, 'Có giao dịch hoàn đang chờ xác minh.')
        self.assertEqual(GiaoDichThanhToan.objects.filter(loai='HOAN').count(), 1)
        # Đối soát: cổng xác nhận chưa hoàn -> THAT_BAI; đề nghị vẫn Đã duyệt; thử lại được.
        out = StringIO()
        call_command('tac_vu_dinh_ky', '--viec', 'doi_soat_cong', stdout=out)
        self.assertIn('doi_soat_cong: 1', out.getvalue())
        hoan.refresh_from_db()
        de_nghi.refresh_from_db()
        self.assertEqual((hoan.trang_thai, de_nghi.trang_thai), ('THAT_BAI', 'DA_DUYET'))
        # Lần thử lại không phản hồi, rồi phía cổng thực ra đã hoàn -> đối soát ghi Thành công.
        self.client.post(f'{URL}/{de_nghi.pk}/thuc-hien')
        hoan2 = GiaoDichThanhToan.objects.filter(loai='HOAN').latest('pk')
        self.assertEqual(hoan2.trang_thai, 'CHO_XAC_MINH')
        self.assertContains(self.client.get('/gia-lap/cong-thanh-toan/hoan-tien'), hoan2.ma_tham_chieu)
        self.client.post('/gia-lap/cong-thanh-toan/hoan-tien', {'maGD': hoan2.ma_tham_chieu})  # "Cổng đã hoàn".
        call_command('tac_vu_dinh_ky', '--viec', 'doi_soat_cong', stdout=StringIO())
        hoan2.refresh_from_db()
        de_nghi.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual((hoan2.trang_thai, de_nghi.trang_thai, order.trang_thai_tt),
                         ('THANH_CONG', 'DA_HOAN', 'DA_HOAN'))
        self.assertEqual(GiaoDichThanhToan.objects.filter(loai='HOAN', trang_thai='THANH_CONG').count(), 1)

    def test_a2_cong_tu_choi_that_bai_de_nghi_giu_da_duyet_thu_lai(self):
        order, de_nghi = self.don_huy_co_thu_online()
        self.client.force_login(self.mai)
        self.client.post('/gia-lap/cong-thanh-toan/hoan-tien', {'che_do': 'TU_CHOI'})
        response = self.client.post(f'{URL}/{de_nghi.pk}/thuc-hien', follow=True)
        self.assertContains(response, 'thất bại – cổng từ chối, có thể thử lại')
        de_nghi.refresh_from_db()
        self.assertEqual(de_nghi.trang_thai, 'DA_DUYET')
        self.assertEqual(GiaoDichThanhToan.objects.get(loai='HOAN').trang_thai, 'THAT_BAI')
        self.client.post('/gia-lap/cong-thanh-toan/hoan-tien', {'che_do': 'THANH_CONG'})
        self.client.post(f'{URL}/{de_nghi.pk}/thuc-hien')
        de_nghi.refresh_from_db()
        self.assertEqual(de_nghi.trang_thai, 'DA_HOAN')
        # Mỗi lần thử lại tạo HOAN mới; lần trước giữ làm lịch sử (b5).
        self.assertEqual(sorted(GiaoDichThanhToan.objects.filter(loai='HOAN').values_list('trang_thai', flat=True)),
                         ['THANH_CONG', 'THAT_BAI'])
        # Kết quả cổng gửi lại cho HOAN đã thành công: trả kết quả cũ, không ghi lần hai.
        hoan = GiaoDichThanhToan.objects.get(loai='HOAN', trang_thai='THANH_CONG')
        from tich_hop.cong_thanh_toan import CongThanhToanAdapter
        kq = ThanhToanCtrl().xuLyKetQuaHoan(hoan.ma_tham_chieu, '10820000',
                                            CongThanhToanAdapter.kyDuLieu(hoan.ma_tham_chieu, '10820000', 'THANH_CONG'),
                                            ketQua='THANH_CONG')
        self.assertTrue(kq['lap_lai'])

    def test_quyen_nv_kho_ban_hang_403(self):
        for ten in ('kho', 'banhang', 'cuahangb'):
            with self.subTest(tai_khoan=ten):
                self.client.force_login(NguoiDung.objects.get(ten_dang_nhap=ten))
                self.assertEqual(self.client.get(URL).status_code, 403)
        self.client.force_login(self.mai)
        self.assertEqual(self.client.get(f'{URL}/999999').status_code, 404)
        self.assertEqual(self.client.get(f'{URL}/1/duyet').status_code, 405)
