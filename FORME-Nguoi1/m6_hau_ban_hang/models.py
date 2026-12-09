"""Lược đồ RPN3 mục 5.4; các điều chỉnh đã duyệt ở docs/07."""
from decimal import Decimal, ROUND_HALF_UP

from django.db import models
from django.db.models import F, Q
from django.utils import timezone
from .choices import (
    LoaiYeuCau,
    TrangThaiYeuCau,
    TrangThaiDeNghiHoan,
    NguonDeNghiHoan,
)


class YeuCauHuyTra(models.Model):
    """RPN3: bảng yeu_cau_huy_tra; module M6."""
    id = models.AutoField(primary_key=True)
    ma_yeu_cau = models.CharField(max_length=20)
    don_hang = models.ForeignKey('m3_ban_hang.DonHang', on_delete=models.PROTECT, related_name='ref_yeu_cau_huy_tra_don_hang')
    loai = models.CharField(max_length=5, choices=LoaiYeuCau.choices)
    ly_do = models.CharField(max_length=255)
    trang_thai = models.CharField(max_length=15, choices=TrangThaiYeuCau.choices)
    nguoi_xu_ly = models.ForeignKey('m1_tai_khoan.NhanVien', on_delete=models.PROTECT, related_name='ref_yeu_cau_huy_tra_nguoi_xu_ly', null=True, blank=True)
    duong_dan_anh_bang_chung = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.ma_yeu_cau

    # docs/04 mục 4.5 (Hình 3.19): bảng chuyển trạng thái duy nhất của yêu cầu.
    CHUYEN_HOP_LE = {
        'CHO_DUYET': {'TU_CHOI', 'DA_DUYET'},
        'DA_DUYET': {'HOAN_TAT', 'CHO_HOAN_TIEN', 'CHO_NHAN_HANG'},
        'CHO_NHAN_HANG': {'CHO_NHAN_HANG', 'DA_KIEM_HANG'},
        'DA_KIEM_HANG': {'TU_CHOI', 'DANG_GIAO_DOI', 'CHO_HOAN_TIEN', 'HOAN_TAT'},
        'DANG_GIAO_DOI': {'DANG_GIAO_DOI', 'HOAN_TAT', 'CHO_HOAN_TIEN'},
        'CHO_HOAN_TIEN': {'CHO_HOAN_TIEN', 'HOAN_TAT'},
        'HOAN_TAT': set(),
        'TU_CHOI': set(),
    }
    DANG_XU_LY = ('CHO_DUYET', 'DA_DUYET', 'CHO_NHAN_HANG', 'DA_KIEM_HANG', 'DANG_GIAO_DOI', 'CHO_HOAN_TIEN')

    def chuyenTrangThai(self, moi):
        if moi not in self.CHUYEN_HOP_LE.get(self.trang_thai, set()):
            raise ValueError(f'Không có bước chuyển {self.trang_thai} → {moi} trên Hình 3.19.')
        self.trang_thai = moi
        self.save(update_fields=['trang_thai'])

    def kiemTraThoiHan(self, luc=None):
        # Bảng 4.32, BR16, TC26: xét tại thời điểm khách gửi (created_at), không xét lại khi duyệt.
        from django.conf import settings
        luc = luc or self.created_at or timezone.now()
        giao = self.don_hang.ngay_giao_thanh_cong
        return giao is not None and luc <= giao + settings.BANSI['THOI_HAN_DOI_TRA']

    def duyet(self, nhanVien):
        self.nguoi_xu_ly = nhanVien
        self.save(update_fields=['nguoi_xu_ly'])
        self.chuyenTrangThai('DA_DUYET')

    def tuChoi(self, lyDo=None):
        self.chuyenTrangThai('TU_CHOI')

    def tinhGiaTriTra(self, cac_dong=None):
        # BR16: Σ số lượng chấp nhận × đơn giá sỉ × (1 − tỷ lệ chiết khấu) theo đơn gốc.
        # Làm tròn đến đồng trên tổng bằng ROUND_HALF_UP (cùng cách docs/05 5.7; ghi docs/07 7.6).
        cac_dong = cac_dong if cac_dong is not None else self.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.select_related(
            'chi_tiet_don_hang')
        ty_le = self.don_hang.ty_le_chiet_khau
        tong = sum(((d.so_luong_dat + d.so_luong_loi_sx) * d.chi_tiet_don_hang.don_gia_si
                    * (Decimal(100) - ty_le) / Decimal(100) for d in cac_dong), Decimal(0))
        return tong.quantize(Decimal('1'), rounding=ROUND_HALF_UP)

    def hoanTat(self):
        self.chuyenTrangThai('HOAN_TAT')

    class Meta:
        db_table = 'yeu_cau_huy_tra'
        constraints = [
            models.UniqueConstraint(name='uq_yeu_cau_huy_tra_ma', fields=['ma_yeu_cau']),
            models.CheckConstraint(name='ck_yeu_cau_huy_tra_loai', condition=Q(loai__in=LoaiYeuCau.values)),
            models.CheckConstraint(name='ck_yeu_cau_huy_tra_trang_thai', condition=Q(trang_thai__in=TrangThaiYeuCau.values)),
        ]

class ChiTietYeuCau(models.Model):
    """RPN3: bảng chi_tiet_yeu_cau; module M6."""
    id = models.AutoField(primary_key=True)
    yeu_cau_huy_tra = models.ForeignKey('m6_hau_ban_hang.YeuCauHuyTra', on_delete=models.PROTECT, related_name='ref_chi_tiet_yeu_cau_yeu_cau_huy_tra')
    chi_tiet_don_hang = models.ForeignKey('m3_ban_hang.ChiTietDonHang', on_delete=models.PROTECT, related_name='ref_chi_tiet_yeu_cau_chi_tiet_don_hang')
    so_luong_yeu_cau = models.IntegerField()
    so_luong_dat = models.IntegerField(default=0, db_default=0)
    so_luong_loi_sx = models.IntegerField(default=0, db_default=0)
    so_luong_khong_nhan = models.IntegerField(default=0, db_default=0)
    gia_von_don_vi = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    bien_the_doi = models.ForeignKey('m2_san_pham_gia_si.BienThe', on_delete=models.PROTECT, related_name='ref_chi_tiet_yeu_cau_bien_the_doi', null=True, blank=True)

    def __str__(self):
        return f"{self.yeu_cau_huy_tra} – {self.chi_tiet_don_hang.bien_the}"

    # Bảng 4.33.
    def soLuongChapNhan(self):
        return self.so_luong_dat + self.so_luong_loi_sx

    def giaTriGiaVonDao(self):
        return (self.soLuongChapNhan() * (self.gia_von_don_vi or Decimal(0))).quantize(
            Decimal('1'), rounding=ROUND_HALF_UP)

    def giaTriHangHong(self):
        return (self.so_luong_loi_sx * (self.gia_von_don_vi or Decimal(0))).quantize(
            Decimal('1'), rounding=ROUND_HALF_UP)

    class Meta:
        db_table = 'chi_tiet_yeu_cau'
        constraints = [
            models.CheckConstraint(name='ck_chi_tiet_yeu_cau_tong_phan_loai', condition=Q(so_luong_yeu_cau__gte=F('so_luong_dat') + F('so_luong_loi_sx') + F('so_luong_khong_nhan'))),
            models.CheckConstraint(name='ck_chi_tiet_yeu_cau_so_luong', condition=Q(so_luong_yeu_cau__gt=0)),
            models.CheckConstraint(name='ck_chi_tiet_yeu_cau_phan_loai', condition=Q(so_luong_dat__gte=0, so_luong_loi_sx__gte=0, so_luong_khong_nhan__gte=0)),
        ]

class DeNghiHoanTien(models.Model):
    """RPN3: bảng de_nghi_hoan_tien; module M6."""
    id = models.AutoField(primary_key=True)
    don_hang = models.ForeignKey('m3_ban_hang.DonHang', on_delete=models.PROTECT, related_name='ref_de_nghi_hoan_tien_don_hang')
    yeu_cau_huy_tra = models.ForeignKey('m6_hau_ban_hang.YeuCauHuyTra', on_delete=models.PROTECT, related_name='ref_de_nghi_hoan_tien_yeu_cau_huy_tra', null=True, blank=True)
    nguon_phat_sinh = models.CharField(max_length=15, choices=NguonDeNghiHoan.choices)
    so_tien = models.DecimalField(max_digits=15, decimal_places=0)
    trang_thai = models.CharField(max_length=15, choices=TrangThaiDeNghiHoan.choices)
    nguoi_lap = models.ForeignKey('m1_tai_khoan.NhanVien', on_delete=models.PROTECT, related_name='ref_de_nghi_hoan_tien_nguoi_lap')
    nguoi_duyet = models.ForeignKey('m1_tai_khoan.NhanVien', on_delete=models.PROTECT, related_name='ref_de_nghi_hoan_tien_nguoi_duyet', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    ngay_duyet = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Đề nghị hoàn tiền #{self.pk} – {self.don_hang}"

    CON_HIEU_LUC = ('CHO_DUYET', 'DA_DUYET', 'DA_HOAN')

    @classmethod
    def tao(cls, soTien, nguonPhatSinh, nguoiLap, donHang, yeuCau=None):
        # Bảng 4.34: NV bán hàng lập; Kế toán duyệt ở UC21 (lát 4.5, người khác làm).
        return cls.objects.create(don_hang=donHang, yeu_cau_huy_tra=yeuCau, nguon_phat_sinh=nguonPhatSinh,
                                  so_tien=soTien, trang_thai='CHO_DUYET', nguoi_lap=nguoiLap)

    class Meta:
        db_table = 'de_nghi_hoan_tien'
        constraints = [
            models.CheckConstraint(name='ck_de_nghi_hoan_tach_nhiem', condition=Q(nguoi_duyet__isnull=True) | ~Q(nguoi_duyet=F('nguoi_lap'))),
            models.CheckConstraint(name='ck_de_nghi_hoan_so_tien', condition=Q(so_tien__gt=0)),
            models.CheckConstraint(name='ck_de_nghi_hoan_tien_trang_thai', condition=Q(trang_thai__in=TrangThaiDeNghiHoan.values)),
            models.CheckConstraint(name='ck_de_nghi_hoan_tien_nguon_phat_sinh', condition=Q(nguon_phat_sinh__in=NguonDeNghiHoan.values)),
        ]
