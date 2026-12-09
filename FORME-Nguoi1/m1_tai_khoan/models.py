"""Lược đồ RPN3 mục 5.4; các điều chỉnh đã duyệt ở docs/07."""
from django.db import models
from django.db.models import F, Q
from datetime import timedelta
from decimal import Decimal
from django.utils import timezone
from .choices import (
    TrangThaiNguoiDung,
    VaiTroNhanVien,
)
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager


class NguoiDung(AbstractBaseUser):
    """RPN3: bảng nguoi_dung; module M1."""
    id = models.AutoField(primary_key=True)
    ten_dang_nhap = models.CharField(max_length=100)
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

    # Bảng 4.5 – phương thức dẫn xuất (Bảng 5.14), không lưu thành cột. Lát 2.3–2.4 (Người 2).
    def tinhDuNo(self):
        from django.apps import apps
        from django.db.models import Sum
        KhoanPhaiThu = apps.get_model('m5_tai_chinh_cong_no', 'KhoanPhaiThu')
        return KhoanPhaiThu.objects.filter(khach_hang_id=self.pk).aggregate(
            s=Sum('so_du'))['s'] or Decimal(0)

    def tinhCamKet(self, tru_don_id=None):
        # Bảng 5.14: Σ tong_thanh_toan đơn MUA_CHIU khác HOAN_THANH và DA_HUY.
        from django.apps import apps
        from django.db.models import Sum
        DonHang = apps.get_model('m3_ban_hang', 'DonHang')
        qs = DonHang.objects.filter(khach_hang_id=self.pk, hinh_thuc_tt='MUA_CHIU').exclude(
            trang_thai__in=['HOAN_THANH', 'DA_HUY'])
        if tru_don_id is not None:
            qs = qs.exclude(pk=tru_don_id)
        return qs.aggregate(s=Sum('tong_thanh_toan'))['s'] or Decimal(0)

    def coNoQuaHan(self, ngay=None):
        # BR05: khoản còn số dư đã QUA_HAN hoặc đã qua ngày đến hạn (kể cả khi tác vụ 4.7 chưa chạy).
        from django.apps import apps
        KhoanPhaiThu = apps.get_model('m5_tai_chinh_cong_no', 'KhoanPhaiThu')
        ngay = ngay or timezone.localdate()
        return KhoanPhaiThu.objects.filter(khach_hang_id=self.pk, so_du__gt=0).filter(
            Q(trang_thai='QUA_HAN') | Q(ngay_den_han__lt=ngay)).exists()

    def layHangVaChinhSach(self, ngay=None):
        # Bảng 4.5, Hình 3.3 tt 17–18: hạng hiện tại và chính sách hiệu lực tại ngày đặt.
        hang = self.hang_khach_hang
        return hang, hang.chinhSachHieuLuc(ngay or timezone.localdate())

    def hanMucConLai(self, ngay=None):
        # Bảng 5.14: hạn mức − dư nợ − cam kết.
        _, cs = self.layHangVaChinhSach(ngay)
        han_muc = cs.han_muc if cs else Decimal(0)
        return han_muc - self.tinhDuNo() - self.tinhCamKet()

    def layThongTinNhanHang(self):
        # Hình 3.3 tt 3–4: thông tin nhận hàng mặc định theo hồ sơ.
        return {'ten_nguoi_nhan': self.ho_ten, 'sdt_nhan': self.so_dien_thoai or '',
                'dia_chi_nhan': self.dia_chi}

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
