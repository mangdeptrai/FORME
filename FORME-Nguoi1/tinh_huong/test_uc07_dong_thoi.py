"""Lát 2.5: UC07 đặt hàng đồng thời – TC06, TC07. Hai luồng thật, PostgreSQL, TransactionTestCase."""
import threading
from copy import deepcopy

from django.db import connection
from django.test import TransactionTestCase

from m1_tai_khoan.models import KhachHang
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl, LoiHanMuc, LoiThieuTon
from m3_ban_hang.models import DonHang
from m4_kho_giao_hang.models import TonKho
from .ho_tro_nguoi2 import bt, nap_mau, nguoi, tao_khach


def chay_song_song(cac_viec):
    rao = threading.Barrier(len(cac_viec))
    ket_qua = [None] * len(cac_viec)

    def chay(i, viec):
        try:
            rao.wait()
            ket_qua[i] = viec()
        except Exception as exc:  # thu kết quả để test kiểm
            ket_qua[i] = exc
        finally:
            connection.close()

    luong = [threading.Thread(target=chay, args=(i, v)) for i, v in enumerate(cac_viec)]
    for t in luong:
        t.start()
    for t in luong:
        t.join()
    return ket_qua


class UC07DongThoiTests(TransactionTestCase):
    def setUp(self):
        nap_mau()

    def test_tc06_hai_khach_dat_vuot_ton_mot_sku(self):
        # TC06: "Chỉ đơn đến trước được giữ hàng; tồn khả dụng không âm."
        TonKho.objects.filter(bien_the=bt('AO-A-DEN-M')).update(ton_thuc_te=60, ton_da_giu=0)
        b, c = nguoi('cuahangb'), tao_khach('cuahangc')
        cac_nhap = []
        for user in (b, c):
            BanHangCtrl(user).themVaoGio({bt('AO-A-DEN-M').pk: '50'})
            khach = KhachHang.objects.get(pk=user.pk)
            cac_nhap.append((user, DatHangCtrl(user).lapDonNhap(khach.pk, khach.layThongTinNhanHang(), 'TRA_TRUOC')))
        so_don = DonHang.objects.count()
        kq = chay_song_song([lambda u=u, n=n: DatHangCtrl(u).xacNhanDat(n) for u, n in cac_nhap])
        self.assertEqual(sum(isinstance(r, DonHang) for r in kq), 1, kq)
        self.assertEqual(sum(isinstance(r, LoiThieuTon) for r in kq), 1, kq)
        self.assertEqual(DonHang.objects.count(), so_don + 1)
        ton = TonKho.objects.get(bien_the=bt('AO-A-DEN-M'))
        self.assertEqual((ton.ton_da_giu, ton.tonKhaDung()), (50, 10))

    def test_tc07_hai_don_mua_chiu_cung_khach(self):
        # TC07: "Xử lý lần lượt theo khóa hồ sơ tín dụng; không chấp nhận cả hai nếu tổng vượt hạn mức."
        b = nguoi('cuahangb')
        khach = KhachHang.objects.get(pk=b.pk)
        BanHangCtrl(b).themVaoGio({bt('AO-A-DEN-M').pk: '50', bt('AO-A-TRANG-M').pk: '50'})
        n1 = DatHangCtrl(b).lapDonNhap(khach.pk, khach.layThongTinNhanHang(), 'MUA_CHIU')  # 10.820.000
        n2 = deepcopy(n1)
        kq = chay_song_song([lambda: DatHangCtrl(b).xacNhanDat(n1), lambda: DatHangCtrl(b).xacNhanDat(n2)])
        self.assertEqual(sum(isinstance(r, DonHang) for r in kq), 1, kq)
        self.assertEqual(sum(isinstance(r, LoiHanMuc) for r in kq), 1, kq)
        self.assertLessEqual(khach.tinhDuNo() + khach.tinhCamKet(), 20000000)
