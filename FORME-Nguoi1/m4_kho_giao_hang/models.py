"""Lược đồ RPN3 mục 5.4; các điều chỉnh đã duyệt ở docs/07."""
from django.db import models
from django.db.models import F, Q
from .choices import (
    LoaiPhieuNhap,
    TrangThaiPhieuNhap,
    LoaiPhieuXuat,
    TrangThaiPhieuXuat,
    TrangThaiKiemKe,
    TrangThaiVanDon,
)


class TonKho(models.Model):
    """RPN3: bảng ton_kho; module M4."""
    id = models.AutoField(primary_key=True)
    bien_the = models.ForeignKey('m2_san_pham_gia_si.BienThe', on_delete=models.PROTECT, related_name='ref_ton_kho_bien_the')
    ton_thuc_te = models.IntegerField()
    ton_da_giu = models.IntegerField()
    gia_von_binh_quan = models.DecimalField(max_digits=15, decimal_places=2)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Tồn kho – {self.bien_the}"

    # Bảng 4.14. Các phương thức chỉ gọi trên bản ghi đã khóa select_for_update trong transaction của Ctrl.
    def tonKhaDung(self):
        # BR07, Bảng 5.14: tồn thực tế − tồn đã giữ.
        return self.ton_thuc_te - self.ton_da_giu

    def giu(self, soLuong):
        # Hình 3.3 tt 35, BR07: chỉ tăng tồn đã giữ khi đủ khả dụng; trả False nếu thiếu.
        if soLuong <= 0 or self.tonKhaDung() < soLuong:
            return False
        self.ton_da_giu += soLuong
        self.save(update_fields=['ton_da_giu', 'updated_at'])
        return True

    def giaiPhong(self, soLuong):
        # Hình 3.6: DANG_GIU → DA_GIAI_PHONG, tồn đã giữ giảm đúng lượng giữ.
        self.ton_da_giu -= soLuong
        self.save(update_fields=['ton_da_giu', 'updated_at'])

    def xuat(self, soLuong):
        # Bảng 4.14, BR10: giảm tồn thực tế và tồn đã giữ, trả giá vốn bình quân tại thời điểm xuất.
        gia_von = self.gia_von_binh_quan
        self.ton_thuc_te -= soLuong
        self.ton_da_giu -= soLuong
        self.save(update_fields=['ton_thuc_te', 'ton_da_giu', 'updated_at'])
        return gia_von

    class Meta:
        db_table = 'ton_kho'
        constraints = [
            models.CheckConstraint(name='ck_ton_kho_so_luong', condition=Q(ton_da_giu__gte=0) & Q(ton_da_giu__lte=F('ton_thuc_te'))),
            models.UniqueConstraint(name='uq_ton_kho_bien_the', fields=['bien_the']),
        ]

class PhieuNhap(models.Model):
    """RPN3: bảng phieu_nhap; module M4."""
    id = models.AutoField(primary_key=True)
    ma_phieu = models.CharField(max_length=20)
    loai = models.CharField(max_length=20, choices=LoaiPhieuNhap.choices)
    ngay_nhap = models.DateTimeField()
    nhan_vien = models.ForeignKey('m1_tai_khoan.NhanVien', on_delete=models.PROTECT, related_name='ref_phieu_nhap_nhan_vien')
    yeu_cau_huy_tra = models.ForeignKey('m6_hau_ban_hang.YeuCauHuyTra', on_delete=models.PROTECT, related_name='ref_phieu_nhap_yeu_cau_huy_tra', null=True, blank=True)
    phieu_xuat_goc = models.ForeignKey('m4_kho_giao_hang.PhieuXuat', on_delete=models.PROTECT, related_name='ref_phieu_nhap_phieu_xuat_goc', null=True, blank=True)
    trang_thai = models.CharField(max_length=15, choices=TrangThaiPhieuNhap.choices)
    ngay_xac_nhan = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.ma_phieu

    class Meta:
        db_table = 'phieu_nhap'
        constraints = [
            models.CheckConstraint(name='ck_phieu_nhap_xuat_goc', condition=~Q(loai__in=['HOAN_NHAP', 'HANG_TRA']) | Q(phieu_xuat_goc__isnull=False)),
            models.UniqueConstraint(name='uq_phieu_nhap_ma', fields=['ma_phieu']),
            models.CheckConstraint(name='ck_phieu_nhap_loai', condition=Q(loai__in=LoaiPhieuNhap.values)),
            models.CheckConstraint(name='ck_phieu_nhap_trang_thai', condition=Q(trang_thai__in=TrangThaiPhieuNhap.values)),
        ]

class ChiTietPhieuNhap(models.Model):
    """RPN3: bảng chi_tiet_phieu_nhap; module M4."""
    id = models.AutoField(primary_key=True)
    phieu_nhap = models.ForeignKey('m4_kho_giao_hang.PhieuNhap', on_delete=models.PROTECT, related_name='ref_chi_tiet_phieu_nhap_phieu_nhap')
    bien_the = models.ForeignKey('m2_san_pham_gia_si.BienThe', on_delete=models.PROTECT, related_name='ref_chi_tiet_phieu_nhap_bien_the')
    so_luong = models.IntegerField()
    gia_von_don_vi = models.DecimalField(max_digits=15, decimal_places=2)
    so_luong_loi = models.IntegerField(default=0, db_default=0)
    so_luong_khong_nhan = models.IntegerField(default=0, db_default=0)
    gia_von_binh_quan_sau = models.DecimalField(max_digits=15, decimal_places=2)

    def __str__(self):
        return f"{self.phieu_nhap} – {self.bien_the}"

    class Meta:
        db_table = 'chi_tiet_phieu_nhap'
        constraints = [
            models.CheckConstraint(name='ck_chi_tiet_nhap_so_luong', condition=Q(so_luong__gte=0)),
            models.CheckConstraint(name='ck_chi_tiet_nhap_gia_von', condition=Q(gia_von_don_vi__gt=0)),
        ]

class PhieuXuat(models.Model):
    """RPN3: bảng phieu_xuat; module M4."""
    id = models.AutoField(primary_key=True)
    ma_phieu = models.CharField(max_length=20)
    loai = models.CharField(max_length=20, choices=LoaiPhieuXuat.choices)
    don_hang = models.ForeignKey('m3_ban_hang.DonHang', on_delete=models.PROTECT, related_name='ref_phieu_xuat_don_hang', null=True, blank=True)
    yeu_cau_huy_tra = models.ForeignKey('m6_hau_ban_hang.YeuCauHuyTra', on_delete=models.PROTECT, related_name='ref_phieu_xuat_yeu_cau_huy_tra', null=True, blank=True)
    ngay_xuat = models.DateTimeField()
    tong_gia_von = models.DecimalField(max_digits=15, decimal_places=0)
    nhan_vien = models.ForeignKey('m1_tai_khoan.NhanVien', on_delete=models.PROTECT, related_name='ref_phieu_xuat_nhan_vien')
    trang_thai = models.CharField(max_length=15, choices=TrangThaiPhieuXuat.choices)
    ngay_xac_nhan = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.ma_phieu

    class Meta:
        db_table = 'phieu_xuat'
        constraints = [
            models.UniqueConstraint(name='uq_phieu_xuat_ban_hang', fields=['don_hang'], condition=Q(loai='BAN_HANG')),
            models.UniqueConstraint(name='uq_phieu_xuat_ma', fields=['ma_phieu']),
            models.CheckConstraint(name='ck_phieu_xuat_loai', condition=Q(loai__in=LoaiPhieuXuat.values)),
            models.CheckConstraint(name='ck_phieu_xuat_trang_thai', condition=Q(trang_thai__in=TrangThaiPhieuXuat.values)),
        ]

class ChiTietPhieuXuat(models.Model):
    """RPN3: bảng chi_tiet_phieu_xuat; module M4."""
    id = models.AutoField(primary_key=True)
    phieu_xuat = models.ForeignKey('m4_kho_giao_hang.PhieuXuat', on_delete=models.PROTECT, related_name='ref_chi_tiet_phieu_xuat_phieu_xuat')
    bien_the = models.ForeignKey('m2_san_pham_gia_si.BienThe', on_delete=models.PROTECT, related_name='ref_chi_tiet_phieu_xuat_bien_the')
    so_luong = models.IntegerField()
    gia_von_don_vi = models.DecimalField(max_digits=15, decimal_places=2)

    def __str__(self):
        return f"{self.phieu_xuat} – {self.bien_the}"

    class Meta:
        db_table = 'chi_tiet_phieu_xuat'
        constraints = [
            models.CheckConstraint(name='ck_chi_tiet_xuat_so_luong', condition=Q(so_luong__gt=0)),
        ]

class PhieuKiemKe(models.Model):
    """RPN3: bảng phieu_kiem_ke; module M4."""
    id = models.AutoField(primary_key=True)
    ma_phieu = models.CharField(max_length=20)
    trang_thai = models.CharField(max_length=15, choices=TrangThaiKiemKe.choices)
    nguoi_lap = models.ForeignKey('m1_tai_khoan.NhanVien', on_delete=models.PROTECT, related_name='ref_phieu_kiem_ke_nguoi_lap')
    nguoi_duyet = models.ForeignKey('m1_tai_khoan.NhanVien', on_delete=models.PROTECT, related_name='ref_phieu_kiem_ke_nguoi_duyet', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.ma_phieu

    class Meta:
        db_table = 'phieu_kiem_ke'
        constraints = [
            models.CheckConstraint(name='ck_phieu_kiem_ke_tach_nhiem', condition=Q(nguoi_duyet__isnull=True) | ~Q(nguoi_duyet=F('nguoi_lap'))),
            models.UniqueConstraint(name='uq_phieu_kiem_ke_ma', fields=['ma_phieu']),
            models.CheckConstraint(name='ck_phieu_kiem_ke_trang_thai', condition=Q(trang_thai__in=TrangThaiKiemKe.values)),
        ]

class ChiTietKiemKe(models.Model):
    """RPN3: bảng chi_tiet_kiem_ke; module M4."""
    id = models.AutoField(primary_key=True)
    phieu_kiem_ke = models.ForeignKey('m4_kho_giao_hang.PhieuKiemKe', on_delete=models.PROTECT, related_name='ref_chi_tiet_kiem_ke_phieu_kiem_ke')
    bien_the = models.ForeignKey('m2_san_pham_gia_si.BienThe', on_delete=models.PROTECT, related_name='ref_chi_tiet_kiem_ke_bien_the')
    ton_so_sach = models.IntegerField()
    ton_thuc_dem = models.IntegerField()

    def __str__(self):
        return f"{self.phieu_kiem_ke} – {self.bien_the}"

    class Meta:
        db_table = 'chi_tiet_kiem_ke'
        constraints = [
            models.CheckConstraint(name='ck_chi_tiet_kiem_ke_thuc_dem', condition=Q(ton_thuc_dem__gte=0)),
        ]

class VanDon(models.Model):
    """RPN3: bảng van_don; module M4."""
    id = models.AutoField(primary_key=True)
    ma_van_don = models.CharField(max_length=40)
    don_hang = models.ForeignKey('m3_ban_hang.DonHang', on_delete=models.PROTECT, related_name='ref_van_don_don_hang', null=True, blank=True)
    yeu_cau_huy_tra = models.ForeignKey('m6_hau_ban_hang.YeuCauHuyTra', on_delete=models.PROTECT, related_name='ref_van_don_yeu_cau_huy_tra', null=True, blank=True)
    don_vi_van_chuyen = models.CharField(max_length=50)
    trang_thai = models.CharField(max_length=20, choices=TrangThaiVanDon.choices)
    ngay_ban_giao = models.DateTimeField(null=True, blank=True)
    ngay_giao_thanh_cong = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.ma_van_don

    class Meta:
        db_table = 'van_don'
        constraints = [
            models.CheckConstraint(name='ck_van_don_mot_doi_tuong', condition=Q(don_hang__isnull=False, yeu_cau_huy_tra__isnull=True) | Q(don_hang__isnull=True, yeu_cau_huy_tra__isnull=False)),
            models.UniqueConstraint(name='uq_van_don_don_hang', fields=['don_hang']),
            models.UniqueConstraint(name='uq_van_don_ma', fields=['ma_van_don']),
            models.CheckConstraint(name='ck_van_don_trang_thai', condition=Q(trang_thai__in=TrangThaiVanDon.values)),
        ]
