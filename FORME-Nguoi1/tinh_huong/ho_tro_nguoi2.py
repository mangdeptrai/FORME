"""Tiện ích dựng dữ liệu cho test của Người 2 (không phải test, không thuộc sản phẩm).

Các bước của người khác (UC08 ghi thu, UC17 kiểm nhận của kho) chưa có trong mã nguồn này nên được
GIẢ LẬP bằng ghi trực tiếp đúng các cột mà lát đó sẽ ghi, rồi gọi điểm nối của Người 2.
"""
import os
import secrets
from datetime import timedelta
from decimal import Decimal
from io import BytesIO, StringIO
from unittest.mock import patch

from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.utils import timezone

from m1_tai_khoan.models import KhachHang, NguoiDung, NhanVien
from m2_san_pham_gia_si.models import BienThe, HangKhachHang
from m3_ban_hang.dieu_khien import BanHangCtrl, DatHangCtrl
from m3_ban_hang.models import ChiTietDonHang, DonHang, GiuHang
from m4_kho_giao_hang.models import ChiTietPhieuNhap, ChiTietPhieuXuat, PhieuNhap, PhieuXuat, TonKho
from m5_tai_chinh_cong_no.models import ButToanGhiNhan, ChiPhi, GiaoDichThanhToan, KhoanPhaiThu

_dem = {'ma': 0}


def nap_mau():
    with patch.dict(os.environ, {'MAT_KHAU_DEMO': secrets.token_urlsafe(24)}):
        call_command('nap_du_lieu_mau', stdout=StringIO())


def nguoi(ten):
    return NguoiDung.objects.get(ten_dang_nhap=ten)


def bt(sku):
    return BienThe.objects.get(sku=sku)


def ma(tien_to):
    _dem['ma'] += 1
    return f'{tien_to}-T{_dem["ma"]:05d}'


def tao_khach(ten='cuahangc', hang='DONG'):
    return KhachHang.objects.create(
        ten_dang_nhap=ten, password='!', ho_ten=f'Khách {ten}', email=f'{ten}@example.invalid',
        so_dien_thoai=None, trang_thai='HOAT_DONG', ma_khach_hang=ma('KH')[:20], ten_cua_hang=f'Cửa hàng {ten}',
        dia_chi='1 Đường Thử', hang_khach_hang=HangKhachHang.objects.get(ma_hang=hang))


def dat_don(khach_user, so_luong, hinh_thuc='TRA_TRUOC'):
    """Đặt đơn thật qua UC06 + UC07 (BanHangCtrl, DatHangCtrl). so_luong: {sku: sl}."""
    BanHangCtrl(khach_user).themVaoGio({bt(sku).pk: str(sl) for sku, sl in so_luong.items()})
    ctrl = DatHangCtrl(khach_user)
    khach = KhachHang.objects.get(pk=khach_user.pk)
    nhap = ctrl.lapDonNhap(khach.pk, khach.layThongTinNhanHang(), hinh_thuc)
    return ctrl.xacNhanDat(nhap)


def ghi_thu_gia_lap(don, so_tien, luc=None, qua_khoan_phai_thu=False):
    """Giả lập kết quả UC08/UC19 (lát 4.1, 4.2): một THU Thành công."""
    kpt = KhoanPhaiThu.objects.get(don_hang=don) if qua_khoan_phai_thu else None
    return GiaoDichThanhToan.objects.create(
        ma_tham_chieu=ma('THU'), loai='THU', phuong_thuc='CHUYEN_KHOAN', so_tien=Decimal(so_tien),
        trang_thai='THANH_CONG', don_hang=None if kpt else don, khoan_phai_thu=kpt,
        nguoi_xac_nhan=NhanVien.objects.get(ten_dang_nhap='ketoan_mai'), thoi_diem=luc or timezone.now())


def tao_don_hoan_thanh(khach, dong, ty_le=Decimal(0), hinh_thuc='MUA_CHIU', so_du=None, giao_cach=timedelta(days=1)):
    """Dựng đơn Hoàn thành như sau UC16 + UC13 (lát 3.x). dong: [(sku, sl, don_gia, gia_von)]."""
    bay_gio = timezone.now()
    tien_hang = sum(Decimal(sl) * Decimal(gia) for _, sl, gia, _ in dong)
    ck = (tien_hang * ty_le / 100).quantize(Decimal('1'))
    tong = tien_hang - ck + Decimal(150000)
    don = DonHang.objects.create(
        ma_don=ma('DH'), khach_hang=khach, hinh_thuc_tt=hinh_thuc, trang_thai='HOAN_THANH',
        trang_thai_tt='DA_THU_DU' if hinh_thuc == 'TRA_TRUOC' else 'CHUA_THU', ten_nguoi_nhan='A', sdt_nhan='0',
        dia_chi_nhan='B', ma_hang_ap_dung='BAC', ty_le_chiet_khau=ty_le, so_ngay_no=15, tien_hang=tien_hang,
        tien_chiet_khau=ck, phi_van_chuyen=Decimal(150000), tong_thanh_toan=tong,
        ngay_giao_thanh_cong=bay_gio - giao_cach)
    px = PhieuXuat.objects.create(ma_phieu=ma('PX'), loai='BAN_HANG', don_hang=don, ngay_xuat=bay_gio - giao_cach,
                                  tong_gia_von=sum(Decimal(sl) * Decimal(gv) for _, sl, _, gv in dong),
                                  nhan_vien=NhanVien.objects.get(ten_dang_nhap='kho'), trang_thai='DA_XAC_NHAN',
                                  ngay_xac_nhan=bay_gio - giao_cach)
    for sku, sl, gia, gv in dong:
        ChiTietDonHang.objects.create(don_hang=don, bien_the=bt(sku), so_luong=sl, don_gia_si=Decimal(gia),
                                      thanh_tien=Decimal(gia) * sl)
        GiuHang.objects.create(don_hang=don, bien_the=bt(sku), so_luong=sl, trang_thai='DA_XUAT')
        ChiTietPhieuXuat.objects.create(phieu_xuat=px, bien_the=bt(sku), so_luong=sl, gia_von_don_vi=Decimal(gv))
    ButToanGhiNhan.objects.create(don_hang=don, loai='BAN_HANG', ngay_ghi_nhan=timezone.localdate(),
                                  doanh_thu=tien_hang, chiet_khau=ck, hang_tra_lai=0, gia_von=px.tong_gia_von)
    if hinh_thuc == 'MUA_CHIU':
        so_du = tong if so_du is None else Decimal(so_du)
        KhoanPhaiThu.objects.create(don_hang=don, khach_hang=khach, so_tien_goc=tong, so_du=so_du,
                                    ngay_ghi_nhan=timezone.localdate(),
                                    ngay_den_han=timezone.localdate() + timedelta(days=15),
                                    trang_thai='TAT_TOAN' if so_du == 0 else 'CHUA_DEN_HAN')
        if tong - so_du > 0:
            ghi_thu_gia_lap(don, tong - so_du, qua_khoan_phai_thu=True)
    else:
        ghi_thu_gia_lap(don, tong)
    return don


def anh_png():
    buf = BytesIO()
    Image.new('RGB', (4, 4), 'white').save(buf, format='PNG')
    return SimpleUploadedFile('bang-chung.png', buf.getvalue(), content_type='image/png')


def kho_kiem_nhan_gia_lap(phieu_nhap, phan_loai):
    """Giả lập UC17 b5 (lát 5.2–5.4 phía kho) cho MỘT phiếu nhập nháp: phan_loai {sku: (dat, loi, khong_nhan)}.
    Ghi đúng các cột UC17 ghi (ChiTietPhieuNhap, tồn phần Đạt, HANG_HONG, cộng dồn ChiTietYeuCau) rồi gọi
    HauBanHangCtrl.ketQuaKiemNhan như KhoCtrl sẽ gọi."""
    from m6_hau_ban_hang.dieu_khien import HauBanHangCtrl
    gia_von_goc = {c.bien_the.sku: c.gia_von_don_vi for c in
                   ChiTietPhieuXuat.objects.filter(phieu_xuat=phieu_nhap.phieu_xuat_goc).select_related('bien_the')}
    hong = Decimal(0)
    for sku, (dat, loi, khong) in phan_loai.items():
        b = bt(sku)
        ton = TonKho.objects.get(bien_the=b)
        gv = gia_von_goc[sku]
        if dat:
            ton.gia_von_binh_quan = (ton.ton_thuc_te * ton.gia_von_binh_quan + dat * gv) / (ton.ton_thuc_te + dat)
            ton.ton_thuc_te += dat
            ton.save()
        ChiTietPhieuNhap.objects.create(phieu_nhap=phieu_nhap, bien_the=b, so_luong=dat, gia_von_don_vi=gv,
                                        so_luong_loi=loi, so_luong_khong_nhan=khong,
                                        gia_von_binh_quan_sau=ton.gia_von_binh_quan)
        hong += loi * gv
        yc = phieu_nhap.yeu_cau_huy_tra
        if phieu_nhap.loai == 'HANG_TRA':
            ct = yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.get(chi_tiet_don_hang__bien_the=b)
            ct.so_luong_dat += dat
            ct.so_luong_loi_sx += loi
            ct.so_luong_khong_nhan += khong
            ct.save()
    if hong:
        ChiPhi.objects.create(loai_chi_phi='HANG_HONG', so_tien=hong, ngay_phat_sinh=timezone.localdate(),
                              nhan_vien=NhanVien.objects.get(ten_dang_nhap='kho'), phieu_nhap=phieu_nhap,
                              yeu_cau_huy_tra=phieu_nhap.yeu_cau_huy_tra)
    phieu_nhap.trang_thai = 'DA_XAC_NHAN'
    phieu_nhap.ngay_xac_nhan = timezone.now()
    phieu_nhap.save()
    return HauBanHangCtrl().ketQuaKiemNhan(phieu_nhap.pk)


def lenh_nhan_tiep(phieu_nhap):
    """Giả lập UC17 b6 "tạo lệnh nhận tiếp nếu thiếu"."""
    return PhieuNhap.objects.create(ma_phieu=ma('PN'), loai=phieu_nhap.loai, ngay_nhap=timezone.now(),
                                    nhan_vien=phieu_nhap.nhan_vien, yeu_cau_huy_tra=phieu_nhap.yeu_cau_huy_tra,
                                    phieu_xuat_goc=phieu_nhap.phieu_xuat_goc, trang_thai='NHAP')
