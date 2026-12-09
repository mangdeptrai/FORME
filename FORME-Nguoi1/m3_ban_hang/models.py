"""Lược đồ RPN3 mục 5.4; các điều chỉnh đã duyệt ở docs/07."""
from django.db import models
from django.db.models import F, Q
from django.utils import timezone
from .choices import (
    HinhThucThanhToan,
    TrangThaiDonHang,
    TrangThaiThanhToanDon,
    LyDoNgoaiLe,
    TrangThaiGiuHang,
)


class GioHang(models.Model):
    """RPN3: bảng gio_hang; module M3."""
    id = models.AutoField(primary_key=True)
    khach_hang = models.ForeignKey('m1_tai_khoan.KhachHang', on_delete=models.PROTECT, related_name='ref_gio_hang_khach_hang')
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Giỏ hàng – {self.khach_hang}"

    # Bảng 4.15 – gọi từ BanHangCtrl/DatHangCtrl trong transaction.
    def themDong(self, bienThe, soLuong):
        # UC06 b2: cộng dồn nếu SKU đã có; updated_at là thời điểm cập nhật giỏ.
        dong = DongGioHang.objects.select_for_update().filter(gio_hang=self, bien_the=bienThe).first()
        if dong is None:
            dong = DongGioHang.objects.create(gio_hang=self, bien_the=bienThe, so_luong=soLuong)
        else:
            dong.so_luong += soLuong
            dong.save(update_fields=['so_luong'])
        self.save(update_fields=['updated_at'])
        return dong

    def xoaDong(self, bienThe):
        # UC06 b4. Dòng giỏ là dữ liệu tạm của khách, không phải chứng từ nghiệp vụ.
        DongGioHang.objects.filter(gio_hang=self, bien_the=bienThe).delete()
        self.save(update_fields=['updated_at'])

    def layDong(self):
        # Hình 3.3 tt 9–10.
        return list(DongGioHang.objects.filter(gio_hang=self).select_related(
            'bien_the', 'bien_the__san_pham').order_by('bien_the__san_pham__ma_san_pham', 'bien_the_id'))

    def xoaHet(self):
        # Hình 3.3 tt 39: xóa toàn bộ sau khi đặt thành công.
        DongGioHang.objects.filter(gio_hang=self).delete()
        self.save(update_fields=['updated_at'])

    class Meta:
        db_table = 'gio_hang'
        constraints = [
            models.UniqueConstraint(name='uq_gio_hang_khach_hang', fields=['khach_hang']),
        ]

class DongGioHang(models.Model):
    """RPN3: bảng dong_gio_hang; module M3."""
    id = models.AutoField(primary_key=True)
    gio_hang = models.ForeignKey('m3_ban_hang.GioHang', on_delete=models.PROTECT, related_name='ref_dong_gio_hang_gio_hang')
    bien_the = models.ForeignKey('m2_san_pham_gia_si.BienThe', on_delete=models.PROTECT, related_name='ref_dong_gio_hang_bien_the')
    so_luong = models.IntegerField()

    def __str__(self):
        return f"{self.gio_hang} – {self.bien_the}"

    class Meta:
        db_table = 'dong_gio_hang'
        constraints = [
            models.UniqueConstraint(name='uq_dong_gio_hang_sku', fields=['gio_hang', 'bien_the']),
            models.CheckConstraint(name='ck_dong_gio_hang_so_luong', condition=Q(so_luong__gt=0)),
        ]

class DonHang(models.Model):
    """RPN3: bảng don_hang; module M3."""
    id = models.AutoField(primary_key=True)
    ma_don = models.CharField(max_length=20)
    khach_hang = models.ForeignKey('m1_tai_khoan.KhachHang', on_delete=models.PROTECT, related_name='ref_don_hang_khach_hang')
    hinh_thuc_tt = models.CharField(max_length=10, choices=HinhThucThanhToan.choices)
    trang_thai = models.CharField(max_length=25, choices=TrangThaiDonHang.choices)
    trang_thai_tt = models.CharField(max_length=20, choices=TrangThaiThanhToanDon.choices)
    ten_nguoi_nhan = models.CharField(max_length=150)
    sdt_nhan = models.CharField(max_length=20)
    dia_chi_nhan = models.CharField(max_length=255)
    ma_hang_ap_dung = models.CharField(max_length=10)
    ty_le_chiet_khau = models.DecimalField(max_digits=5, decimal_places=2)
    so_ngay_no = models.IntegerField()
    tien_hang = models.DecimalField(max_digits=15, decimal_places=0)
    tien_chiet_khau = models.DecimalField(max_digits=15, decimal_places=0)
    phi_van_chuyen = models.DecimalField(max_digits=15, decimal_places=0)
    tong_thanh_toan = models.DecimalField(max_digits=15, decimal_places=0)
    han_giu_hang = models.DateTimeField(null=True, blank=True)
    ly_do_ngoai_le = models.CharField(max_length=30, null=True, blank=True, choices=LyDoNgoaiLe.choices)
    so_lan_giu_lai = models.IntegerField(default=0, db_default=0)
    ngay_vao_ngoai_le = models.DateTimeField(null=True, blank=True)
    ngay_giao_thanh_cong = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.ma_don

    # docs/04 mục 4.1 (Hình 3.5): bảng chuyển trạng thái duy nhất; ngoài bảng thì ném lỗi.
    CHUA_VAN_CHUYEN = ('CHO_THANH_TOAN', 'SAN_SANG_XUAT', 'DANG_CHUAN_BI', 'CHO_XU_LY_NGOAI_LE')
    CHUYEN_HOP_LE = {
        None: {'CHO_THANH_TOAN', 'SAN_SANG_XUAT'},
        'CHO_THANH_TOAN': {'SAN_SANG_XUAT', 'CHO_XU_LY_NGOAI_LE', 'DA_HUY'},
        'SAN_SANG_XUAT': {'DANG_CHUAN_BI', 'DA_HUY'},
        'DANG_CHUAN_BI': {'CHO_XU_LY_NGOAI_LE', 'DA_XUAT', 'DA_HUY'},
        'CHO_XU_LY_NGOAI_LE': {'SAN_SANG_XUAT', 'CHO_THANH_TOAN', 'DA_HUY'},
        'DA_XUAT': {'DANG_GIAO', 'DA_HUY'},
        'DANG_GIAO': {'DANG_GIAO', 'HOAN_THANH', 'GIAO_THAT_BAI'},
        'GIAO_THAT_BAI': {'DA_HUY'},
        'HOAN_THANH': set(),
        'DA_HUY': set(),
    }

    def chuyenTrangThai(self, moi, lyDo=None, nguoi=None, cu=...):
        # Bảng 4.17, Hình 3.3 tt 36–37: đổi trạng thái và ghi một dòng lịch sử (chỉ thêm).
        cu = self.trang_thai if cu is ... else cu
        if moi not in self.CHUYEN_HOP_LE.get(cu, set()):
            raise ValueError(f'Không có bước chuyển {cu} → {moi} trên Hình 3.5.')
        self.trang_thai = moi
        if self.pk:
            self.save(update_fields=['trang_thai'])
        LichSuTrangThaiDon.objects.create(don_hang=self, trang_thai_cu=cu, trang_thai_moi=moi,
                                          ly_do=lyDo, nguoi_thuc_hien=nguoi, thoi_diem=timezone.now())

    def ghiGhiChuNgoaiLe(self, lyDo, nguoi):
        # Q6 (docs/07): ngày hẹn kiểm tra lại ghi vào lich_su_trang_thai_don.ly_do, không đổi trạng thái.
        LichSuTrangThaiDon.objects.create(don_hang=self, trang_thai_cu=self.trang_thai,
                                          trang_thai_moi=self.trang_thai, ly_do=lyDo,
                                          nguoi_thuc_hien=nguoi, thoi_diem=timezone.now())

    def layTongThanhToan(self):
        return self.tong_thanh_toan

    def capNhatTT(self, trangThaiTT):
        self.trang_thai_tt = trangThaiTT
        self.save(update_fields=['trang_thai_tt'])

    def capNhatLyDo(self, lyDo):
        # Bảng 5.6: lý do ngoại lệ đi kèm trạng thái CHO_XU_LY_NGOAI_LE.
        self.ly_do_ngoai_le = lyDo
        self.save(update_fields=['ly_do_ngoai_le'])

    def huy(self, lyDo, nguoi=None):
        # BR15: hủy toàn bộ; giải phóng giữ hàng do Ctrl làm trong cùng transaction.
        self.han_giu_hang = None
        self.ly_do_ngoai_le = None
        self.ngay_vao_ngoai_le = None
        self.save(update_fields=['han_giu_hang', 'ly_do_ngoai_le', 'ngay_vao_ngoai_le'])
        self.chuyenTrangThai('DA_HUY', lyDo, nguoi)

    class Meta:
        db_table = 'don_hang'
        constraints = [
            models.CheckConstraint(name='ck_don_hang_so_lan_giu_lai', condition=Q(so_lan_giu_lai__gte=0, so_lan_giu_lai__lte=1)),
            models.UniqueConstraint(name='uq_don_hang_ma_don', fields=['ma_don']),
            models.CheckConstraint(name='ck_don_hang_cac_khoan_tien', condition=Q(tien_hang__gte=0, tien_chiet_khau__gte=0, phi_van_chuyen__gte=0, tong_thanh_toan__gte=0)),
            models.CheckConstraint(name='ck_don_hang_hinh_thuc_tt', condition=Q(hinh_thuc_tt__in=HinhThucThanhToan.values)),
            models.CheckConstraint(name='ck_don_hang_trang_thai', condition=Q(trang_thai__in=TrangThaiDonHang.values)),
            models.CheckConstraint(name='ck_don_hang_trang_thai_tt', condition=Q(trang_thai_tt__in=TrangThaiThanhToanDon.values)),
            models.CheckConstraint(name='ck_don_hang_ly_do_ngoai_le', condition=Q(ly_do_ngoai_le__isnull=True) | Q(ly_do_ngoai_le__in=LyDoNgoaiLe.values)),
        ]

class ChiTietDonHang(models.Model):
    """RPN3: bảng chi_tiet_don_hang; module M3."""
    id = models.AutoField(primary_key=True)
    don_hang = models.ForeignKey('m3_ban_hang.DonHang', on_delete=models.PROTECT, related_name='ref_chi_tiet_don_hang_don_hang')
    bien_the = models.ForeignKey('m2_san_pham_gia_si.BienThe', on_delete=models.PROTECT, related_name='ref_chi_tiet_don_hang_bien_the')
    so_luong = models.IntegerField()
    don_gia_si = models.DecimalField(max_digits=15, decimal_places=0)
    thanh_tien = models.DecimalField(max_digits=15, decimal_places=0)

    def __str__(self):
        return f"{self.don_hang} – {self.bien_the}"

    class Meta:
        db_table = 'chi_tiet_don_hang'
        constraints = [
            models.UniqueConstraint(name='uq_chi_tiet_don_hang_sku', fields=['don_hang', 'bien_the']),
            models.CheckConstraint(name='ck_chi_tiet_don_so_luong', condition=Q(so_luong__gt=0)),
        ]

class GiuHang(models.Model):
    """RPN3: bảng giu_hang; module M3."""
    id = models.AutoField(primary_key=True)
    don_hang = models.ForeignKey('m3_ban_hang.DonHang', on_delete=models.PROTECT, related_name='ref_giu_hang_don_hang', null=True, blank=True)
    yeu_cau_huy_tra = models.ForeignKey('m6_hau_ban_hang.YeuCauHuyTra', on_delete=models.PROTECT, related_name='ref_giu_hang_yeu_cau_huy_tra', null=True, blank=True)
    bien_the = models.ForeignKey('m2_san_pham_gia_si.BienThe', on_delete=models.PROTECT, related_name='ref_giu_hang_bien_the')
    so_luong = models.IntegerField()
    trang_thai = models.CharField(max_length=15, choices=TrangThaiGiuHang.choices)
    het_han_luc = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Giữ hàng – {self.don_hang if self.don_hang_id else self.yeu_cau_huy_tra} – {self.bien_the}"

    # Bảng 4.19, Hình 3.6. Bản ghi đã DA_XUAT/DA_GIAI_PHONG không bao giờ kích hoạt lại.
    def kiemTraConHieuLuc(self, luc=None):
        luc = luc or timezone.now()
        return self.trang_thai == 'DANG_GIU' and (self.het_han_luc is None or self.het_han_luc > luc)

    def _doi(self, moi):
        if self.trang_thai != 'DANG_GIU':
            raise ValueError(f'GiuHang {self.pk} không ở DANG_GIU (Hình 3.6).')
        self.trang_thai = moi
        self.save(update_fields=['trang_thai'])

    def xacNhanXuat(self):
        self._doi('DA_XUAT')

    def giaiPhong(self):
        self._doi('DA_GIAI_PHONG')

    def boHanGiu(self):
        # BR08: đơn thu đủ thì giữ đến khi xuất kho hoặc hủy.
        self.het_han_luc = None
        self.save(update_fields=['het_han_luc'])

    class Meta:
        db_table = 'giu_hang'
        constraints = [
            models.CheckConstraint(name='giu_hang_dung_mot_doi_tuong', condition=Q(don_hang__isnull=False, yeu_cau_huy_tra__isnull=True) | Q(don_hang__isnull=True, yeu_cau_huy_tra__isnull=False)),
            models.UniqueConstraint(name='uq_giu_hang_dang_giu_don', fields=['don_hang', 'bien_the'], condition=Q(trang_thai='DANG_GIU')),
            models.UniqueConstraint(name='uq_giu_hang_dang_giu_yeu_cau', fields=['yeu_cau_huy_tra', 'bien_the'], condition=Q(trang_thai='DANG_GIU')),
            models.CheckConstraint(name='ck_giu_hang_so_luong', condition=Q(so_luong__gt=0)),
            models.CheckConstraint(name='ck_giu_hang_trang_thai', condition=Q(trang_thai__in=TrangThaiGiuHang.values)),
        ]

class LichSuTrangThaiDon(models.Model):
    """RPN3: bảng lich_su_trang_thai_don; module M3."""
    id = models.AutoField(primary_key=True)
    don_hang = models.ForeignKey('m3_ban_hang.DonHang', on_delete=models.PROTECT, related_name='ref_lich_su_trang_thai_don_don_hang')
    trang_thai_cu = models.CharField(max_length=25, null=True, blank=True)
    trang_thai_moi = models.CharField(max_length=25)
    ly_do = models.CharField(max_length=255, null=True, blank=True)
    nguoi_thuc_hien = models.ForeignKey('m1_tai_khoan.NguoiDung', on_delete=models.PROTECT, related_name='ref_lich_su_trang_thai_don_nguoi_thuc_hien', null=True, blank=True)
    thoi_diem = models.DateTimeField()

    def __str__(self):
        return f"{self.don_hang} – {self.trang_thai_moi} ({self.thoi_diem})"

    class Meta:
        db_table = 'lich_su_trang_thai_don'
        constraints = [
        ]
