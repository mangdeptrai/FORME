"""Lát2.5, Bảng PL.1: TC06/TC07, 5 vòng mỗi test, hai thread/kết nối PostgreSQL thật.
TC06: Chỉ đơn đến trước được giữ hàng; tồn khả dụng không âm.
TC07: Xử lý lần lượt theo khóa hồ sơ tín dụng; không chấp nhận cả hai nếu tổng vượt hạn mức.
"""
import os
import secrets
import threading
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.db import connections, close_old_connections
from django.test import TransactionTestCase

from m1_tai_khoan.models import KhachHang, NguoiDung
from m2_san_pham_gia_si.models import SanPham, BienThe, ChinhSachHang, HangKhachHang
from m3_ban_hang.models import DonHang, GiuHang
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl, KhongDuHanMuc, ThieuTonKho
from m4_kho_giao_hang.models import TonKho


class DatHangDongThoiTests(TransactionTestCase):
    VONG = 5

    def setUp(self):
        with patch.dict(os.environ,{'MAT_KHAU_DEMO':secrets.token_urlsafe(24)}):
            call_command('nap_du_lieu_mau',stdout=StringIO())
        self.sp = SanPham.objects.get(ma_san_pham='AO-A')
        self.hang = HangKhachHang.objects.get(ma_hang='BAC')

    def customer(self,key):
        kh = KhachHang(ten_dang_nhap=key,ho_ten='Khách kiểm thử đồng thời',ten_cua_hang=key,
            ma_khach_hang='KH-'+key,dia_chi='Địa chỉ kiểm thử',hang_khach_hang=self.hang,
            trang_thai='HOAT_DONG',so_lan_sai=0,khoa_den=None,phai_doi_mat_khau=False,
            email=None,so_dien_thoai=None,ma_so_thue=None,ngay_xet_hang=None)
        kh.set_unusable_password()  # Fixture không đăng nhập, không lưu mật khẩu rõ/hash vào bằng chứng.
        kh.save()
        return kh

    def sku(self,key,qty):
        bt = BienThe.objects.create(san_pham=self.sp,sku=key,mau_sac=key,kich_thuoc='M',trang_thai='DANG_BAN')
        TonKho.objects.create(bien_the=bt,ton_thuc_te=qty,ton_da_giu=0,gia_von_binh_quan=70000)
        return bt

    def draft(self,user,bt,method):
        BanHangCtrl(user).themGioHang(self.sp.pk,{bt.pk:50})
        info = user.layThongTinNhanHang()
        info['sdt_nhan']='0987000000'
        return DatHangCtrl(user).lapDonNhap(user.pk,info,method)

    def race(self,users,drafts):
        barrier = threading.Barrier(2,timeout=20)
        def worker(user_id,draft):
            close_old_connections()
            pid = None
            try:
                conn = connections['default']
                with conn.cursor() as cursor:
                    cursor.execute("SET lock_timeout = '15s'")
                    cursor.execute("SET statement_timeout = '25s'")
                    cursor.execute('SELECT pg_backend_pid(),current_database()')
                    pid,db = cursor.fetchone()
                self.assertEqual(db,connections.databases['default']['NAME'])
                user = NguoiDung.objects.get(pk=user_id)
                barrier.wait()
                order = DatHangCtrl(user).xacNhanDat(deepcopy(draft))
                return ('OK',order.pk,pid)
            except KhongDuHanMuc:
                return ('A2',None,pid)
            except ThieuTonKho:
                return ('A3',None,pid)
            except Exception as exc:
                return (type(exc).__name__+': '+str(exc),None,pid)
            finally:
                connections.close_all()  # Chỉ kết nối thread hiện tại, không dùng chung kết nối.
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(worker,u.pk,d) for u,d in zip(users,drafts)]
            result = [f.result(timeout=50) for f in futures]
        self.assertEqual(len({r[2] for r in result}),2,'Hai thread phải dùng backend PostgreSQL khác nhau')
        self.assertTrue(all(r[2] is not None for r in result))
        return result

    def test_tc06_hai_khach_50_tren_kha_dung60_nam_vong(self):
        for n in range(self.VONG):
            with self.subTest(vong=n+1):
                bt = self.sku(f'TC06-{n}',60)
                users = [self.customer(f'TC06A{n}'),self.customer(f'TC06B{n}')]
                drafts = [self.draft(u,bt,'TRA_TRUOC') for u in users]
                result = self.race(users,drafts)
                self.assertCountEqual([r[0] for r in result],['OK','A3'])
                self.assertEqual(DonHang.objects.filter(khach_hang__in=users).count(),1)
                stock = TonKho.objects.get(bien_the=bt)
                self.assertEqual((stock.ton_thuc_te,stock.ton_da_giu,stock.tonKhaDung()),(60,50,10))
                self.assertLessEqual(stock.ton_da_giu,stock.ton_thuc_te)
                self.assertEqual(GiuHang.objects.filter(bien_the=bt,trang_thai='DANG_GIU').count(),1)

    def test_tc07_cung_khach_chi_du_mot_don_nam_vong(self):
        # Mỗi khách vòng mới có hạn mức10tr, không nợ/cam kết: đủ5.97tr, không đủ11.94tr.
        ChinhSachHang.objects.filter(hang_khach_hang=self.hang).update(han_muc=10000000)
        for n in range(self.VONG):
            with self.subTest(vong=n+1):
                bt = self.sku(f'TC07-{n}',200)  # Đủ cả hai: nếu chặn phải do tín dụng, không do thiếu tồn.
                user = self.customer(f'TC07{n}')
                draft = self.draft(user,bt,'MUA_CHIU')
                result = self.race([user,user],[draft,deepcopy(draft)])
                self.assertCountEqual([r[0] for r in result],['OK','A2'])
                orders = DonHang.objects.filter(khach_hang=user,hinh_thuc_tt='MUA_CHIU')
                self.assertEqual(orders.count(),1)
                self.assertEqual(orders.get().tong_thanh_toan,5970000)
                self.assertEqual(TonKho.objects.get(bien_the=bt).ton_da_giu,50)
                self.assertEqual(user.tinhCamKet(),5970000)
                self.assertEqual(user.hanMucConLai(),4030000)
