"""Lược đồ RPN3 mục 5.4; các điều chỉnh đã duyệt ở docs/07."""
from django.db import models
from django.db.models import F, Q
from django.core.exceptions import ValidationError
from django.utils import timezone
from .choices import (
    TrangThaiSanPham,
    TrangThaiBienThe,
    TrangThaiDanhMuc,
)
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import IntegerRangeField


class DanhMuc(models.Model):
    """RPN3: bảng danh_muc; module M2."""
    id = models.AutoField(primary_key=True)
    ma_danh_muc = models.CharField(max_length=20)
    ten_danh_muc = models.CharField(max_length=100)
    trang_thai = models.CharField(max_length=20, choices=TrangThaiDanhMuc.choices)

    def __str__(self):
        return self.ten_danh_muc

    class Meta:
        db_table = 'danh_muc'
        constraints = [
            models.UniqueConstraint(name='uq_danh_muc_ma', fields=['ma_danh_muc']),
        ]

class SanPham(models.Model):
    """RPN3: bảng san_pham; module M2."""
    id = models.AutoField(primary_key=True)
    ma_san_pham = models.CharField(max_length=20)
    ten_san_pham = models.CharField(max_length=150)
    danh_muc = models.ForeignKey('m2_san_pham_gia_si.DanhMuc', on_delete=models.PROTECT, related_name='ref_san_pham_danh_muc')
    # UC25/UC26: chưa có bảng giá thì MOQ chưa được khai báo.
    moq = models.IntegerField(null=True, blank=True)
    mo_ta = models.TextField(null=True, blank=True)
    trang_thai = models.CharField(max_length=15, choices=TrangThaiSanPham.choices)
    duong_dan_anh = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return f"{self.ma_san_pham} – {self.ten_san_pham}"

    def layBacGiaHieuLuc(self, ngay=None):
        # UC26 b4, BR02: chọn một phiên bản chung cho MOQ và giá; không dùng cache moq.
        ngay = ngay if ngay is not None else timezone.localdate()
        date = BacGiaSi.objects.filter(san_pham=self, ngay_hieu_luc__lte=ngay).order_by(
            '-ngay_hieu_luc').values_list('ngay_hieu_luc', flat=True).first()
        if date is None:
            return []
        return list(BacGiaSi.objects.filter(san_pham=self, ngay_hieu_luc=date).order_by('so_luong_tu'))

    def datMOQ(self, tongSoLuong, ngay=None):
        # Bảng 4.11, BR02: tổng một sản phẩm, cộng các biến thể, không cộng chéo.
        rows = self.layBacGiaHieuLuc(ngay)
        return bool(rows) and tongSoLuong >= rows[0].so_luong_tu

    def layDonGia(self, tongSoLuong, ngay):
        # Bảng 4.11, UC26 b4: BR03 chiết khấu tính sau tại Ctrl đặt hàng, không ở đây.
        rows = self.layBacGiaHieuLuc(ngay)
        for row in rows:
            if row.so_luong_tu <= tongSoLuong and (row.so_luong_den is None or tongSoLuong <= row.so_luong_den):
                return row.don_gia
        raise ValidationError('Không có bậc giá hiệu lực phù hợp với số lượng sản phẩm.')

    def kiemTraLai(self, tongSoLuong, ngay):
        # UC07 b6, Hình 3.3 tt 23a–23b; tên theo biểu đồ, phiên bản cùng ngày tra.
        bands = self.layBacGiaHieuLuc(ngay)
        valid = self.trang_thai=='DANG_BAN' and self.datMOQ(tongSoLuong,ngay)
        return {'dang_ban':self.trang_thai=='DANG_BAN','dat_moq':valid,
                'moq':bands[0].so_luong_tu if bands else None,
                'don_gia':self.layDonGia(tongSoLuong,ngay) if valid else None}

    class Meta:
        db_table = 'san_pham'
        constraints = [
            models.UniqueConstraint(name='uq_san_pham_ma', fields=['ma_san_pham']),
            models.CheckConstraint(name='ck_san_pham_moq', condition=Q(moq__gt=0)),
            models.CheckConstraint(name='ck_san_pham_trang_thai', condition=Q(trang_thai__in=TrangThaiSanPham.values)),
        ]

class BienThe(models.Model):
    """RPN3: bảng bien_the; module M2."""
    id = models.AutoField(primary_key=True)
    san_pham = models.ForeignKey('m2_san_pham_gia_si.SanPham', on_delete=models.PROTECT, related_name='ref_bien_the_san_pham')
    sku = models.CharField(max_length=30)
    mau_sac = models.CharField(max_length=30)
    kich_thuoc = models.CharField(max_length=10)
    trang_thai = models.CharField(max_length=15, choices=TrangThaiBienThe.choices)

    def __str__(self):
        return self.sku

    class Meta:
        db_table = 'bien_the'
        constraints = [
            models.UniqueConstraint(name='uq_bien_the_to_hop', fields=['san_pham', 'mau_sac', 'kich_thuoc']),
            models.UniqueConstraint(name='uq_bien_the_sku', fields=['sku']),
            models.CheckConstraint(name='ck_bien_the_trang_thai', condition=Q(trang_thai__in=TrangThaiBienThe.values)),
        ]

class BacGiaSi(models.Model):
    """RPN3: bảng bac_gia_si; module M2."""
    id = models.AutoField(primary_key=True)
    san_pham = models.ForeignKey('m2_san_pham_gia_si.SanPham', on_delete=models.PROTECT, related_name='ref_bac_gia_si_san_pham')
    so_luong_tu = models.IntegerField()
    so_luong_den = models.IntegerField(null=True, blank=True)
    don_gia = models.DecimalField(max_digits=15, decimal_places=0)
    ngay_hieu_luc = models.DateField()

    def __str__(self):
        return f"{self.san_pham} – từ {self.so_luong_tu} ({self.ngay_hieu_luc})"

    class Meta:
        db_table = 'bac_gia_si'
        constraints = [
            models.CheckConstraint(name='ck_bac_gia_si_khoang', condition=Q(so_luong_tu__gt=0) & (Q(so_luong_den__isnull=True) | Q(so_luong_den__gte=F('so_luong_tu')))),
            models.UniqueConstraint(name='uq_bac_gia_si_phien_ban_tu', fields=['san_pham', 'ngay_hieu_luc', 'so_luong_tu']),
            ExclusionConstraint(name='ex_bac_gia_si_khong_chong_lan', expressions=[('san_pham', '='), ('ngay_hieu_luc', '='), (models.Func(F('so_luong_tu'), F('so_luong_den'), models.Value('[]'), function='int4range', output_field=IntegerRangeField()), '&&')]),
            models.CheckConstraint(name='ck_bac_gia_si_don_gia', condition=Q(don_gia__gt=0)),
        ]

class HangKhachHang(models.Model):
    """RPN3: bảng hang_khach_hang; module M2."""
    id = models.AutoField(primary_key=True)
    ma_hang = models.CharField(max_length=10)
    ten_hang = models.CharField(max_length=30)

    def __str__(self):
        return self.ten_hang

    def chinhSachHieuLuc(self, ngay):
        # Bảng 4.7: append-only; cùng ngày thì dòng tạo sau (pk lớn hơn) là phiên bản mới.
        return ChinhSachHang.objects.filter(hang_khach_hang=self, ngay_hieu_luc__lte=ngay).order_by(
            '-ngay_hieu_luc', '-pk').first()

    class Meta:
        db_table = 'hang_khach_hang'
        constraints = [
            models.UniqueConstraint(name='uq_hang_khach_hang_ma', fields=['ma_hang']),
        ]

class ChinhSachHang(models.Model):
    """RPN3: bảng chinh_sach_hang; module M2."""
    id = models.AutoField(primary_key=True)
    hang_khach_hang = models.ForeignKey('m2_san_pham_gia_si.HangKhachHang', on_delete=models.PROTECT, related_name='ref_chinh_sach_hang_hang_khach_hang')
    nguong_tu = models.DecimalField(max_digits=15, decimal_places=0)
    nguong_den = models.DecimalField(max_digits=15, decimal_places=0, null=True, blank=True)
    ty_le_chiet_khau = models.DecimalField(max_digits=5, decimal_places=2)
    han_muc = models.DecimalField(max_digits=15, decimal_places=0)
    so_ngay_no = models.IntegerField()
    ngay_hieu_luc = models.DateField()

    def __str__(self):
        return f"{self.hang_khach_hang} – hiệu lực {self.ngay_hieu_luc}"

    class Meta:
        db_table = 'chinh_sach_hang'
        constraints = [
            models.CheckConstraint(name='ck_chinh_sach_nguong_tu', condition=Q(nguong_tu__gte=0)),
            models.CheckConstraint(name='ck_chinh_sach_chiet_khau', condition=Q(ty_le_chiet_khau__gte=0, ty_le_chiet_khau__lte=100)),
            models.CheckConstraint(name='ck_chinh_sach_han_muc', condition=Q(han_muc__gte=0)),
            models.CheckConstraint(name='ck_chinh_sach_so_ngay_no', condition=Q(so_ngay_no__gte=0)),
        ]
