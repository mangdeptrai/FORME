"""Lược đồ RPN3 mục 5.4; các điều chỉnh đã duyệt ở docs/07."""
from django.db import models
from django.db.models import F, Q
from .choices import (
    LoaiGiaoDich,
    PhuongThucThanhToan,
    TrangThaiGiaoDich,
    TrangThaiKhoanPhaiThu,
    LoaiButToan,
    LoaiChiPhi,
)


class GiaoDichThanhToan(models.Model):
    """RPN3: bảng giao_dich_thanh_toan; module M5."""
    id = models.AutoField(primary_key=True)
    ma_tham_chieu = models.CharField(max_length=50)
    loai = models.CharField(max_length=5, choices=LoaiGiaoDich.choices)
    phuong_thuc = models.CharField(max_length=15, choices=PhuongThucThanhToan.choices)
    so_tien = models.DecimalField(max_digits=15, decimal_places=0)
    trang_thai = models.CharField(max_length=15, choices=TrangThaiGiaoDich.choices)
    don_hang = models.ForeignKey('m3_ban_hang.DonHang', on_delete=models.PROTECT, related_name='ref_giao_dich_thanh_toan_don_hang', null=True, blank=True)
    khoan_phai_thu = models.ForeignKey('m5_tai_chinh_cong_no.KhoanPhaiThu', on_delete=models.PROTECT, related_name='ref_giao_dich_thanh_toan_khoan_phai_thu', null=True, blank=True)
    de_nghi_hoan_tien = models.ForeignKey('m6_hau_ban_hang.DeNghiHoanTien', on_delete=models.PROTECT, related_name='ref_giao_dich_thanh_toan_de_nghi_hoan_tien', null=True, blank=True)
    giao_dich_goc = models.ForeignKey('m5_tai_chinh_cong_no.GiaoDichThanhToan', on_delete=models.PROTECT, related_name='ref_giao_dich_thanh_toan_giao_dich_goc', null=True, blank=True)
    chung_tu = models.CharField(max_length=255, null=True, blank=True)
    nguoi_xac_nhan = models.ForeignKey('m1_tai_khoan.NhanVien', on_delete=models.PROTECT, related_name='ref_giao_dich_thanh_toan_nguoi_xac_nhan', null=True, blank=True)
    thoi_diem = models.DateTimeField()

    def __str__(self):
        return self.ma_tham_chieu

    # Hình 3.15 / docs/04 mục 4.3: các cạnh hợp lệ; THANH_CONG, THAT_BAI là trạng thái kết thúc.
    CANH_HOP_LE = {
        'KHOI_TAO': {'THANH_CONG', 'CAN_DOI_SOAT', 'CHO_XAC_MINH', 'THAT_BAI'},
        'CAN_DOI_SOAT': {'THANH_CONG', 'THAT_BAI'},
        'CHO_XAC_MINH': {'THANH_CONG', 'THAT_BAI'},
    }

    @classmethod
    def tao(cls, doiTuong, soTien, trangThai, *, ma_tham_chieu, phuong_thuc, chung_tu=None, nguoi_xac_nhan=None,
            thoi_diem=None):
        # Hình 3.12 tt7 «create» tao(doiTuong, soTien, KHOI_TAO); Hình 3.14b tt5 tao(THU, THANH_CONG, chứng từ).
        from django.utils import timezone
        return cls.objects.create(ma_tham_chieu=ma_tham_chieu, loai='THU', phuong_thuc=phuong_thuc, so_tien=soTien,
                                  trang_thai=trangThai, chung_tu=chung_tu, nguoi_xac_nhan=nguoi_xac_nhan,
                                  thoi_diem=thoi_diem or timezone.now(), **doiTuong)

    def xacMinh(self, chuKy, *, soTien, ketQua):
        # Hình 3.12 tt17: xác minh chữ ký cổng trên maThamChieu|soTien|ketQua (docs/06 mục 6.2).
        import hmac
        from tich_hop.cong_thanh_toan import CongThanhToanAdapter
        return bool(chuKy) and hmac.compare_digest(CongThanhToanAdapter.kyDuLieu(self.ma_tham_chieu, soTien, ketQua),
                                                   chuKy)

    @classmethod
    def kiemTraTrung(cls, maThamChieu):
        # Hình 3.12 tt17, Hình 3.14b tt3; BR13: mã tham chiếu duy nhất, đã THANH_CONG thì không ghi lần hai.
        return cls.objects.filter(ma_tham_chieu=maThamChieu, trang_thai='THANH_CONG').exists()

    def capNhat(self, trangThai):
        # Hình 3.12 tt19/20/21: đổi trạng thái theo đúng cạnh Hình 3.15.
        from django.core.exceptions import ValidationError
        if trangThai not in self.CANH_HOP_LE.get(self.trang_thai, set()):
            raise ValidationError('Không được chuyển trạng thái giao dịch theo Hình 3.15.')
        self.trang_thai = trangThai
        self.save(update_fields=['trang_thai'])

    def layTrangThai(self):
        # Hình 3.12 tt40.
        return self.trang_thai

    class Meta:
        db_table = 'giao_dich_thanh_toan'
        constraints = [
            models.UniqueConstraint(name='uq_giao_dich_ma_tham_chieu', fields=['ma_tham_chieu']),
            models.CheckConstraint(name='ck_giao_dich_so_tien', condition=Q(so_tien__gt=0)),
            models.CheckConstraint(name='ck_giao_dich_mot_doi_tuong', condition=Q(don_hang__isnull=False, khoan_phai_thu__isnull=True, de_nghi_hoan_tien__isnull=True) | Q(don_hang__isnull=True, khoan_phai_thu__isnull=False, de_nghi_hoan_tien__isnull=True) | Q(don_hang__isnull=True, khoan_phai_thu__isnull=True, de_nghi_hoan_tien__isnull=False)),
            models.CheckConstraint(name='ck_giao_dich_hoan_lien_ket', condition=~Q(loai='HOAN') | Q(de_nghi_hoan_tien__isnull=False, giao_dich_goc__isnull=False)),
            models.CheckConstraint(name='ck_giao_dich_thu_khong_de_nghi', condition=~Q(loai='THU') | Q(de_nghi_hoan_tien__isnull=True)),
            models.CheckConstraint(name='ck_giao_dich_thanh_toan_loai', condition=Q(loai__in=LoaiGiaoDich.values)),
            models.CheckConstraint(name='ck_giao_dich_thanh_toan_phuong_thuc', condition=Q(phuong_thuc__in=PhuongThucThanhToan.values)),
            models.CheckConstraint(name='ck_giao_dich_thanh_toan_trang_thai', condition=Q(trang_thai__in=TrangThaiGiaoDich.values)),
        ]

class KhoanPhaiThu(models.Model):
    """RPN3: bảng khoan_phai_thu; module M5."""
    id = models.AutoField(primary_key=True)
    don_hang = models.ForeignKey('m3_ban_hang.DonHang', on_delete=models.PROTECT, related_name='ref_khoan_phai_thu_don_hang')
    khach_hang = models.ForeignKey('m1_tai_khoan.KhachHang', on_delete=models.PROTECT, related_name='ref_khoan_phai_thu_khach_hang')
    so_tien_goc = models.DecimalField(max_digits=15, decimal_places=0)
    so_du = models.DecimalField(max_digits=15, decimal_places=0)
    ngay_ghi_nhan = models.DateField()
    ngay_den_han = models.DateField()
    trang_thai = models.CharField(max_length=15, choices=TrangThaiKhoanPhaiThu.choices)

    def __str__(self):
        return f"Khoản phải thu – {self.don_hang}"

    @classmethod
    def tao(cls, don_hang, tongThanhToan, ngayDenHan, ngay_ghi_nhan):
        # UC13 b7, Hình3.10 tt18 «create» tao(tongThanhToan, ngayDenHan); BR14; uq_khoan_phai_thu_don.
        return cls.objects.create(don_hang=don_hang, khach_hang=don_hang.khach_hang, so_tien_goc=tongThanhToan,
                                  so_du=tongThanhToan, ngay_ghi_nhan=ngay_ghi_nhan, ngay_den_han=ngayDenHan,
                                  trang_thai='CHUA_DEN_HAN')

    def laySoDu(self):
        # Hình 3.12 tt5–6.
        return self.so_du

    def ghiThu(self, soTien):
        # Hình 3.12 tt34–35, Hình 3.14b tt11, Hình 3.16: giảm số dư; số dư = 0 -> TAT_TOAN. BR13: không âm.
        from django.core.exceptions import ValidationError
        if self.trang_thai == 'TAT_TOAN' or soTien <= 0 or soTien > self.so_du:
            raise ValidationError('Số tiền vượt số dư khoản phải thu.')
        self.so_du -= soTien
        if self.so_du == 0:
            self.trang_thai = 'TAT_TOAN'
        self.save(update_fields=['so_du', 'trang_thai'])

    def dieuChinhGiam(self, soTien):
        # Bảng 4.29 dieuChinhGiam(soTien): giảm do trả hàng (UC14 b5, Hình 3.18b tt13); số dư = 0 -> TAT_TOAN; không âm.
        from django.core.exceptions import ValidationError
        if soTien <= 0 or soTien > self.so_du:
            raise ValidationError('Số tiền giảm vượt số dư khoản phải thu.')
        self.so_du -= soTien
        if self.so_du == 0:
            self.trang_thai = 'TAT_TOAN'
        self.save(update_fields=['so_du', 'trang_thai'])

    def quaHan(self, ngay):
        # Bảng 4.29: còn số dư và đã qua ngày đến hạn (kể cả khi tác vụ chuyển QUA_HAN chưa chạy, lát 4.7).
        return self.so_du > 0 and ngay > self.ngay_den_han

    class Meta:
        db_table = 'khoan_phai_thu'
        constraints = [
            models.UniqueConstraint(name='uq_khoan_phai_thu_don', fields=['don_hang']),
            models.CheckConstraint(name='ck_khoan_phai_thu_so_du', condition=Q(so_du__gte=0) & Q(so_du__lte=F('so_tien_goc'))),
            models.CheckConstraint(name='ck_khoan_phai_thu_trang_thai', condition=Q(trang_thai__in=TrangThaiKhoanPhaiThu.values)),
        ]

class ButToanGhiNhan(models.Model):
    """RPN3: bảng but_toan_ghi_nhan; module M5."""
    id = models.AutoField(primary_key=True)
    don_hang = models.ForeignKey('m3_ban_hang.DonHang', on_delete=models.PROTECT, related_name='ref_but_toan_ghi_nhan_don_hang')
    yeu_cau_huy_tra = models.ForeignKey('m6_hau_ban_hang.YeuCauHuyTra', on_delete=models.PROTECT, related_name='ref_but_toan_ghi_nhan_yeu_cau_huy_tra', null=True, blank=True)
    loai = models.CharField(max_length=10, choices=LoaiButToan.choices)
    ngay_ghi_nhan = models.DateField()
    doanh_thu = models.DecimalField(max_digits=15, decimal_places=0)
    chiet_khau = models.DecimalField(max_digits=15, decimal_places=0)
    hang_tra_lai = models.DecimalField(max_digits=15, decimal_places=0)
    gia_von = models.DecimalField(max_digits=15, decimal_places=0)
    giam_cong_no = models.DecimalField(max_digits=15, decimal_places=0, default=0, db_default=0)

    def __str__(self):
        return f"{self.get_loai_display()} – {self.don_hang}"

    @classmethod
    def tao(cls, loai, doanhThu, chietKhau, giaVon, *, don_hang, ngay_ghi_nhan, yeu_cau_huy_tra=None, hangTraLai=0,
            giamCongNo=0):
        # UC13 b6, Hình3.10 tt17 «create» tao(BAN_HANG, doanhThu, chietKhau, giaVon), Bảng4.30.
        # Quy ước sổ (RPN3 mục 5.5.2): BAN_HANG hang_tra_lai = 0, giam_cong_no = 0 (chỉ TRA_HANG dùng). TRA_HANG (Hình
        # 3.18b tt11): doanh_thu = chiet_khau = 0, hang_tra_lai = tiền hàng trả sau chiết khấu, gia_von âm, giam_cong_no.
        return cls.objects.create(don_hang=don_hang, yeu_cau_huy_tra=yeu_cau_huy_tra, loai=loai,
                                  ngay_ghi_nhan=ngay_ghi_nhan, doanh_thu=doanhThu, chiet_khau=chietKhau,
                                  hang_tra_lai=hangTraLai, gia_von=giaVon, giam_cong_no=giamCongNo)

    class Meta:
        db_table = 'but_toan_ghi_nhan'
        constraints = [
            models.UniqueConstraint(name='uq_but_toan_ban_hang_don', fields=['don_hang'], condition=Q(loai='BAN_HANG')),
            models.UniqueConstraint(name='uq_but_toan_yeu_cau_loai', fields=['yeu_cau_huy_tra', 'loai'], condition=Q(loai__in=['TRA_HANG', 'DOI_HANG'])),
            models.CheckConstraint(name='ck_but_toan_yeu_cau_bat_buoc', condition=~Q(loai__in=['TRA_HANG', 'DOI_HANG']) | Q(yeu_cau_huy_tra__isnull=False)),
            models.CheckConstraint(name='ck_but_toan_ban_hang_khong_yeu_cau', condition=~Q(loai='BAN_HANG') | Q(yeu_cau_huy_tra__isnull=True)),
            models.CheckConstraint(name='ck_but_toan_ghi_nhan_loai', condition=Q(loai__in=LoaiButToan.values)),
        ]

class ChiPhi(models.Model):
    """RPN3: bảng chi_phi; module M5."""
    id = models.AutoField(primary_key=True)
    loai_chi_phi = models.CharField(max_length=20, choices=LoaiChiPhi.choices)
    so_tien = models.DecimalField(max_digits=15, decimal_places=0)
    ngay_phat_sinh = models.DateField()
    mo_ta = models.CharField(max_length=255, null=True, blank=True)
    chung_tu = models.CharField(max_length=255, null=True, blank=True)
    nhan_vien = models.ForeignKey('m1_tai_khoan.NhanVien', on_delete=models.PROTECT, related_name='ref_chi_phi_nhan_vien')
    phieu_kiem_ke = models.ForeignKey('m4_kho_giao_hang.PhieuKiemKe', on_delete=models.PROTECT, related_name='ref_chi_phi_phieu_kiem_ke', null=True, blank=True)
    yeu_cau_huy_tra = models.ForeignKey('m6_hau_ban_hang.YeuCauHuyTra', on_delete=models.PROTECT, related_name='ref_chi_phi_yeu_cau_huy_tra', null=True, blank=True)
    phieu_nhap = models.ForeignKey('m4_kho_giao_hang.PhieuNhap', on_delete=models.PROTECT, related_name='ref_chi_phi_phieu_nhap', null=True, blank=True)

    def __str__(self):
        return f"{self.get_loai_chi_phi_display()} – {self.ngay_phat_sinh} – {self.so_tien} đ"

    class Meta:
        db_table = 'chi_phi'
        constraints = [
            models.UniqueConstraint(name='uq_chi_phi_hang_hong_phieu_nhap', fields=['phieu_nhap'], condition=Q(loai_chi_phi='HANG_HONG')),
            models.UniqueConstraint(name='uq_chi_phi_hao_hut_kiem_ke', fields=['phieu_kiem_ke'], condition=Q(loai_chi_phi='HAO_HUT')),
            models.CheckConstraint(name='ck_chi_phi_so_tien', condition=Q(so_tien__gt=0)),
            models.CheckConstraint(name='ck_chi_phi_loai_chi_phi', condition=Q(loai_chi_phi__in=LoaiChiPhi.values)),
        ]
