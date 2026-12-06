"""Lớp thực thể. Tên bảng và tên cột theo RPN3 chương 5 (Bảng 5.4–5.9); tên trường Python trùng tên cột.
Các bảng của M1, M2, M3, M6 chỉ khai báo phần Người 3 cần; khi ghép giữ bản đầy đủ của người phụ trách."""
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import F, Q
from django.utils import timezone

from .loi import LoiNghiepVu
from .tich_hop.chu_ky import hop_le


def _enum(ten, *gia_tri):
    return models.TextChoices(ten, " ".join(gia_tri))


# ---- Giá trị liệt kê, RPN3 Bảng 4.36 ----
HinhThucTT = _enum("HinhThucTT", "TRA_TRUOC", "MUA_CHIU")
TrangThaiDon = _enum("TrangThaiDon", "CHO_THANH_TOAN", "SAN_SANG_XUAT", "DANG_CHUAN_BI", "DA_XUAT", "DANG_GIAO", "HOAN_THANH", "GIAO_THAT_BAI", "CHO_XU_LY_NGOAI_LE", "DA_HUY")
TrangThaiTT = _enum("TrangThaiTT", "CHUA_THU", "THU_MOT_PHAN", "DA_THU_DU", "DA_HOAN_MOT_PHAN", "DA_HOAN")
LyDoNgoaiLe = _enum("LyDoNgoaiLe", "QUA_HAN_GIU", "THIEU_HANG_KHI_XUAT", "DA_TT_THIEU_HANG")
TrangThaiGiu = _enum("TrangThaiGiu", "DANG_GIU", "DA_XUAT", "DA_GIAI_PHONG")
LoaiPhieuNhap = _enum("LoaiPhieuNhap", "THANH_PHAM", "HOAN_NHAP", "HANG_TRA", "DIEU_CHINH_TANG")
TrangThaiPhieu = _enum("TrangThaiPhieu", "NHAP", "DA_XAC_NHAN")
LoaiPhieuXuat = _enum("LoaiPhieuXuat", "BAN_HANG", "DOI_HANG", "DIEU_CHINH_GIAM")
TrangThaiKiemKe = _enum("TrangThaiKiemKe", "NHAP", "CHO_DUYET", "DA_DUYET", "TU_CHOI")
LoaiGiaoDich = _enum("LoaiGiaoDich", "THU", "HOAN")
PhuongThuc = _enum("PhuongThuc", "ONLINE", "CHUYEN_KHOAN", "TIEN_MAT")
TrangThaiGD = _enum("TrangThaiGD", "KHOI_TAO", "CHO_XAC_MINH", "CAN_DOI_SOAT", "THANH_CONG", "THAT_BAI")
TrangThaiKhoan = _enum("TrangThaiKhoan", "CHUA_DEN_HAN", "QUA_HAN", "TAT_TOAN")
LoaiButToan = _enum("LoaiButToan", "BAN_HANG", "TRA_HANG", "DOI_HANG")
LoaiChiPhi = _enum("LoaiChiPhi", "VAN_HANH", "BAN_HANG", "VAN_CHUYEN", "HAO_HUT", "HANG_HONG", "KHAC")
LoaiYeuCau = _enum("LoaiYeuCau", "HUY", "TRA", "DOI")
TrangThaiYeuCau = _enum("TrangThaiYeuCau", "CHO_DUYET", "DA_DUYET", "CHO_NHAN_HANG", "DA_KIEM_HANG", "DANG_GIAO_DOI", "CHO_HOAN_TIEN", "HOAN_TAT", "TU_CHOI")
TrangThaiDeNghi = _enum("TrangThaiDeNghi", "CHO_DUYET", "DA_DUYET", "DA_HOAN", "TU_CHOI")
NguonPhatSinh = _enum("NguonPhatSinh", "NGOAI_LE", "GIAO_THAT_BAI", "HUY_DON", "TRA_HANG", "DOI_HANG", "THU_SAU_HUY")
VaiTro = _enum("VaiTro", "BAN_HANG", "KHO", "KE_TOAN", "QUAN_TRI")
# RPN3 Bảng 4.36 không liệt kê giá trị của van_don.trang_thai; bộ tối thiểu từ UC13, chờ chốt ở docs/07 Q7.
TrangThaiVanDon = _enum("TrangThaiVanDon", "DA_TAO", "DA_BAN_GIAO", "GIAO_LAI", "THANH_CONG", "HOAN_HANG")


def _fk(model, **kw):
    kw.setdefault("on_delete", models.PROTECT)
    return models.ForeignKey(model, **kw)


def _enum_field(lua_chon, **kw):
    return models.CharField(max_length=30, choices=lua_chon.choices, **kw)


def _tien(**kw):
    kw.setdefault("default", 0)
    return models.DecimalField(max_digits=15, decimal_places=0, **kw)


def _ok(lua_chon):
    """Chuỗi giá trị hợp lệ của một enum, dùng trong CHECK."""
    return [v for v, _ in lua_chon.choices]


# ======================= M1 =======================
class NguoiDung(AbstractUser):
    ho_ten = models.CharField(max_length=150, blank=True)

    class Meta:
        db_table = "nguoi_dung"


class NhanVien(NguoiDung):
    ma_nhan_vien = models.CharField(max_length=20, blank=True)
    vai_tro = _enum_field(VaiTro)

    class Meta:
        db_table = "nhan_vien"


class KhachHang(NguoiDung):
    ma_khach_hang = models.CharField(max_length=20, blank=True)
    ten_cua_hang = models.CharField(max_length=150)
    dia_chi = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "khach_hang"


# ======================= M2 =======================
class SanPham(models.Model):
    ma_san_pham = models.CharField(max_length=30, unique=True)
    ten_san_pham = models.CharField(max_length=150)

    class Meta:
        db_table = "san_pham"


class BienThe(models.Model):
    san_pham = _fk(SanPham)
    sku = models.CharField(max_length=30, unique=True)
    mau_sac = models.CharField(max_length=30)
    kich_thuoc = models.CharField(max_length=10)
    trang_thai = _enum_field(_enum("TrangThaiHang", "DANG_BAN", "NGUNG_BAN"), default="DANG_BAN")

    class Meta:
        db_table = "bien_the"


# ======================= M3 =======================
class DonHang(models.Model):
    # Bảng chuyển trạng thái chép từ Hình 3.5 (docs/04 mục 4.1); không có bước nào ngoài bảng.
    CHUYEN = {
        "CHO_THANH_TOAN": {"SAN_SANG_XUAT", "CHO_XU_LY_NGOAI_LE", "DA_HUY"},
        "SAN_SANG_XUAT": {"DANG_CHUAN_BI", "DA_HUY"},
        "DANG_CHUAN_BI": {"CHO_XU_LY_NGOAI_LE", "DA_XUAT", "DA_HUY"},
        "CHO_XU_LY_NGOAI_LE": {"SAN_SANG_XUAT", "CHO_THANH_TOAN", "DA_HUY"},
        "DA_XUAT": {"DANG_GIAO", "DA_HUY"},
        "DANG_GIAO": {"DANG_GIAO", "HOAN_THANH", "GIAO_THAT_BAI"},
        "GIAO_THAT_BAI": {"DA_HUY"},
        "HOAN_THANH": set(), "DA_HUY": set(),
    }

    ma_don = models.CharField(max_length=20, unique=True)
    khach_hang = _fk(KhachHang)
    hinh_thuc_tt = _enum_field(HinhThucTT)
    trang_thai = _enum_field(TrangThaiDon)
    trang_thai_tt = _enum_field(TrangThaiTT, null=True, blank=True)
    ten_nguoi_nhan = models.CharField(max_length=150, default="")
    sdt_nhan = models.CharField(max_length=20, default="")
    dia_chi_nhan = models.CharField(max_length=255, default="")
    ma_hang_ap_dung = models.CharField(max_length=10, blank=True, default="")
    ty_le_chiet_khau = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    so_ngay_no = models.PositiveIntegerField(default=0)
    tien_hang = _tien()
    tien_chiet_khau = _tien()
    phi_van_chuyen = _tien()
    tong_thanh_toan = _tien()
    han_giu_hang = models.DateTimeField(null=True, blank=True)
    ly_do_ngoai_le = _enum_field(LyDoNgoaiLe, null=True, blank=True)
    so_lan_giu_lai = models.PositiveIntegerField(default=0)
    ngay_vao_ngoai_le = models.DateTimeField(null=True, blank=True)
    ngay_giao_thanh_cong = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "don_hang"

    def chuyen_trang_thai(self, moi, ly_do="", nguoi=None):
        """Đổi trạng thái và ghi lịch sử (chỉ thêm). Lỗi nếu cặp (cũ, mới) không có trong Hình 3.5."""
        if moi not in self.CHUYEN.get(self.trang_thai, set()):
            raise LoiNghiepVu(f"Không có bước chuyển {self.trang_thai} -> {moi} trên biểu đồ trạng thái DonHang (Hình 3.5)")
        LichSuTrangThaiDon.objects.create(don_hang=self, trang_thai_cu=self.trang_thai, trang_thai_moi=moi, ly_do=ly_do, nguoi_thuc_hien=nguoi)
        self.trang_thai = moi
        self.save()

    def chuyen_ngoai_le_do_kiem_ke(self, ly_do_ngoai_le, ly_do, nguoi=None):
        """UC18 A3: đơn đang giữ hàng sang CHO_XU_LY_NGOAI_LE. Hình 3.5 chỉ vẽ DANG_CHUAN_BI và CHO_THANH_TOAN; UC18 A3
        và TC19 cần thêm SAN_SANG_XUAT (docs/07 mục 7.6)."""
        if self.trang_thai not in ("SAN_SANG_XUAT", "CHO_THANH_TOAN", "DANG_CHUAN_BI"):
            raise LoiNghiepVu(f"Đơn ở {self.trang_thai} không có hàng đang giữ để bị ảnh hưởng bởi kiểm kê")
        LichSuTrangThaiDon.objects.create(don_hang=self, trang_thai_cu=self.trang_thai, trang_thai_moi="CHO_XU_LY_NGOAI_LE", ly_do=ly_do, nguoi_thuc_hien=nguoi)
        self.trang_thai, self.ly_do_ngoai_le, self.ngay_vao_ngoai_le = "CHO_XU_LY_NGOAI_LE", ly_do_ngoai_le, timezone.now()
        self.save()


class ChiTietDonHang(models.Model):
    don_hang = _fk(DonHang, related_name="chi_tiet")
    bien_the = _fk(BienThe)
    so_luong = models.PositiveIntegerField()
    don_gia_si = _tien()
    thanh_tien = _tien()

    class Meta:
        db_table = "chi_tiet_don_hang"


class LichSuTrangThaiDon(models.Model):
    don_hang = _fk(DonHang, related_name="lich_su")
    trang_thai_cu = _enum_field(TrangThaiDon, null=True, blank=True)
    trang_thai_moi = _enum_field(TrangThaiDon, null=True, blank=True)
    ly_do = models.CharField(max_length=255, blank=True, default="")
    nguoi_thuc_hien = _fk(NguoiDung, null=True, blank=True)
    thoi_diem = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "lich_su_trang_thai_don"


class GiuHang(models.Model):
    don_hang = _fk(DonHang, null=True, blank=True)
    yeu_cau_huy_tra = _fk("YeuCauHuyTra", null=True, blank=True)
    bien_the = _fk(BienThe)
    so_luong = models.PositiveIntegerField()
    trang_thai = _enum_field(TrangThaiGiu, default="DANG_GIU")
    het_han_luc = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "giu_hang"
        constraints = [models.CheckConstraint(condition=Q(so_luong__gt=0), name="ck_giu_hang_so_luong")]

    def con_hieu_luc(self):
        return self.trang_thai == "DANG_GIU" and (self.het_han_luc is None or self.het_han_luc > timezone.now())

    def _doi(self, moi):
        if self.trang_thai != "DANG_GIU":
            raise LoiNghiepVu("Bản ghi giữ hàng lịch sử không được kích hoạt hay đổi lại (Hình 3.6)")
        self.trang_thai = moi
        self.save()

    def xac_nhan_xuat(self): self._doi("DA_XUAT")
    def giai_phong(self): self._doi("DA_GIAI_PHONG")

    def bo_han_giu(self):
        self.het_han_luc = None
        self.save()


# ======================= M6 =======================
class YeuCauHuyTra(models.Model):
    ma_yeu_cau = models.CharField(max_length=20, default="")
    don_hang = _fk(DonHang)
    loai = _enum_field(LoaiYeuCau)
    ly_do = models.CharField(max_length=255, default="")
    trang_thai = _enum_field(TrangThaiYeuCau)
    nguoi_xu_ly = _fk(NhanVien, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "yeu_cau_huy_tra"


class ChiTietYeuCau(models.Model):
    yeu_cau_huy_tra = _fk(YeuCauHuyTra, related_name="chi_tiet")
    chi_tiet_don_hang = _fk(ChiTietDonHang)
    so_luong_yeu_cau = models.PositiveIntegerField()
    so_luong_dat = models.PositiveIntegerField(default=0)
    so_luong_loi_sx = models.PositiveIntegerField(default=0)
    so_luong_khong_nhan = models.PositiveIntegerField(default=0)
    gia_von_don_vi = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    bien_the_doi = _fk(BienThe, null=True, blank=True, related_name="+")

    class Meta:
        db_table = "chi_tiet_yeu_cau"
        constraints = [models.CheckConstraint(condition=Q(so_luong_dat__lte=F("so_luong_yeu_cau")), name="ck_ctyc_dat")]


class DeNghiHoanTien(models.Model):
    don_hang = _fk(DonHang)
    yeu_cau_huy_tra = _fk(YeuCauHuyTra, null=True, blank=True)
    nguon_phat_sinh = _enum_field(NguonPhatSinh)
    so_tien = _tien()
    trang_thai = _enum_field(TrangThaiDeNghi, default="CHO_DUYET")
    nguoi_lap = _fk(NhanVien, related_name="+")
    nguoi_duyet = _fk(NhanVien, null=True, blank=True, related_name="+")
    created_at = models.DateTimeField(default=timezone.now)
    ngay_duyet = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "de_nghi_hoan_tien"
        constraints = [models.CheckConstraint(condition=Q(so_tien__gt=0), name="ck_dnht_so_tien")]

    def duyet(self, ke_toan):
        """Chặn khi không có vai trò KE_TOAN hoặc trùng người lập (UC21 A1)."""
        if ke_toan.vai_tro != "KE_TOAN" or ke_toan.pk == self.nguoi_lap_id or self.trang_thai != "CHO_DUYET":
            return False
        self.trang_thai, self.nguoi_duyet, self.ngay_duyet = "DA_DUYET", ke_toan, timezone.now()
        self.save()
        return True

    def tu_choi(self, ke_toan):
        if self.trang_thai != "CHO_DUYET":
            raise LoiNghiepVu("Chỉ từ chối được đề nghị đang Chờ duyệt (UC21 A5)")
        self.trang_thai, self.nguoi_duyet, self.ngay_duyet = "TU_CHOI", ke_toan, timezone.now()
        self.save()


# ======================= M4 =======================
class TonKho(models.Model):
    bien_the = models.OneToOneField(BienThe, on_delete=models.PROTECT)
    ton_thuc_te = models.IntegerField(default=0)
    ton_da_giu = models.IntegerField(default=0)
    gia_von_binh_quan = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    updated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "ton_kho"
        constraints = [models.CheckConstraint(condition=Q(ton_da_giu__gte=0) & Q(ton_da_giu__lte=F("ton_thuc_te")), name="ck_ton_kho_br07")]

    @property
    def kha_dung(self):
        return self.ton_thuc_te - self.ton_da_giu

    def giu(self, so_luong):
        if so_luong <= 0:
            raise ValueError("Số lượng giữ phải lớn hơn 0")
        if self.kha_dung < so_luong:
            return False
        self.ton_da_giu += so_luong
        return True

    def giai_phong(self, so_luong):
        if not 0 <= so_luong <= self.ton_da_giu:
            raise LoiNghiepVu("Giải phóng vượt tồn đã giữ")
        self.ton_da_giu -= so_luong

    def nhap(self, so_luong, gia_von):
        """BR10: giá vốn mới = (tồn × giá cũ + nhập × giá nhập) / (tồn + nhập). Trả giá vốn bình quân sau nhập."""
        if so_luong < 0:
            raise ValueError("Số lượng nhập không âm")
        if so_luong:
            tu = self.gia_von_binh_quan * self.ton_thuc_te + Decimal(gia_von) * so_luong
            self.gia_von_binh_quan = (tu / (self.ton_thuc_te + so_luong)).quantize(Decimal("0.01"), ROUND_HALF_UP)
            self.ton_thuc_te += so_luong
        return self.gia_von_binh_quan

    def xuat(self, so_luong):
        """Giảm tồn thực tế và tồn đã giữ; trả giá vốn bình quân hiện tại (UC16)."""
        if so_luong <= 0 or so_luong > self.ton_da_giu or so_luong > self.ton_thuc_te:
            raise LoiNghiepVu("Xuất vượt tồn thực tế hoặc tồn đã giữ (BR07)")
        self.ton_thuc_te -= so_luong
        self.ton_da_giu -= so_luong
        return self.gia_von_binh_quan

    def giam_ton_thuc_te(self, so_luong):
        """Phiếu xuất điều chỉnh (UC18): không đụng tồn đã giữ, và không để tồn đã giữ vượt tồn thực tế."""
        if self.ton_thuc_te - so_luong < max(0, self.ton_da_giu):
            raise LoiNghiepVu("Điều chỉnh giảm làm tồn thực tế âm hoặc thấp hơn tồn đã giữ (UC18 A3, A4)")
        self.ton_thuc_te -= so_luong
        return self.gia_von_binh_quan

    def luu(self):
        self.updated_at = timezone.now()
        self.save()


class PhieuNhap(models.Model):
    ma_phieu = models.CharField(max_length=20, unique=True)
    loai = _enum_field(LoaiPhieuNhap)
    ngay_nhap = models.DateTimeField(default=timezone.now)
    nhan_vien = _fk(NhanVien)
    yeu_cau_huy_tra = _fk(YeuCauHuyTra, null=True, blank=True)
    phieu_xuat_goc = _fk("PhieuXuat", null=True, blank=True)
    trang_thai = _enum_field(TrangThaiPhieu, default="NHAP")
    ngay_xac_nhan = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "phieu_nhap"

    def xac_nhan(self):
        if self.trang_thai != "NHAP":
            raise LoiNghiepVu("Phiếu nhập đã xác nhận, không xác nhận lần hai")
        self.trang_thai, self.ngay_xac_nhan = "DA_XAC_NHAN", timezone.now()
        self.save()


class ChiTietPhieuNhap(models.Model):
    phieu_nhap = _fk(PhieuNhap, related_name="chi_tiet")
    bien_the = _fk(BienThe)
    so_luong = models.PositiveIntegerField()
    gia_von_don_vi = models.DecimalField(max_digits=15, decimal_places=2)
    so_luong_loi = models.PositiveIntegerField(default=0)
    so_luong_khong_nhan = models.PositiveIntegerField(default=0)
    gia_von_binh_quan_sau = models.DecimalField(max_digits=15, decimal_places=2)

    class Meta:
        db_table = "chi_tiet_phieu_nhap"
        constraints = [models.CheckConstraint(condition=Q(gia_von_don_vi__gt=0), name="ck_ctpn_gia_von")]


class PhieuXuat(models.Model):
    ma_phieu = models.CharField(max_length=20, unique=True)
    loai = _enum_field(LoaiPhieuXuat)
    don_hang = _fk(DonHang, null=True, blank=True)
    yeu_cau_huy_tra = _fk(YeuCauHuyTra, null=True, blank=True)
    ngay_xuat = models.DateTimeField(default=timezone.now)
    tong_gia_von = _tien()
    nhan_vien = _fk(NhanVien)
    trang_thai = _enum_field(TrangThaiPhieu, default="NHAP")
    ngay_xac_nhan = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "phieu_xuat"
        constraints = [models.UniqueConstraint(fields=["don_hang"], condition=Q(loai="BAN_HANG"), name="uq_phieu_xuat_don_ban_hang")]

    def them_dong(self, bien_the, so_luong, gia_von):
        """Thêm dòng xuất và cộng giá vốn vào tổng (làm tròn đồng)."""
        self.tong_gia_von += (gia_von * so_luong).quantize(Decimal("1"), ROUND_HALF_UP)
        return ChiTietPhieuXuat.objects.create(phieu_xuat=self, bien_the=bien_the, so_luong=so_luong, gia_von_don_vi=gia_von)

    def xac_nhan(self):
        self.trang_thai, self.ngay_xac_nhan = "DA_XAC_NHAN", timezone.now()
        self.save()


class ChiTietPhieuXuat(models.Model):
    phieu_xuat = _fk(PhieuXuat, related_name="chi_tiet")
    bien_the = _fk(BienThe)
    so_luong = models.PositiveIntegerField()
    gia_von_don_vi = models.DecimalField(max_digits=15, decimal_places=2)

    class Meta:
        db_table = "chi_tiet_phieu_xuat"


class PhieuKiemKe(models.Model):
    ma_phieu = models.CharField(max_length=20, unique=True)
    trang_thai = _enum_field(TrangThaiKiemKe, default="NHAP")
    nguoi_lap = _fk(NhanVien, related_name="+")
    nguoi_duyet = _fk(NhanVien, null=True, blank=True, related_name="+")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "phieu_kiem_ke"
        constraints = [models.CheckConstraint(condition=Q(nguoi_duyet__isnull=True) | ~Q(nguoi_duyet=F("nguoi_lap")), name="ck_kiem_ke_khac_nguoi")]


class ChiTietKiemKe(models.Model):
    phieu_kiem_ke = _fk(PhieuKiemKe, related_name="chi_tiet")
    bien_the = _fk(BienThe)
    ton_so_sach = models.IntegerField()
    ton_thuc_dem = models.IntegerField()

    class Meta:
        db_table = "chi_tiet_kiem_ke"
        constraints = [models.UniqueConstraint(fields=["phieu_kiem_ke", "bien_the"], name="uq_ctkk_phieu_sku"),
                       models.CheckConstraint(condition=Q(ton_thuc_dem__gte=0), name="ck_ctkk_ton_dem")]

    @property
    def chenh_lech(self):
        """Thuộc tính suy diễn tonThucDem − tonSoSach (Bảng 4.26); không lưu thành cột."""
        return self.ton_thuc_dem - self.ton_so_sach


class VanDon(models.Model):
    ma_van_don = models.CharField(max_length=40, unique=True)
    don_hang = _fk(DonHang, null=True, blank=True)
    yeu_cau_huy_tra = _fk(YeuCauHuyTra, null=True, blank=True)
    don_vi_van_chuyen = models.CharField(max_length=50)
    trang_thai = _enum_field(TrangThaiVanDon, default="DA_TAO")
    ngay_ban_giao = models.DateTimeField(null=True, blank=True)
    ngay_giao_thanh_cong = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "van_don"
        constraints = [models.UniqueConstraint(fields=["don_hang"], condition=Q(yeu_cau_huy_tra__isnull=True), name="uq_van_don_chinh")]

    def cap_nhat(self, moi):
        if self.trang_thai in ("THANH_CONG", "HOAN_HANG"):
            raise LoiNghiepVu(f"Vận đơn đã kết thúc ở {self.trang_thai}")
        self.trang_thai = moi
        if moi == "DA_BAN_GIAO":
            self.ngay_ban_giao = timezone.now()
        if moi == "THANH_CONG":
            self.ngay_giao_thanh_cong = timezone.now()
        self.save()


# ======================= M5 =======================
class KhoanPhaiThu(models.Model):
    don_hang = models.OneToOneField(DonHang, on_delete=models.PROTECT)
    khach_hang = _fk(KhachHang)
    so_tien_goc = _tien()
    so_du = _tien()
    ngay_ghi_nhan = models.DateField()
    ngay_den_han = models.DateField()
    trang_thai = _enum_field(TrangThaiKhoan, default="CHUA_DEN_HAN")

    class Meta:
        db_table = "khoan_phai_thu"
        constraints = [models.CheckConstraint(condition=Q(so_du__gte=0) & Q(so_du__lte=F("so_tien_goc")), name="ck_khoan_so_du")]

    @classmethod
    def tao(cls, don, tong, ngay):
        """UC13 b7: bằng tổng thanh toán; đến hạn = ngày giao + so_ngay_no của đơn (BR14, BR03)."""
        return cls.objects.create(don_hang=don, khach_hang=don.khach_hang, so_tien_goc=tong, so_du=tong, ngay_ghi_nhan=ngay, ngay_den_han=ngay + timedelta(days=don.so_ngay_no))

    def ghi_thu(self, so_tien):
        """Số tiền vượt số dư bị chặn (BR13, TC14); số dư không bao giờ âm."""
        if so_tien <= 0 or so_tien > self.so_du or self.trang_thai == "TAT_TOAN":
            raise LoiNghiepVu("Số tiền thu phải lớn hơn 0 và không vượt số dư còn phải thu")
        self.so_du -= so_tien
        if self.so_du == 0:
            self.trang_thai = "TAT_TOAN"
        self.save()


class GiaoDichThanhToan(models.Model):
    # Bảng chuyển trạng thái theo Hình 3.15 (docs/04 mục 4.3)
    CHUYEN = {"KHOI_TAO": {"THANH_CONG", "CAN_DOI_SOAT", "CHO_XAC_MINH", "THAT_BAI"}, "CAN_DOI_SOAT": {"THANH_CONG", "THAT_BAI"},
              "CHO_XAC_MINH": {"THANH_CONG", "THAT_BAI"}, "THANH_CONG": set(), "THAT_BAI": set()}

    ma_tham_chieu = models.CharField(max_length=50, unique=True)
    loai = _enum_field(LoaiGiaoDich)
    phuong_thuc = _enum_field(PhuongThuc)
    so_tien = _tien()
    trang_thai = _enum_field(TrangThaiGD, default="KHOI_TAO")
    don_hang = _fk(DonHang, null=True, blank=True)
    khoan_phai_thu = _fk(KhoanPhaiThu, null=True, blank=True)
    de_nghi_hoan_tien = _fk(DeNghiHoanTien, null=True, blank=True)
    giao_dich_goc = _fk("self", null=True, blank=True)
    chung_tu = models.CharField(max_length=255, blank=True, null=True)
    nguoi_xac_nhan = _fk(NhanVien, null=True, blank=True)
    thoi_diem = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "giao_dich_thanh_toan"
        constraints = [
            models.CheckConstraint(condition=Q(so_tien__gt=0), name="ck_gd_so_tien"),
            # đúng một trong ba khóa: đơn, khoản phải thu, đề nghị hoàn (Bảng 5.14)
            models.CheckConstraint(name="ck_gd_mot_doi_tuong", condition=
                (Q(don_hang__isnull=False) & Q(khoan_phai_thu__isnull=True) & Q(de_nghi_hoan_tien__isnull=True))
                | (Q(don_hang__isnull=True) & Q(khoan_phai_thu__isnull=False) & Q(de_nghi_hoan_tien__isnull=True))
                | (Q(don_hang__isnull=True) & Q(khoan_phai_thu__isnull=True) & Q(de_nghi_hoan_tien__isnull=False))),
        ]

    @classmethod
    def khoi_tao(cls, ma, loai, phuong_thuc, so_tien, **kw):
        return cls(ma_tham_chieu=ma, loai=loai, phuong_thuc=phuong_thuc, so_tien=so_tien, **kw)

    def xac_minh(self, chu_ky, ket_qua, khoa, so_tien_gui_ve):
        """HMAC-SHA256 trên maThamChieu|soTien|ketQua (docs/06 mục 6.2); sai số tiền cũng là không hợp lệ."""
        return so_tien_gui_ve is not None and Decimal(so_tien_gui_ve) == self.so_tien and hop_le(khoa, chu_ky, self.ma_tham_chieu, str(int(so_tien_gui_ve)), ket_qua)

    def cap_nhat(self, moi):
        if moi not in self.CHUYEN[self.trang_thai]:
            raise LoiNghiepVu(f"Không có bước chuyển {self.trang_thai} -> {moi} trên biểu đồ trạng thái GiaoDichThanhToan (Hình 3.15)")
        self.trang_thai = moi
        self.save()


class ButToanGhiNhan(models.Model):
    don_hang = _fk(DonHang)
    yeu_cau_huy_tra = _fk(YeuCauHuyTra, null=True, blank=True)
    loai = _enum_field(LoaiButToan)
    ngay_ghi_nhan = models.DateField()
    doanh_thu = _tien()
    chiet_khau = _tien()
    hang_tra_lai = _tien()
    gia_von = _tien()
    giam_cong_no = _tien()

    class Meta:
        db_table = "but_toan_ghi_nhan"
        constraints = [models.UniqueConstraint(fields=["don_hang"], condition=Q(loai="BAN_HANG"), name="uq_but_toan_ban_hang")]


class ChiPhi(models.Model):
    loai_chi_phi = _enum_field(LoaiChiPhi)
    so_tien = _tien()
    ngay_phat_sinh = models.DateField()
    mo_ta = models.CharField(max_length=255, blank=True, null=True)
    chung_tu = models.CharField(max_length=255, blank=True, null=True)
    nhan_vien = _fk(NhanVien)
    phieu_kiem_ke = _fk(PhieuKiemKe, null=True, blank=True)
    yeu_cau_huy_tra = _fk(YeuCauHuyTra, null=True, blank=True)
    phieu_nhap = _fk(PhieuNhap, null=True, blank=True)

    class Meta:
        db_table = "chi_phi"
        constraints = [
            models.CheckConstraint(condition=Q(so_tien__gt=0), name="ck_chi_phi_so_tien"),
            models.UniqueConstraint(fields=["phieu_nhap"], condition=Q(loai_chi_phi="HANG_HONG"), name="uq_chi_phi_hang_hong"),
            models.UniqueConstraint(fields=["phieu_kiem_ke"], condition=Q(loai_chi_phi="HAO_HUT"), name="uq_chi_phi_hao_hut"),
        ]
