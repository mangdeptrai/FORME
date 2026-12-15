"""Lát 5.1-5.2, Bảng 4.37 (người soát chốt 5.1-5.2 câu 8): "duyệt yêu cầu hủy" (UC14) và "bàn giao vận chuyển" (UC13 b4)
chạy song song trên cùng một đơn Đã xuất kho có vận đơn vừa tạo, hai thread/kết nối PostgreSQL thật.
Mong đợi (BR15, UC10 b1, UC14 A1, UC14 b4): đúng một bên thành công, bên kia bị chặn; không có đơn vừa hủy (hoặc chờ
hoàn nhập) vừa Đang giao.
"""
import os
import secrets
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.db import close_old_connections, connection, connections, transaction
from django.test import TransactionTestCase

from m1_tai_khoan.models import KhachHang, NguoiDung
from m2_san_pham_gia_si.models import BienThe
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl
from m3_ban_hang.models import DonHang, GiuHang
from m4_kho_giao_hang.dieu_khien import GiaoHangCtrl, KhoCtrl, LoiGiaoHang
from m4_kho_giao_hang.models import PhieuNhap, VanDon
from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl, LoiHauBanHang
from m6_hau_ban_hang.models import YeuCauHuyTra


class DuyetHuyBanGiaoDongThoiTests(TransactionTestCase):
    VONG = 3

    def setUp(self):
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau', stdout=StringIO())
        self.kho = NguoiDung.objects.get(ten_dang_nhap='kho')
        self.nv = NguoiDung.objects.get(ten_dang_nhap='banhang')
        self.b = NguoiDung.objects.get(ten_dang_nhap='cuahangb')
        self.den = BienThe.objects.get(sku='AO-A-DEN-M')
        self.trang = BienThe.objects.get(sku='AO-A-TRANG-M')

    def don_co_van_don_va_yeu_cau(self, n):
        # Dàn dựng UC07, UC08 (thu đủ), UC16 xuất kho, UC13 b1–3 vận đơn vừa tạo; khách gửi yêu cầu hủy (UC10).
        BanHangCtrl(self.b).themGioHang(self.den.san_pham_id, {self.den.pk: 50, self.trang.pk: 50})
        dat = DatHangCtrl(self.b)
        order = dat.xacNhanDat(dat.lapDonNhap(self.b.pk, KhachHang.objects.get(pk=self.b.pk).layThongTinNhanHang(),
                                              'TRA_TRUOC'))
        GiaoDichThanhToan.tao({'don_hang': order}, order.tong_thanh_toan, 'THANH_CONG', ma_tham_chieu=f'GD-DT-{n}',
                              phuong_thuc='ONLINE')
        DonHang.objects.filter(pk=order.pk).update(trang_thai='SAN_SANG_XUAT', trang_thai_tt='DA_THU_DU',
                                                   han_giu_hang=None)
        GiuHang.objects.filter(don_hang=order).update(het_han_luc=None)
        kho = KhoCtrl(self.kho)
        kho.batDauChuanBi(order.pk)
        kho.xacNhanXuat(order.pk, [{'sku': self.den.sku, 'so_luong': 50}, {'sku': self.trang.sku, 'so_luong': 50}])
        GiaoHangCtrl(self.nv).taoVanDonThuCong(order.pk, f'VD-DT-{n}')
        yc, _ = HauBanHangCtrl(self.b).guiYeuCau(order.ma_don, 'HUY', 'Khách hủy trước khi giao')
        return DonHang.objects.get(pk=order.pk), yc

    def dua(self, order, yc, xep_hang=None):
        # xep_hang=None: hai thread chờ barrier rồi chạy tự do. xep_hang=('duyet', 'ban_giao') hoặc ngược lại: kết nối
        # chính giữ khóa dòng đơn, hai thread lần lượt vào hàng chờ khóa đó theo thứ tự cho trước (hàng chờ khóa dòng
        # PostgreSQL là FIFO), rồi nhả khóa: cả hai giao dịch chạy song song thật, bên đứng trước lấy khóa trước.
        barrier = threading.Barrier(2, timeout=20)

        def worker(viec):
            close_old_connections()
            pid = None
            try:
                with connections['default'].cursor() as cursor:
                    cursor.execute("SET lock_timeout = '15s'")
                    cursor.execute("SET statement_timeout = '25s'")
                    cursor.execute('SELECT pg_backend_pid()')
                    pid = cursor.fetchone()[0]
                nv = NguoiDung.objects.get(pk=self.nv.pk)
                if xep_hang is None:
                    barrier.wait()
                if viec == 'duyet':
                    HauBanHangCtrl(nv).duyetYeuCau(yc.ma_yeu_cau)
                else:
                    GiaoHangCtrl(nv).banGiao(order.pk)
                return (viec, 'OK', pid)
            except (LoiHauBanHang, LoiGiaoHang):
                return (viec, 'CHAN', pid)
            except Exception as exc:
                return (viec, f'{type(exc).__name__}: {exc}', pid)
            finally:
                connections.close_all()

        def cho_khoa(so):
            # Đợi tới khi đúng `so` backend đang chờ khóa (pg_stat_activity chụp theo giao dịch: xóa ảnh chụp mỗi lần).
            het = time.monotonic() + 20
            with connection.cursor() as cursor:
                while time.monotonic() < het:
                    cursor.execute('SELECT pg_stat_clear_snapshot()')
                    cursor.execute("SELECT count(*) FROM pg_stat_activity WHERE datname = current_database() "
                                   "AND wait_event_type = 'Lock'")
                    if cursor.fetchone()[0] >= so:
                        return
                    time.sleep(0.05)
            self.fail(f'Không thấy {so} giao dịch chờ khóa đơn')

        with ThreadPoolExecutor(max_workers=2) as pool:
            if xep_hang is None:
                futures = [pool.submit(worker, v) for v in ('duyet', 'ban_giao')]
            else:
                with transaction.atomic():
                    DonHang.objects.select_for_update().get(pk=order.pk)
                    futures = []
                    for i, viec in enumerate(xep_hang, start=1):
                        futures.append(pool.submit(worker, viec))
                        cho_khoa(i)
            ket_qua = [f.result(timeout=50) for f in futures]
        self.assertEqual(len({r[2] for r in ket_qua}), 2, 'Hai thread phải dùng backend PostgreSQL khác nhau')
        return {r[0]: r[1] for r in ket_qua}

    def kiem_ket_qua(self, order, yc, ket_qua):
        self.assertCountEqual(ket_qua.values(), ['OK', 'CHAN'], ket_qua)
        order.refresh_from_db()
        yc.refresh_from_db()
        van_don = VanDon.objects.get(don_hang=order)
        if ket_qua['duyet'] == 'OK':
            # Duyệt trước: lệnh hoàn nhập, đơn giữ Đã xuất chờ kho; bàn giao bị chặn (BR15).
            self.assertEqual((order.trang_thai, yc.trang_thai), ('DA_XUAT', 'CHO_NHAN_HANG'))
            self.assertIsNone(van_don.ngay_ban_giao)
            self.assertTrue(PhieuNhap.objects.filter(yeu_cau_huy_tra=yc, loai='HOAN_NHAP').exists())
        else:
            # Bàn giao trước: yêu cầu vẫn Chờ duyệt, NV chỉ còn Từ chối (UC14 A1).
            self.assertEqual((order.trang_thai, yc.trang_thai), ('DANG_GIAO', 'CHO_DUYET'))
            self.assertFalse(PhieuNhap.objects.filter(yeu_cau_huy_tra=yc).exists())
        # Không có đơn vừa hủy/chờ hoàn nhập vừa Đang giao.
        self.assertFalse(order.trang_thai == 'DANG_GIAO' and yc.trang_thai != 'CHO_DUYET')
        self.assertNotEqual(order.trang_thai, 'DA_HUY')
        return 'duyet' if ket_qua['duyet'] == 'OK' else 'ban_giao'

    def test_duyet_dung_truoc_trong_hang_cho_khoa_ban_giao_bi_chan(self):
        for n in range(self.VONG):
            with self.subTest(vong=n + 1):
                order, yc = self.don_co_van_don_va_yeu_cau(f'D{n}')
                self.assertEqual(self.kiem_ket_qua(order, yc, self.dua(order, yc, ('duyet', 'ban_giao'))), 'duyet')

    def test_ban_giao_dung_truoc_trong_hang_cho_khoa_duyet_bi_chan(self):
        for n in range(self.VONG):
            with self.subTest(vong=n + 1):
                order, yc = self.don_co_van_don_va_yeu_cau(f'B{n}')
                self.assertEqual(self.kiem_ket_qua(order, yc, self.dua(order, yc, ('ban_giao', 'duyet'))), 'ban_giao')

    def test_chay_tu_do_dung_mot_ben_thanh_cong(self):
        thang = [self.kiem_ket_qua(*od, self.dua(*od)) for od in
                 (self.don_co_van_don_va_yeu_cau(f'T{n}') for n in range(self.VONG))]
        print('\n' f'[test_52_dong_thoi] chạy tự do, bên thắng mỗi vòng: {thang}')
