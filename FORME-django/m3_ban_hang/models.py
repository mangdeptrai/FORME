"""Lược đồ RPN3 mục 5.4; các điều chỉnh đã duyệt ở docs/07."""
from django.db import models
from django.db.models import F, Q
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

    def themDong(self, bienThe, soLuong):
        # UC06 b2, Bảng 4.15: Ctrl đã kiểm và giữ khóa giỏ trong transaction.
        row, created = DongGioHang.objects.get_or_create(
            gio_hang=self, bien_the=bienThe, defaults={'so_luong': soLuong})
        if not created:
            row.so_luong += soLuong
            row.save(update_fields=['so_luong'])
        self.save(update_fields=['updated_at'])
        return row

    def xoaDong(self, bienThe):
        # UC06 b4, Bảng 4.15: chỉ dòng thuộc chính giỏ này.
        DongGioHang.objects.filter(gio_hang=self, bien_the=bienThe).delete()
        self.save(update_fields=['updated_at'])

    def layDong(self):
        # Bảng 4.15: dữ liệu của chính giỏ; không truy cập tồn kho.
        return DongGioHang.objects.filter(gio_hang=self).select_related(
            'bien_the__san_pham__danh_muc').order_by('bien_the__san_pham_id', 'pk')

    def xoaHet(self):
        # UC07 b10, Hình 3.3 tt 39: chỉ gọi sau commit đặt thành công.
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

    @classmethod
    def taoDon(cls, **ban_chup):
        # UC07 b8, Hình 3.3 tt 33: Ctrl gán trạng thái ban đầu vì cột NOT NULL.
        return cls.objects.create(**ban_chup)

    def chuyenTrangThai(self, moi, lyDo=None, nguoi_thuc_hien=None):
        # Bảng 4.17, UC07 tt 36–37: xác nhận đích ban đầu, không tạo lịch sử trùng.
        from django.core.exceptions import ValidationError
        from django.utils import timezone
        if moi not in TrangThaiDonHang.values:
            raise ValidationError('Trạng thái đơn không hợp lệ.')
        old = self.trang_thai
        # Hình3.5/docs04: tập cạnh trạng thái; điều kiện liên bảng vẫn do Ctrl kiểm.
        allowed = {
            'CHO_THANH_TOAN': {'SAN_SANG_XUAT','CHO_XU_LY_NGOAI_LE','DA_HUY'},
            # SAN_SANG_XUAT -> CHO_XU_LY_NGOAI_LE: UC18 A3/TC19 kiểm kê giảm giải phóng phân bổ (Hình 3.5 thiếu cạnh
            # này; người soát chốt 6.1-6.2-tiep câu 1, docs/07 7.6).
            'SAN_SANG_XUAT': {'DANG_CHUAN_BI','CHO_XU_LY_NGOAI_LE','DA_HUY'},
            'DANG_CHUAN_BI': {'DA_XUAT','CHO_XU_LY_NGOAI_LE','DA_HUY'},
            'CHO_XU_LY_NGOAI_LE': {'SAN_SANG_XUAT','CHO_THANH_TOAN','DA_HUY'},
            'DA_XUAT': {'DANG_GIAO','DA_HUY'},
            'DANG_GIAO': {'HOAN_THANH','GIAO_THAT_BAI'},
            'GIAO_THAT_BAI': {'DA_HUY'},
        }
        if old != moi and moi not in allowed.get(old, set()):
            raise ValidationError('Không được chuyển trạng thái đơn theo bước này.')
        self.trang_thai = moi
        self.save(update_fields=['trang_thai'])
        if old != moi:
            LichSuTrangThaiDon.objects.create(don_hang=self,trang_thai_cu=old,trang_thai_moi=moi,
                ly_do=lyDo,nguoi_thuc_hien=nguoi_thuc_hien,thoi_diem=timezone.now())

    def layDaThu(self):
        # Bảng 5.14: số đã thu là thuộc tính dẫn xuất = Σ THU THANH_CONG gắn đơn; không lưu cột.
        from django.db.models import Sum
        from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
        return GiaoDichThanhToan.objects.filter(don_hang=self, loai='THU', trang_thai='THANH_CONG').aggregate(
            t=Sum('so_tien'))['t'] or 0

    def laySoConPhaiThu(self):
        # Hình 3.12 tt3–4: soConPhaiThu = tongThanhToan − daThu (UC08 b1, BR13).
        return max(0, self.tong_thanh_toan - self.layDaThu())

    def congDaThu(self, soTien):
        # Hình 3.12 tt22, Hình 3.14b tt6: "cộng số đã thu". Số đã thu là dẫn xuất (Bảng 5.14), nên khoản thu
        # soTien đã nằm trong Σ sau khi giao dịch THANH_CONG được ghi; trả về số đã thu mới.
        return self.layDaThu()

    def capNhatTT(self, trangThaiTT):
        # Bảng 4.17, Hình 3.12 tt23/32: cập nhật trạng thái thanh toán của đơn trả trước.
        from django.core.exceptions import ValidationError
        if trangThaiTT not in TrangThaiThanhToanDon.values:
            raise ValidationError('Trạng thái thanh toán không hợp lệ.')
        self.trang_thai_tt = trangThaiTT
        self.save(update_fields=['trang_thai_tt'])

    def ghiTienChoHoan(self, soTien):
        # Hình 3.12 tt33, UC08 A6, UC19 A4: đơn đã hủy giữ nguyên DA_HUY. "Tiền chờ hoàn" là danh sách dẫn xuất
        # (đơn DA_HUY có THU THANH_CONG chưa được hoàn đủ), không có cột riêng; danh sách hiển thị ở lát 4.4/4.5.
        return self.layDaThu()

    def capNhatLyDo(self, lyDo, ngayVaoNgoaiLe=None):
        # Bảng 4.17 capNhatLyDo(lyDo): ghi lý do ngoại lệ; ngay_vao_ngoai_le = mốc đợt ngoại lệ hiện tại (BR08).
        if lyDo not in LyDoNgoaiLe.values:
            from django.core.exceptions import ValidationError
            raise ValidationError('Lý do ngoại lệ không hợp lệ.')
        self.ly_do_ngoai_le = lyDo
        self.ngay_vao_ngoai_le = ngayVaoNgoaiLe
        self.save(update_fields=['ly_do_ngoai_le', 'ngay_vao_ngoai_le'])

    def huy(self, lyDo, nguoi_thuc_hien=None):
        # Bảng 4.17 huy(lyDo): hủy toàn bộ đơn (BR15). Ctrl đã giải phóng giữ hàng; cam kết mua chịu là dẫn xuất
        # (Bảng 5.14) nên tự hết khi đơn Đã hủy.
        self.chuyenTrangThai('DA_HUY', lyDo, nguoi_thuc_hien)

    def ghiNhanGiaoThanhCong(self, thoi_diem):
        # UC13 b6, Hình3.10 tt16, Bảng4.17: ghi mốc giao thành công của chính đơn.
        self.ngay_giao_thanh_cong = thoi_diem
        self.save(update_fields=['ngay_giao_thanh_cong'])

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

    def kiemTraConHieuLuc(self):
        # UC16 b4, Hình3.9 tt8; Bảng4.19: bỏ qua mọi bản ghi lịch sử.
        from django.utils import timezone
        return self.trang_thai == 'DANG_GIU' and (self.het_han_luc is None or self.het_han_luc > timezone.now())

    def xacNhanXuat(self):
        # UC16 b5, Hình3.9 tt13 (capNhat), Bảng4.19.
        from django.core.exceptions import ValidationError
        if not self.kiemTraConHieuLuc():
            raise ValidationError('Giữ hàng không còn hiệu lực để xuất.')
        self.trang_thai = 'DA_XUAT'
        self.save(update_fields=['trang_thai'])

    def giaiPhong(self):
        # Bảng 4.19: DANG_GIU -> DA_GIAI_PHONG; bản ghi giữ nguyên làm lịch sử, không kích hoạt lại (Hình 3.6).
        from django.core.exceptions import ValidationError
        if self.trang_thai != 'DANG_GIU':
            raise ValidationError('Chỉ giải phóng bản ghi Đang giữ.')
        self.trang_thai = 'DA_GIAI_PHONG'
        self.save(update_fields=['trang_thai'])

    def boHanGiu(self):
        # Bảng 4.19, Hình 3.12 tt24: đơn thu đủ -> hetHanLuc = null (BR08).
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

    def get_trang_thai_moi_display(self):
        # UC09: nhãn dùng đúng TextChoices của DonHang, không thay trường/migration lịch sử.
        return dict(TrangThaiDonHang.choices).get(self.trang_thai_moi,self.trang_thai_moi)

    class Meta:
        db_table = 'lich_su_trang_thai_don'
        constraints = [
        ]
