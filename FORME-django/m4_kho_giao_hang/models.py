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

    @classmethod
    def khoa(cls, bien_the_id):
        # UC07 b7, tt 29: Ctrl gọi từng id tăng dần, first() lấy khóa ngay.
        return cls.objects.select_for_update().filter(bien_the_id=bien_the_id).order_by('bien_the_id').first()

    def tonKhaDung(self):
        # BR07, Bảng 5.14, Hình 3.3 tt 29–30.
        return self.ton_thuc_te-self.ton_da_giu

    def giu(self, soLuong):
        # UC07 b8, tt 35: chỉ thay trạng thái tồn của chính SKU; Ctrl đã khóa.
        from django.core.exceptions import ValidationError
        if soLuong<=0 or soLuong>self.tonKhaDung():
            raise ValidationError('Không đủ tồn khả dụng để giữ.')
        self.ton_da_giu += soLuong
        self.save(update_fields=['ton_da_giu','updated_at'])
        return True

    def giaiPhong(self, soLuong):
        # Bảng 4.14: giảm tồn đã giữ (UC12 b1, b4, b5); chỉ chính SKU, Ctrl đã khóa. BR07: không âm.
        from django.core.exceptions import ValidationError
        if soLuong <= 0 or soLuong > self.ton_da_giu:
            raise ValidationError('Số lượng giải phóng vượt tồn đã giữ.')
        self.ton_da_giu -= soLuong
        self.save(update_fields=['ton_da_giu','updated_at'])

    def nhap(self, soLuong, giaVon):
        # UC15 b5, BR10, Bảng4.14: chỉ đổi tồn của chính SKU; Ctrl đã khóa.
        from decimal import Decimal, ROUND_HALF_UP
        from django.core.exceptions import ValidationError
        if soLuong <= 0 or giaVon <= 0:
            raise ValidationError('Số lượng và giá vốn nhập phải lớn hơn 0.')
        self.gia_von_binh_quan = ((self.ton_thuc_te*self.gia_von_binh_quan + soLuong*giaVon)
            / (self.ton_thuc_te+soLuong)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        self.ton_thuc_te += soLuong
        self.save(update_fields=['ton_thuc_te','gia_von_binh_quan','updated_at'])

    def xuat(self, soLuong):
        # UC16 b5, Hình3.9 tt10–11, BR07/09: chính SKU; Ctrl đã khóa/kiểm cả đơn.
        from django.core.exceptions import ValidationError
        if soLuong <= 0 or soLuong > min(self.ton_thuc_te, self.ton_da_giu):
            raise ValidationError('Không đủ tồn thực tế và tồn đã giữ để xuất.')
        cost = self.gia_von_binh_quan
        self.ton_thuc_te -= soLuong
        self.ton_da_giu -= soLuong
        self.save(update_fields=['ton_thuc_te','ton_da_giu','updated_at'])
        return cost

    def dieuChinhGiam(self, soLuong):
        # UC18 b5, BR11 (bổ sung, docs/07 7.6): phiếu xuất điều chỉnh giảm chỉ giảm tồn thực tế, không đụng tồn đã giữ
        # (xuat() của Bảng 4.14 giảm cả hai vì dành cho đơn). Ctrl đã khóa, đã xử lý A3/A4 trước khi gọi.
        from django.core.exceptions import ValidationError
        if soLuong <= 0 or self.ton_thuc_te - soLuong < self.ton_da_giu:
            raise ValidationError('Điều chỉnh giảm làm tồn thực tế nhỏ hơn tồn đã giữ.')
        cost = self.gia_von_binh_quan
        self.ton_thuc_te -= soLuong
        self.save(update_fields=['ton_thuc_te', 'updated_at'])
        return cost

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

    def themDong(self, sku, soLuong, giaVon):
        # UC16 b5, Hình3.9 tt12; sku là thực thể BienThe đã được Ctrl đối chiếu.
        return ChiTietPhieuXuat.objects.create(phieu_xuat=self, bien_the=sku,
                                               so_luong=soLuong, gia_von_don_vi=giaVon)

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

    def tinhChenhLech(self):
        # Bảng 4.25, UC18 b3: chênh lệch từng dòng = tồn đếm − tồn sổ sách đã chụp (dẫn xuất, Bảng 5.14).
        return [(d, d.chenhLech()) for d in self.ref_chi_tiet_kiem_ke_phieu_kiem_ke.select_related('bien_the')
                .order_by('bien_the_id')]

    def duyet(self, keToan):
        # Bảng 4.25 duyet(keToan), UC18 b4–5, A4: cập nhật có điều kiện trang_thai = CHO_DUYET; 0 dòng -> False (đã
        # duyệt hoặc từ chối), Ctrl dừng, không điều chỉnh tồn lần hai.
        so_dong = PhieuKiemKe.objects.filter(pk=self.pk, trang_thai='CHO_DUYET').update(
            trang_thai='DA_DUYET', nguoi_duyet=keToan)
        if so_dong:
            self.trang_thai, self.nguoi_duyet = 'DA_DUYET', keToan
        return so_dong == 1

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

    def chenhLech(self):
        # Bảng 4.26 /chenhLech = tonThucDem − tonSoSach (thuộc tính suy diễn, không lưu cột).
        return self.ton_thuc_dem - self.ton_so_sach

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

    @classmethod
    def luu(cls, maVanDon, don_hang, don_vi_van_chuyen, yeu_cau_huy_tra=None):
        # UC13 b3, Hình3.10 tt7 «create» luu(maVanDon), Bảng4.27; BR12 do uq_van_don_don_hang bảo đảm. Vận đơn đổi
        # (UC14 b6, lát 5.4): don_hang None, yeu_cau_huy_tra = yêu cầu đổi (Bảng 5.11 đúng một trong hai FK).
        return cls.objects.create(ma_van_don=maVanDon, don_hang=don_hang, yeu_cau_huy_tra=yeu_cau_huy_tra,
                                  don_vi_van_chuyen=don_vi_van_chuyen, trang_thai='DA_TAO')

    def capNhatTrangThai(self, trangThai, thoi_diem=None):
        # UC13 b4–6/A2/A3, Hình3.10 tt15, Bảng4.27: chỉ đổi trạng thái/mốc của chính vận đơn; Ctrl đã khóa.
        from django.core.exceptions import ValidationError
        from django.utils import timezone
        allowed = {'DA_TAO': {'DANG_GIAO'}, 'DANG_GIAO': {'GIAO_LAI', 'HOAN_HANG', 'THANH_CONG'},
                   'GIAO_LAI': {'GIAO_LAI', 'HOAN_HANG', 'THANH_CONG'}}
        if trangThai not in allowed.get(self.trang_thai, set()):
            raise ValidationError('Không được cập nhật vận đơn theo bước này.')
        thoi_diem = thoi_diem or timezone.now()
        self.trang_thai = trangThai
        fields = ['trang_thai']
        if trangThai == 'DANG_GIAO':
            self.ngay_ban_giao = thoi_diem
            fields.append('ngay_ban_giao')
        elif trangThai == 'THANH_CONG':
            self.ngay_giao_thanh_cong = thoi_diem
            fields.append('ngay_giao_thanh_cong')
        self.save(update_fields=fields)

    class Meta:
        db_table = 'van_don'
        constraints = [
            models.CheckConstraint(name='ck_van_don_mot_doi_tuong', condition=Q(don_hang__isnull=False, yeu_cau_huy_tra__isnull=True) | Q(don_hang__isnull=True, yeu_cau_huy_tra__isnull=False)),
            models.UniqueConstraint(name='uq_van_don_don_hang', fields=['don_hang']),
            models.UniqueConstraint(name='uq_van_don_ma', fields=['ma_van_don']),
            models.CheckConstraint(name='ck_van_don_trang_thai', condition=Q(trang_thai__in=TrangThaiVanDon.values)),
        ]
