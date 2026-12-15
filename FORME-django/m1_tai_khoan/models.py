"""Lược đồ RPN3 mục 5.4; các điều chỉnh đã duyệt ở docs/07."""
from django.db import models
from django.db.models import F, Q
from datetime import timedelta
from django.utils import timezone
from .choices import (
    TrangThaiNguoiDung,
    VaiTroNhanVien,
)
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager


class NguoiDung(AbstractBaseUser):
    """RPN3: bảng nguoi_dung; module M1."""
    id = models.AutoField(primary_key=True)
    ten_dang_nhap = models.CharField("tên đăng nhập", max_length=100)
    password = models.CharField(max_length=255, db_column='mat_khau_bam')
    ho_ten = models.CharField(max_length=150)
    email = models.CharField(max_length=150, null=True, blank=True)
    so_dien_thoai = models.CharField(max_length=20, null=True, blank=True)
    trang_thai = models.CharField(max_length=20, choices=TrangThaiNguoiDung.choices)
    so_lan_sai = models.IntegerField(default=0, db_default=0)
    khoa_den = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # Q8(a): ngoại lệ lược đồ đã duyệt, không phải trường RPN3 gốc.
    phai_doi_mat_khau = models.BooleanField(default=False, db_default=False)
    last_login = None
    USERNAME_FIELD = 'ten_dang_nhap'
    objects = BaseUserManager()

    @classmethod
    def timTheoTen(cls, ten_dang_nhap):
        # UC02 b3, Hình 3.1 tt 5–6: gọi trong transaction của Ctrl.
        rows = list(cls.objects.select_for_update().filter(
            Q(ten_dang_nhap=ten_dang_nhap) | Q(email=ten_dang_nhap)
            | Q(so_dien_thoai=ten_dang_nhap)
        ).order_by('pk')[:2])
        return rows[0] if len(rows) == 1 else None

    def kiemTraKhoa(self):
        # UC02 A2, Hình 3.1 tt 7.
        return (self.trang_thai == TrangThaiNguoiDung.BI_KHOA
                or (self.khoa_den is not None and self.khoa_den > timezone.now()))

    def soKhopMatKhau(self, mat_khau):
        # UC02 b3, Hình 3.1 tt 7.
        return self.check_password(mat_khau)

    def tangSoLanSai(self):
        # UC02 A1, Hình 3.1 tt 11: Ctrl đang giữ khóa dòng nguoi_dung.
        self.so_lan_sai += 1
        if self.so_lan_sai >= 5:
            self.khoa_den = timezone.now() + timedelta(minutes=15)
            self.so_lan_sai = 0
        self.save(update_fields=['so_lan_sai', 'khoa_den', 'updated_at'])

    @property
    def is_active(self):
        return self.trang_thai == TrangThaiNguoiDung.HOAT_DONG

    def __str__(self):
        return self.ho_ten or self.ten_dang_nhap

    class Meta:
        db_table = 'nguoi_dung'
        constraints = [
            models.UniqueConstraint(name='uq_nguoi_dung_ten_dang_nhap', fields=['ten_dang_nhap']),
            models.UniqueConstraint(name='uq_nguoi_dung_email', fields=['email']),
            models.UniqueConstraint(name='uq_nguoi_dung_so_dien_thoai', fields=['so_dien_thoai']),
            models.CheckConstraint(name='ck_nguoi_dung_trang_thai', condition=Q(trang_thai__in=TrangThaiNguoiDung.values)),
        ]

class KhachHang(NguoiDung):
    """RPN3: bảng khach_hang; module M1."""
    # Ngoại lệ tên Python đã duyệt: cột SQL vẫn là id (Bảng 5.4).
    nguoi_dung_goc = models.OneToOneField('m1_tai_khoan.NguoiDung', parent_link=True, primary_key=True, db_column='id', on_delete=models.PROTECT, related_name='khach_hang')
    ma_khach_hang = models.CharField(max_length=20)
    ten_cua_hang = models.CharField(max_length=150)
    ma_so_thue = models.CharField(max_length=20, null=True, blank=True)
    dia_chi = models.CharField(max_length=255)
    hang_khach_hang = models.ForeignKey('m2_san_pham_gia_si.HangKhachHang', on_delete=models.PROTECT, related_name='ref_khach_hang_hang_khach_hang')
    ngay_xet_hang = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.ma_khach_hang} – {self.ten_cua_hang}"

    def layThongTinNhanHang(self):
        # UC07 b1, Hình 3.3 tt 3–4, Bảng 4.5.
        return {'ten_nguoi_nhan':self.ho_ten,'sdt_nhan':self.so_dien_thoai or '', 'dia_chi_nhan':self.dia_chi}

    def layHangVaChinhSach(self):
        # UC07 b4, tt 17–18: chính sách hiệu lực, không cache theo phiên đăng nhập.
        hang = self.hang_khach_hang
        return hang, hang.chinhSachHieuLuc(timezone.localdate())

    def tinhDuNo(self):
        # Bảng 5.14: tổng số dư các khoản phải thu của chính khách.
        from django.db.models import Sum
        from m5_tai_chinh_cong_no.models import KhoanPhaiThu
        return KhoanPhaiThu.objects.filter(khach_hang=self).aggregate(t=Sum('so_du'))['t'] or 0

    def tinhCamKet(self):
        # Bảng 5.14: chỉ đơn mua chịu chưa hoàn thành/chưa hủy.
        from django.db.models import Sum
        from m3_ban_hang.models import DonHang
        return DonHang.objects.filter(khach_hang=self,hinh_thuc_tt='MUA_CHIU').exclude(
            trang_thai__in=['HOAN_THANH','DA_HUY']).aggregate(t=Sum('tong_thanh_toan'))['t'] or 0

    def coNoQuaHan(self, ngay=None):
        # UC07 BR05, tt 25: khoản còn số dư đã quá ngày hạn, kể cả tác vụ chưa chạy. `ngay` cho tác vụ xét hạng
        # chạy với ngày giả lập (BR04); mặc định hôm nay.
        from m5_tai_chinh_cong_no.models import KhoanPhaiThu
        ngay = ngay or timezone.localdate()
        return KhoanPhaiThu.objects.filter(khach_hang=self,so_du__gt=0).filter(
            Q(trang_thai='QUA_HAN')|Q(ngay_den_han__lt=ngay)).exists()

    @staticmethod
    def truMuoiHaiThang(ngay):
        # Cùng ngày của 12 tháng trước; 29/02 -> 28/02.
        try:
            return ngay.replace(year=ngay.year - 1)
        except ValueError:
            return ngay.replace(year=ngay.year - 1, day=28)

    @staticmethod
    def truBaThang(ngay):
        # Cùng ngày của 3 tháng trước (cùng cách lùi như truMuoiHaiThang); ngày không có thì lấy cuối tháng.
        import calendar
        nam, thang = (ngay.year, ngay.month - 3) if ngay.month > 3 else (ngay.year - 1, ngay.month + 9)
        return ngay.replace(year=nam, month=thang, day=min(ngay.day, calendar.monthrange(nam, thang)[1]))

    def coTraTre3Thang(self, ngay=None):
        # BR04 "không trả trễ trong 3 tháng gần nhất" – RPN3 không định nghĩa; người soát chốt 08/12/2026 (docs/07
        # 7.6): có ít nhất một giao dịch THU Thành công gắn khoản phải thu của khách, ngày thu (thoi_diem) sau
        # ngay_den_han của khoản đó, ngày thu trong 3 tháng lùi từ `ngay`. Trả một phần trễ có tính; khoản giảm do
        # trả hàng không có giao dịch THU nên không tính. Dẫn xuất, không lưu cột.
        from django.db.models import F
        from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
        ngay = ngay or timezone.localdate()
        return GiaoDichThanhToan.objects.filter(
            khoan_phai_thu__khach_hang=self, loai='THU', trang_thai='THANH_CONG',
            thoi_diem__date__gt=self.truBaThang(ngay), thoi_diem__date__lte=ngay).filter(
            thoi_diem__date__gt=F('khoan_phai_thu__ngay_den_han')).exists()

    def tinhDoanhSo12Thang(self, ngay=None):
        # Bảng 4.5, BR04: doanh thu thuần (thuật ngữ 22: doanh thu − chiết khấu − hàng bán bị trả lại, Bảng 5.14)
        # của các đơn Hoàn thành có mốc giao thành công (BR14) trong 12 tháng gần nhất tính đến `ngay`; cộng mọi bút
        # toán của các đơn đó ghi nhận đến hết `ngay`. Dẫn xuất, không lưu cột.
        from datetime import datetime, time, timedelta
        from django.db.models import F, Sum
        from m5_tai_chinh_cong_no.models import ButToanGhiNhan
        ngay = ngay or timezone.localdate()
        tu = timezone.make_aware(datetime.combine(self.truMuoiHaiThang(ngay), time.min))
        den = timezone.make_aware(datetime.combine(ngay + timedelta(days=1), time.min))
        return ButToanGhiNhan.objects.filter(
            don_hang__khach_hang=self, don_hang__trang_thai='HOAN_THANH',
            don_hang__ngay_giao_thanh_cong__gt=tu, don_hang__ngay_giao_thanh_cong__lt=den,
            ngay_ghi_nhan__lte=ngay).aggregate(
            t=Sum(F('doanh_thu') - F('chiet_khau') - F('hang_tra_lai')))['t'] or 0

    def hanMucConLai(self):
        # UC07 tt 3, BR05: thuộc tính dẫn xuất, không lưu cột.
        _, policy = self.layHangVaChinhSach()
        return (policy.han_muc if policy else 0)-self.tinhDuNo()-self.tinhCamKet()

    @classmethod
    def khoaHoSoTinDung(cls, khachId):
        # UC07 b6, Hình 3.3 tt 24: khóa đúng dòng khach_hang trong transaction của Ctrl.
        return cls.objects.select_for_update(of=('self',)).select_related('hang_khach_hang').get(pk=khachId)

    class Meta:
        db_table = 'khach_hang'
        constraints = [
            models.UniqueConstraint(name='uq_khach_hang_ma', fields=['ma_khach_hang']),
        ]

class NhanVien(NguoiDung):
    """RPN3: bảng nhan_vien; module M1."""
    # Ngoại lệ tên Python đã duyệt: cột SQL vẫn là id (Bảng 5.4).
    nguoi_dung_goc = models.OneToOneField('m1_tai_khoan.NguoiDung', parent_link=True, primary_key=True, db_column='id', on_delete=models.PROTECT, related_name='nhan_vien')
    ma_nhan_vien = models.CharField(max_length=20)
    vai_tro = models.CharField(max_length=20, choices=VaiTroNhanVien.choices)

    def __str__(self):
        return self.ho_ten

    class Meta:
        db_table = 'nhan_vien'
        constraints = [
            models.UniqueConstraint(name='uq_nhan_vien_ma', fields=['ma_nhan_vien']),
            models.CheckConstraint(name='ck_nhan_vien_vai_tro', condition=Q(vai_tro__in=VaiTroNhanVien.values)),
        ]

class LichSuHang(models.Model):
    """RPN3: bảng lich_su_hang; module M1."""
    id = models.AutoField(primary_key=True)
    khach_hang = models.ForeignKey('m1_tai_khoan.KhachHang', on_delete=models.PROTECT, related_name='ref_lich_su_hang_khach_hang')
    hang_cu = models.ForeignKey('m2_san_pham_gia_si.HangKhachHang', on_delete=models.PROTECT, related_name='ref_lich_su_hang_hang_cu')
    hang_moi = models.ForeignKey('m2_san_pham_gia_si.HangKhachHang', on_delete=models.PROTECT, related_name='ref_lich_su_hang_hang_moi')
    thoi_diem = models.DateTimeField()
    ly_do = models.CharField(max_length=255, null=True, blank=True)
    nguoi_thuc_hien = models.ForeignKey('m1_tai_khoan.NguoiDung', on_delete=models.PROTECT, related_name='ref_lich_su_hang_nguoi_thuc_hien', null=True, blank=True)

    def __str__(self):
        return f"{self.khach_hang} – {self.hang_cu} → {self.hang_moi} ({self.thoi_diem})"

    class Meta:
        db_table = 'lich_su_hang'
        constraints = [
        ]
