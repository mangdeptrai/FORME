# 02. Cơ sở dữ liệu

Căn cứ: RPN3 chương 5 (mục 5.1–5.5) và mục 4.6 (Bảng 4.36 enum).

**Khi viết model phải mở RPN3 mục 5.4 (Bảng 5.4–5.9) lấy đúng tên cột, kiểu, ràng buộc
của từng bảng, và mục 5.5.1 (Bảng 5.10) lấy đủ khóa ngoại.** Migration sinh từ model bằng
`python manage.py makemigrations`, không viết tay trừ phần ghi ở mục 2.4. File này chỉ là bản tóm tắt
để định hướng, không dùng thay cho chương 5.

## 2.1. Quy ước (RPN3 Bảng 5.1, 5.2)

| Đối tượng | Quy tắc |
| --- | --- |
| Bảng | Tên lớp viết snake_case, số ít: `don_hang`, `chi_tiet_don_hang` |
| Khóa chính | `id INT` tự tăng → đặt `DEFAULT_AUTO_FIELD = "django.db.models.AutoField"` trong `settings.py` (mặc định của Django là `BigAutoField`, sai kiểu) |
| Kế thừa NguoiDung | `khach_hang.id` và `nhan_vien.id` vừa là PK vừa là FK → `nguoi_dung.id` |
| Khóa ngoại | `<tên_bảng>_id` |
| Mã nghiệp vụ | `ma_<đối tượng>`, UNIQUE |
| Thời gian | `created_at`, `updated_at` hoặc `ngay_<sự kiện>` |
| Trạng thái, loại | `CharField` có `choices` (`TextChoices`) **và** `CheckConstraint(... __in=[...])` trong `Meta.constraints`. `choices` của Django không tạo CHECK trong CSDL |
| Tiền | `DECIMAL(15,0)` → `DecimalField(max_digits=15, decimal_places=0)`, đơn vị đồng |
| Giá vốn đơn vị | `DECIMAL(15,2)` → `DecimalField(max_digits=15, decimal_places=2)` |
| `VARCHAR(n)`, `DATE`, `DATETIME` | `CharField(max_length=n)`, `DateField`, `DateTimeField` (lưu kèm múi giờ vì `USE_TZ = True`) |
| Ảnh | Lưu file trên đĩa máy chủ ứng dụng; CSDL chỉ lưu đường dẫn thư mục (`VARCHAR`), không BLOB |

Tạo CSDL: `CREATE DATABASE "Webbansiquanao" OWNER bansi ENCODING 'UTF8';` với chủ sở hữu là tài khoản ứng dụng.
Tên PostgreSQL lưu chính xác là `Webbansiquanao`; dấu ngoặc kép trong SQL giữ nguyên chữ hoa `W`.

### Kế thừa NguoiDung

RPN3 Bảng 5.1: mỗi lớp một bảng, `khach_hang.id` và `nhan_vien.id` vừa là khóa chính vừa là khóa ngoại tới
`nguoi_dung.id`. Django làm được bằng **kế thừa nhiều bảng**, nhưng phải khai báo khóa liên kết tường minh,
nếu không Django tạo cột `nguoidung_ptr_id` sai tên:

```python
class NguoiDung(AbstractBaseUser):            # model người dùng của dự án (AUTH_USER_MODEL)
    ten_dang_nhap = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=255, db_column="mat_khau_bam")   # RPN3: VARCHAR(255)
    last_login = None                         # RPN3 không có cột này; bỏ trường của Django
    ho_ten = models.CharField(max_length=150)
    # email, so_dien_thoai, trang_thai, so_lan_sai, khoa_den, created_at, updated_at theo Bảng 5.4
    USERNAME_FIELD = "ten_dang_nhap"

    class Meta:
        db_table = "nguoi_dung"

class KhachHang(NguoiDung):
    nguoi_dung_goc = models.OneToOneField(NguoiDung, parent_link=True, primary_key=True,
                              on_delete=models.PROTECT, db_column="id", related_name="khach_hang")
    class Meta:
        db_table = "khach_hang"

class NhanVien(NguoiDung):
    nguoi_dung_goc = models.OneToOneField(NguoiDung, parent_link=True, primary_key=True,
                              on_delete=models.PROTECT, db_column="id", related_name="nhan_vien")
    class Meta:
        db_table = "nhan_vien"
```

`NguoiDung` không kế thừa `PermissionsMixin` (sẽ sinh bảng, cột ngoài RPN3). Vai trò lấy từ
`nhan_vien.vai_tro`; người dùng có bản ghi `khach_hang` là khách hàng. Thuộc tính `is_active` mà Django cần
viết thành `@property` đọc từ `trang_thai == "HOAT_DONG"`. Trong RPN3, `NguoiDung` là lớp trừu tượng
(Bảng 4.3): không tạo bản ghi `nguoi_dung` nào mà không có `khach_hang` hoặc `nhan_vien` đi kèm.

Q8(a) đã chốt ngày 06/12/2026: thêm `phai_doi_mat_khau = models.BooleanField(default=False)` vào `NguoiDung` ở 0.2; đây là cột ngoài Bảng 5.4 RPN3, ghi sai lệch tại docs/07 mục 7.6.

## 2.2. Ba mươi mốt bảng theo module sở hữu (RPN3 Bảng 4.1, 5.3)

| Module | Bảng |
| --- | --- |
| M1 | `nguoi_dung`, `khach_hang`, `nhan_vien`, `lich_su_hang` |
| M2 | `danh_muc`, `san_pham`, `bien_the`, `bac_gia_si`, `hang_khach_hang`, `chinh_sach_hang` |
| M3 | `gio_hang`, `dong_gio_hang`, `don_hang`, `chi_tiet_don_hang`, `giu_hang`, `lich_su_trang_thai_don` |
| M4 | `ton_kho`, `phieu_nhap`, `chi_tiet_phieu_nhap`, `phieu_xuat`, `chi_tiet_phieu_xuat`, `phieu_kiem_ke`, `chi_tiet_kiem_ke`, `van_don` |
| M5 | `giao_dich_thanh_toan`, `khoan_phai_thu`, `but_toan_ghi_nhan`, `chi_phi` |
| M6 | `yeu_cau_huy_tra`, `chi_tiet_yeu_cau`, `de_nghi_hoan_tien` |
| M7 | Không sở hữu bảng. Chỉ đọc `but_toan_ghi_nhan`, `chi_phi`, `khoan_phai_thu`, `ton_kho` |

Module sở hữu là module **duy nhất** được tạo và đổi trạng thái của bảng đó; module khác chỉ đọc
hoặc gọi qua lớp điều khiển của module sở hữu. Ngoại lệ duy nhất có trong RPN3 là Hình 3.10
(`GiaoHangCtrl` tạo `ButToanGhiNhan`, `KhoanPhaiThu`), hiện thực đúng như hình.

## 2.3. Enum (RPN3 Bảng 4.36, chép nguyên văn)

```
DonHang.hinhThucTT          TRA_TRUOC, MUA_CHIU                        (cố định sau khi tạo – BR05)
DonHang.trangThai           CHO_THANH_TOAN, SAN_SANG_XUAT, DANG_CHUAN_BI, DA_XUAT, DANG_GIAO,
                            HOAN_THANH, GIAO_THAT_BAI, CHO_XU_LY_NGOAI_LE, DA_HUY
DonHang.trangThaiTT         CHUA_THU, THU_MOT_PHAN, DA_THU_DU, DA_HOAN_MOT_PHAN, DA_HOAN
                            (chỉ đơn trả trước)
DonHang.lyDoNgoaiLe         QUA_HAN_GIU, THIEU_HANG_KHI_XUAT, DA_TT_THIEU_HANG
GiuHang.trangThai           DANG_GIU, DA_XUAT, DA_GIAI_PHONG
PhieuNhap.loai              THANH_PHAM, HOAN_NHAP, HANG_TRA, DIEU_CHINH_TANG
PhieuNhap.trangThai,
PhieuXuat.trangThai         NHAP, DA_XAC_NHAN   (chỉ DA_XAC_NHAN làm thay đổi tồn và vào báo cáo)
PhieuXuat.loai              BAN_HANG, DOI_HANG, DIEU_CHINH_GIAM
PhieuKiemKe.trangThai       NHAP, CHO_DUYET, DA_DUYET, TU_CHOI
GiaoDichThanhToan.loai      THU, HOAN
GiaoDichThanhToan.phuongThuc ONLINE, CHUYEN_KHOAN, TIEN_MAT
GiaoDichThanhToan.trangThai KHOI_TAO, CHO_XAC_MINH, CAN_DOI_SOAT, THANH_CONG, THAT_BAI
KhoanPhaiThu.trangThai      CHUA_DEN_HAN, QUA_HAN, TAT_TOAN
ButToanGhiNhan.loai         BAN_HANG, TRA_HANG, DOI_HANG
ChiPhi.loaiChiPhi           VAN_HANH, BAN_HANG, VAN_CHUYEN, HAO_HUT, HANG_HONG, KHAC
YeuCauHuyTra.loai           HUY, TRA, DOI
YeuCauHuyTra.trangThai      CHO_DUYET, DA_DUYET, CHO_NHAN_HANG, DA_KIEM_HANG, DANG_GIAO_DOI,
                            CHO_HOAN_TIEN, HOAN_TAT, TU_CHOI
DeNghiHoanTien.trangThai    CHO_DUYET, DA_DUYET, DA_HOAN, TU_CHOI
DeNghiHoanTien.nguonPhatSinh NGOAI_LE, GIAO_THAT_BAI, HUY_DON, TRA_HANG, DOI_HANG, THU_SAU_HUY
NhanVien.vaiTro             BAN_HANG, KHO, KE_TOAN, QUAN_TRI
SanPham.trangThai,
BienThe.trangThai           DANG_BAN, NGUNG_BAN
```

Thêm một enum có ở RPN3 Bảng 5.4 nhưng không có ở Bảng 4.36: `NguoiDung.trangThai` = `HOAT_DONG`, `BI_KHOA`.

Hiện thực bằng `models.TextChoices` đặt trong `choices.py` của ứng dụng sở hữu. **Nhãn** (`label`) của mỗi
giá trị là đúng nhãn ở `docs/08` mục 8.6; mẫu chỉ hiện `get_<trường>_display`, không tự viết nhãn.

```python
class TrangThaiDon(models.TextChoices):
    CHO_THANH_TOAN = "CHO_THANH_TOAN", "Chờ thanh toán"
    SAN_SANG_XUAT = "SAN_SANG_XUAT", "Sẵn sàng xuất kho"
    ...
```
Không thêm giá trị nào ngoài danh sách trên.

Lưu ý `NhanVien.vaiTro` là **một giá trị** cho mỗi nhân viên, không phải quan hệ nhiều-nhiều.
Khách hàng không có cột vai trò: là khách hàng vì có bản ghi trong `khach_hang`.

## 2.4. Ràng buộc bắt buộc trong migration (RPN3 Bảng 5.11)

Mọi ràng buộc sau phải có trong CSDL (khai báo ở `Meta.constraints` của model để Django sinh vào migration),
không chỉ kiểm tra ở Python:

| Bảng | Ràng buộc |
| --- | --- |
| `ton_kho` | `CHECK (0 <= ton_da_giu AND ton_da_giu <= ton_thuc_te)`; `UNIQUE (bien_the_id)` |
| `bac_gia_si` | `CHECK (so_luong_tu > 0 AND (so_luong_den IS NULL OR so_luong_den >= so_luong_tu))`; `UNIQUE (san_pham_id, ngay_hieu_luc, so_luong_tu)` |
| `don_hang` | `CHECK (so_lan_giu_lai BETWEEN 0 AND 1)`; `ma_don UNIQUE` |
| `bien_the` | `UNIQUE (san_pham_id, mau_sac, kich_thuoc)`; `sku UNIQUE` |
| `chi_tiet_don_hang` | `UNIQUE (don_hang_id, bien_the_id)` |
| `dong_gio_hang` | `UNIQUE (gio_hang_id, bien_the_id)`; `CHECK (so_luong > 0)` |
| `gio_hang` | `khach_hang_id UNIQUE` |
| `giu_hang` | Đúng một trong `don_hang_id`, `yeu_cau_huy_tra_id` khác NULL; `UNIQUE (don_hang_id, bien_the_id)` và `UNIQUE (yeu_cau_huy_tra_id, bien_the_id)` **chỉ trên bản ghi `DANG_GIU`** |
| `phieu_xuat` | `UNIQUE (don_hang_id)` **khi** `loai = 'BAN_HANG'` |
| `phieu_nhap` | `loai IN ('HOAN_NHAP', 'HANG_TRA')` thì `phieu_xuat_goc_id NOT NULL` |
| `giao_dich_thanh_toan` | `UNIQUE (ma_tham_chieu)`; `CHECK (so_tien > 0)`; đúng một trong ba khóa ngoại đối tượng khác NULL; `HOAN` thì `de_nghi_hoan_tien_id` và `giao_dich_goc_id` NOT NULL; `THU` không gắn đề nghị hoàn |
| `khoan_phai_thu` | `UNIQUE (don_hang_id)`; `CHECK (0 <= so_du AND so_du <= so_tien_goc)` |
| `van_don` | Đúng một trong `don_hang_id`, `yeu_cau_huy_tra_id` khác NULL; `UNIQUE (don_hang_id)` |
| `de_nghi_hoan_tien` | `CHECK (nguoi_duyet_id IS NULL OR nguoi_duyet_id <> nguoi_lap_id)` |
| `phieu_kiem_ke` | `CHECK (nguoi_duyet_id IS NULL OR nguoi_duyet_id <> nguoi_lap_id)` |
| `chi_tiet_yeu_cau` | Tổng ba số lượng phân loại `<= so_luong_yeu_cau` |
| `but_toan_ghi_nhan` | Một dòng `BAN_HANG` mỗi đơn; `UNIQUE (yeu_cau_huy_tra_id, loai)` khi `loai IN ('TRA_HANG','DOI_HANG')`; với hai loại này FK yêu cầu NOT NULL |
| `chi_phi` | `UNIQUE (phieu_nhap_id)` khi `HANG_HONG`; `UNIQUE (phieu_kiem_ke_id)` khi `HAO_HUT` |

### Ràng buộc duy nhất có điều kiện trên PostgreSQL

PostgreSQL hỗ trợ chỉ mục duy nhất có điều kiện. Django sinh trực tiếp từ `UniqueConstraint(condition=...)`:

```python
class GiuHang(models.Model):
    ...
    class Meta:
        db_table = "giu_hang"
        constraints = [
            models.CheckConstraint(
                name="giu_hang_dung_mot_doi_tuong",
                condition=(Q(don_hang__isnull=False, yeu_cau_huy_tra__isnull=True)
                           | Q(don_hang__isnull=True, yeu_cau_huy_tra__isnull=False)),
            ),
            models.UniqueConstraint(
                fields=["don_hang", "bien_the"], condition=Q(trang_thai="DANG_GIU"),
                name="uq_giu_hang_dang_giu_don",
            ),
            models.UniqueConstraint(
                fields=["yeu_cau_huy_tra", "bien_the"], condition=Q(trang_thai="DANG_GIU"),
                name="uq_giu_hang_dang_giu_yeu_cau",
            ),
        ]
```

Áp dụng cùng cách cho: `phieu_xuat` (duy nhất theo đơn khi `loai = BAN_HANG`), `but_toan_ghi_nhan`
(duy nhất theo đơn khi `BAN_HANG`; duy nhất theo `(yeu_cau_huy_tra, loai)` khi `TRA_HANG`, `DOI_HANG`),
`chi_phi` (duy nhất theo `phieu_nhap` khi `HANG_HONG`, theo `phieu_kiem_ke` khi `HAO_HUT`).

Ghi chú: Django 5.1 trở lên dùng tham số `condition=` cho `CheckConstraint`; bản cũ hơn dùng `check=`.

### Bậc giá không chồng lấn

UNIQUE trên điểm bắt đầu không đủ (RPN3 Bảng 5.13 nêu ví dụ 50–199 và 100–299).

**Bắt buộc:** kiểm tra ở tầng nghiệp vụ (`SanPhamGiaSiCtrl`) trong một giao dịch đã khóa bản ghi `san_pham`
(`select_for_update()`): bậc mới [a, b]
bị từ chối nếu đã có [a′, b′] cùng `san_pham_id` và `ngay_hieu_luc` thỏa `a <= b′ AND a′ <= b`
(b rỗng là vô hạn). Đồng thời kiểm tra bậc đầu bằng MOQ, các bậc liên tục, chỉ bậc cuối có
`so_luong_den` rỗng.

**Lớp bảo vệ cuối trong CSDL**, đúng như RPN3 Bảng 5.13 gợi ý cho PostgreSQL: `ExclusionConstraint` của
`django.contrib.postgres` trên `int4range(so_luong_tu, so_luong_den, '[]')` với toán tử chồng lấn, cùng
`san_pham` và `ngay_hieu_luc` bằng nhau. Cần thêm `django.contrib.postgres` vào `INSTALLED_APPS` và bật
phần mở rộng `btree_gist` trong migration (`BtreeGistExtension()`) trước khi tạo ràng buộc.

## 2.5. Thuộc tính dẫn xuất, không lưu thành cột (RPN3 Bảng 5.14)

| Thuộc tính | Cách tính |
| --- | --- |
| Tồn khả dụng | `ton_thuc_te − ton_da_giu` |
| Dư nợ của khách | Σ `khoan_phai_thu.so_du` của khách |
| Cam kết mua chịu | Σ `don_hang.tong_thanh_toan` với `hinh_thuc_tt = MUA_CHIU`, trạng thái khác `HOAN_THANH` và `DA_HUY` |
| Hạn mức còn khả dụng | `chinh_sach_hang.han_muc − dư nợ − cam kết` |
| Chênh lệch kiểm kê | `ton_thuc_dem − ton_so_sach` |
| Đã thu của đơn trả trước | Σ `so_tien` của giao dịch `THU`, `THANH_CONG`, theo `don_hang_id`; còn phải thu = `tong_thanh_toan − đã thu` |
| Công nợ tại ngày chốt D | Σ `so_tien_goc` (ghi nhận ≤ D) − Σ THU thành công ≤ D − Σ `giam_cong_no` của TRA_HANG ≤ D; tính riêng từng khoản, không âm |
| Tồn tại ngày chốt D | `ton_thuc_te` − Σ nhập xác nhận sau D + Σ xuất xác nhận sau D |
| Doanh thu thuần | Σ `doanh_thu` − Σ `chiet_khau` − Σ `hang_tra_lai` của bút toán trong kỳ |
| Lợi nhuận gộp, kết quả kinh doanh | Doanh thu thuần − Σ `gia_von`; trừ tiếp Σ `chi_phi.so_tien` trong kỳ |

Trong model, các thuộc tính này là phương thức tính toán (ví dụ `TonKho.tonKhaDung()`) hoặc truy vấn
trong lớp điều khiển (`aggregate`, `annotate`), **không** có trường lưu.

## 2.6. Quy ước sổ ghi nhận (RPN3 sau Bảng 5.11)

| Loại bút toán | `doanh_thu` | `chiet_khau` | `hang_tra_lai` | `gia_von` | `giam_cong_no` |
| --- | --- | --- | --- | --- | --- |
| `BAN_HANG` | tiền hàng trước chiết khấu | dương | 0 | dương | – |
| `TRA_HANG` | 0 | 0 | tiền hàng sau chiết khấu của lượng chấp nhận | số đảo **âm** | phần thực trừ vào khoản phải thu |
| `DOI_HANG` | 0 | 0 | 0 | Σ (giá vốn mới − giá vốn gốc hàng cũ) | – |

Hai ý này không mâu thuẫn, đọc theo đúng RPN3 BR16 và quy ước sổ sau Bảng 5.11:

- **Số lượng** của dòng `TRA_HANG` là lượng chấp nhận = **Đạt + Lỗi SX**. `hang_tra_lai` và `gia_von` (đảo âm)
  tính trên toàn bộ lượng này (BR16 bước 1).
- **Chi phí hàng hỏng** của phần Lỗi SX (= số lượng Lỗi SX × giá vốn gốc) **không ghi vào bút toán**,
  mà ghi một dòng `chi_phi` loại `HANG_HONG` theo từng phiếu nhập (BR16 bước 3, UC17 bước 5).
  RPN3 viết: *"Phần Lỗi SX không làm thay đổi bút toán"* theo nghĩa này.

Khớp với `docs/05` mục 5.2. Ví dụ số ở RPN3 Bảng 5.12 (áo giá vốn 70, áo mới 75, giá bán 100) dùng để kiểm TC24, TC25.

## 2.7. Dữ liệu mẫu

Dữ liệu mẫu phải tái hiện được **ví dụ xuyên suốt** RPN3 mục 1.1.5 và các phác thảo chương 6:

| Dữ liệu | Giá trị |
| --- | --- |
| Hạng | Đồng: dưới 50 tr, 0%, hạn mức 0, trả trước. Bạc: 50 đến dưới 150 tr, 3%, 20 tr, 15 ngày. Vàng: từ 150 tr, 5%, 50 tr, 30 ngày (Bảng 1.6) |
| Áo thun A | MOQ 50; bậc 50–99: 120.000 đ, 100–299: 110.000 đ, từ 300: 100.000 đ; giá vốn bình quân 70.000 đ; biến thể Đen/M, Đen/L, Trắng/M, Trắng/L |
| Quần kaki K | MOQ 30 (Hình 6.4); biến thể Be/30 |
| Cửa hàng B | Hạng Bạc; dư nợ 6.000.000 đ; cam kết 2.500.000 đ |
| Nhân viên | Mỗi vai trò BAN_HANG, KHO, KE_TOAN, QUAN_TRI ít nhất một người; thêm một Kế toán thứ hai để thử tách nhiệm |

**Cẩn thận:** dư nợ và cam kết là thuộc tính dẫn xuất, nên không thể gán thẳng. Phải tạo
dữ liệu nguồn nhất quán: một đơn mua chịu cũ đã `HOAN_THANH` có `khoan_phai_thu` còn số dư
6.000.000 đ, và một đơn mua chịu `SAN_SANG_XUAT` có `tong_thanh_toan` 2.500.000 đ đang giữ hàng.
Kiểm tra bằng TC04: sau khi B đặt đơn ví dụ, hạn mức còn khả dụng phải đúng 680.000 đ.

Dữ liệu mẫu nạp bằng lệnh quản trị `python manage.py nap_du_lieu_mau` (lát 0.3), chạy lại nhiều lần không
nhân đôi. Mật khẩu tài khoản mẫu lấy từ biến môi trường `MAT_KHAU_DEMO`, băm bằng `set_password()` lúc chạy
lệnh; thiếu biến này thì lệnh dừng và báo. Không ghi mật khẩu trong mã hay migration.

## 2.8. Quyết định chi tiết lát 0.2 đã duyệt ngày 06/12/2026

- Mọi FK dùng PROTECT. Liên kết cha tên Python `nguoi_dung_goc`, SQL `id`, parent_link và primary_key đều True; không thêm cột.
- Cột chưa nêu NULL mặc định NOT NULL. Ngoại lệ: email, so_dien_thoai của nguoi_dung và trang_thai_cu của lich_su_trang_thai_don được NULL. Từ lát 1.3, san_pham.moq cũng được NULL theo UC25 b2/UC26 (quyết định người dùng), nghĩa là chưa khai báo bảng giá; giữ CHECK > 0. Các cột vốn được ghi NULL giữ nguyên.
- Thông tin nhận hàng: ten_nguoi_nhan VARCHAR(150), sdt_nhan VARCHAR(20), dia_chi_nhan VARCHAR(255).
- DanhMuc có TextChoices DANG_DUNG/NGUNG, không thêm CHECK. VanDon có TextChoices và CHECK theo docs/08.
- Ba số lượng phân loại của chi_tiet_yeu_cau NOT NULL, default 0.
- created_at dùng auto_now_add; updated_at dùng auto_now. Thời điểm nghiệp vụ và trạng thái không có default; Ctrl gán khi tạo.
- Không thêm UNIQUE/CHECK ngoài bảng đối chiếu đã được duyệt trong hội thoại. Không có trigger; quy tắc liên bảng ở docs/05 mục 5.6.
- USE_TZ=True, TIME_ZONE="Asia/Ho_Chi_Minh".
- DEFAULT được bảo đảm ở cả Python và PostgreSQL bằng `default` và `db_default` cho đúng 9 cột: nguoi_dung.so_lan_sai, nguoi_dung.phai_doi_mat_khau (False), don_hang.so_lan_giu_lai, chi_tiet_phieu_nhap.so_luong_loi, chi_tiet_phieu_nhap.so_luong_khong_nhan, but_toan_ghi_nhan.giam_cong_no và ba số lượng phân loại của chi_tiet_yeu_cau (các cột số đều 0). Sửa bằng migration bổ sung, không dựng lại CSDL.


## 2.9. Điều chỉnh MOQ ở lát 1.3

UC25 b2 không nhập MOQ; UC26 mới khai báo cùng bảng giá. RPN3 5.4 chỉ ghi CHECK > 0, không NOT NULL. Người dùng sửa ngoại lệ quyết định lát 0.2: `SanPham.moq = IntegerField(null=True, blank=True)`; NULL nghĩa là chưa khai báo bảng giá. Migration mới `m2_san_pham_gia_si/0002_moq_chua_khai_bao.py` chỉ bỏ NOT NULL, giữ `ck_san_pham_moq` (moq > 0), không đổi MOQ dữ liệu mẫu (AO-A=50, QUAN-K=30). Không nhập MOQ trong form UC25; điều kiện được bán theo bảng giá hiệu lực sẽ chặn ở lát 2.x.
