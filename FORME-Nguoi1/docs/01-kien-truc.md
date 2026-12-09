# 01. Kiến trúc

Căn cứ: RPN3 mục 1.6 (module), mục 3.1 (Biên – Điều khiển – Thực thể), mục 4.8 (Bảng 4.38,
Hình 4.3 biểu đồ thành phần, Hình 4.4 biểu đồ triển khai).

## 1.1. Ba tầng và các thành phần

Biểu đồ thành phần Hình 4.3 có các thành phần sau. Cấu trúc dự án Django phản ánh đúng từng cái:

| Thành phần trên Hình 4.3 | Hiện thực Django | Thư mục |
| --- | --- | --- |
| TangTrinhBay / CongKhachHang | Mẫu Django phía khách hàng | `templates/congkhachhang/` |
| TangTrinhBay / TrangQuanTri | Mẫu Django nội bộ | `templates/trangquantri/` |
| APIGateway | Ứng dụng `apigateway`: middleware chặn theo tiền tố đường dẫn và vai trò, mixin kiểm vai trò cho view, trang lỗi chung, thẻ mẫu dùng chung (định dạng tiền, nhãn trạng thái) | `apigateway/` |
| M1 TaiKhoan | Ứng dụng Django | `m1_tai_khoan/` |
| M2 SanPhamGiaSi | Ứng dụng Django | `m2_san_pham_gia_si/` |
| M3 BanHang | Ứng dụng Django | `m3_ban_hang/` |
| M4 KhoGiaoHang (subsystem: Kho, GiaoHang) | Một ứng dụng, hai mô-đun điều khiển | `m4_kho_giao_hang/dieu_khien/kho.py`, `.../giao_hang.py` |
| M5 TaiChinhCongNo | Ứng dụng Django | `m5_tai_chinh_cong_no/` |
| M6 HauBanHang | Ứng dụng Django | `m6_hau_ban_hang/` |
| M7 BaoCao | Ứng dụng Django, **không có model**, chỉ đọc | `m7_bao_cao/` |
| TacVuDinhKy | Ứng dụng có lệnh quản trị `tac_vu_dinh_ky`, lớp `TacVuDinhKy` | `tac_vu_dinh_ky/` |
| TangDuLieu / CSDLBanSi | PostgreSQL, cơ sở dữ liệu `Webbansiquanao`; ORM của Django | – |
| TichHop / CongThanhToanAdapter | Lớp trừu tượng + bản giả lập | `tich_hop/cong_thanh_toan.py` |
| TichHop / VanChuyenAdapter | Lớp trừu tượng + bản giả lập | `tich_hop/van_chuyen.py` |
| «system» Cổng thanh toán, Đơn vị vận chuyển | Trang giả lập, **không thuộc hệ thống** | `gia_lap/` |

CSDL `Webbansiquanao` hiện thực thành phần `CSDLBanSi` ở Hình 4.3.

Quy tắc phụ thuộc theo mũi tên Hình 4.3: tầng trình bày → APIGateway → các module; module → tầng dữ liệu
và tích hợp. M7 chỉ đọc. Không có chiều ngược lại.

RPN3 mục 1.6 ghi rõ: module là ranh giới trách nhiệm **bên trong một ứng dụng duy nhất**, một máy chủ ứng
dụng, một cơ sở dữ liệu. Lời gọi giữa các lớp điều khiển là lời gọi Python trong cùng tiến trình.
**Không tách dịch vụ.**

Model đặt trong ứng dụng của **module sở hữu** (RPN3 Bảng 4.1). Ví dụ `TonKho` ở `m4_kho_giao_hang`
dù được vẽ ở cụm Sản phẩm; `LichSuHang` ở `m1_tai_khoan`. Khóa ngoại sang ứng dụng khác viết dạng chuỗi
`"m3_ban_hang.DonHang"` để tránh nhập vòng.

## 1.2. Ánh xạ Biên – Điều khiển – Thực thể sang Django

| Loại trong RPN3 mục 3.1 | Hiện thực Django | Trách nhiệm |
| --- | --- | --- |
| Lớp biên `Form*` | **Class-based view** (kế thừa `django.views.View` hoặc `TemplateView`) tên `Form*`, trong `views.py` của ứng dụng | Nhận yêu cầu, kiểm tra dữ liệu nhập cơ bản, gọi lớp điều khiển, trả template. **Không chứa nghiệp vụ** |
| Lớp biên hệ thống ngoài `*Adapter` | Lớp trừu tượng (`abc.ABC`) trong `tich_hop/` | Giao tiếp với hệ thống ngoài |
| Lớp điều khiển `*Ctrl`, `TacVuDinhKy` | **Lớp Python thuần**, trong `dieu_khien.py` (hoặc gói `dieu_khien/`) của ứng dụng | Toàn bộ nghiệp vụ, giao dịch, khóa, kiểm tra BR |
| Lớp thực thể | `models.Model` trong `models.py` | Trường, ràng buộc, phương thức đổi trạng thái của chính nó theo chương 4 |

Lớp kiểm tra dữ liệu nhập của Django (`forms.Form`) là **lớp kỹ thuật**, đặt tên `DuLieu*`
(ví dụ `DuLieuDatHang`) để không nhầm với lớp biên `Form*` của RPN3.

Lớp điều khiển khởi tạo theo từng yêu cầu, nhận người dùng hiện tại qua tham số:
`DatHangCtrl(nguoi_dung=request.user).xacNhanDat(don_nhap)`. Kiểm tra vai trò và chủ sở hữu nằm **trong**
lớp điều khiển (Bảng 4.37 dòng cuối), view chỉ chặn thêm một lớp ngoài.

Phương thức thực thể giữ đúng tên RPN3 mục 4.4 (ví dụ `TonKho.giu(so_luong)`, `TonKho.xuat(so_luong)`,
`DonHang.chuyenTrangThai(...)`, `GiuHang.xacNhanXuat()`). Logic đổi trạng thái của chính một thực thể đặt
trong model; logic phối hợp nhiều thực thể đặt trong lớp điều khiển.

Ví dụ khung:

```python
# m3_ban_hang/views.py
class FormDatHang(VaiTroYeuCau, View):
    vai_tro = "KHACH_HANG"

    def post(self, request):
        du_lieu = DuLieuDatHang(request.POST)
        if not du_lieu.is_valid():
            return render(request, "congkhachhang/kh04_gio_hang.html", {"du_lieu": du_lieu})
        try:
            ket_qua = DatHangCtrl(nguoi_dung=request.user).xacNhanDat(du_lieu.thanh_don_nhap())
        except LoiNghiepVu as loi:          # bắt ở lớp biên, không bắt trong giao dịch
            return render(request, ..., {"loi": loi})
        return redirect("m3_ban_hang:chi_tiet_don", ma_don=ket_qua.ma_don)
```

## 1.3. Lớp biên và lớp điều khiển

### Lớp RPN3 đã đặt tên (Bảng 3.1)

| Loại | Lớp | Use Case |
| --- | --- | --- |
| Biên | `FormDangNhap` | UC02 |
| Biên | `FormGioHang`, `FormDatHang` | UC06, UC07 |
| Biên | `FormThanhToan` | UC08 |
| Biên | `FormDonNgoaiLe` | UC12 |
| Biên | `FormGiaoHang` | UC13 |
| Biên | `FormXetDuyetYeuCau` | UC14 |
| Biên | `FormNhapKho`, `FormXuatKho`, `FormNhanHangTra` | UC15, UC16, UC17 |
| Biên | `FormGhiThu`, `FormCongNo` | UC19, UC20 |
| Biên | `FormBaoCao` | UC23, UC24 |
| Biên hệ thống ngoài | `CongThanhToanAdapter`, `VanChuyenAdapter` | UC08, UC21, UC13 |
| Điều khiển | `XacThucCtrl` | UC02, UC03 |
| Điều khiển | `DatHangCtrl` | UC07, UC12 |
| Điều khiển | `ThanhToanCtrl` | UC08, UC19, UC21 |
| Điều khiển | `KhoCtrl` | UC15, UC16, UC17, UC18 |
| Điều khiển | `GiaoHangCtrl` | UC13 |
| Điều khiển | `HauBanHangCtrl` | UC14 |
| Điều khiển | `BaoCaoCtrl` | UC23, UC24 |
| Điều khiển | `TacVuDinhKy` | hết hạn giữ hàng, xét hạng, đối soát cổng, chuyển nợ quá hạn |

### Lớp bổ sung để phủ đủ 29 UC

RPN3 chỉ đặt tên lớp cho các UC có biểu đồ hành vi. Các UC còn lại cần lớp để chạy.
Tên bổ sung lấy **đúng tên thành phần trên Hình 4.3** hoặc đúng quy ước mục 3.1,
không đặt tên tùy ý. Toàn bộ được ghi ở `docs/07` để nhóm cập nhật tài liệu.

| Loại | Lớp | Use Case | Căn cứ đặt tên |
| --- | --- | --- | --- |
| Điều khiển | `TaiKhoanCtrl` | UC01, UC28 | Thành phần "M1 TaiKhoan" |
| Điều khiển | `SanPhamGiaSiCtrl` | UC25, UC26, UC27 | Thành phần "M2 SanPhamGiaSi" |
| Điều khiển | `BanHangCtrl` | UC04, UC05, UC06, UC09 | Thành phần "M3 BanHang" |
| Điều khiển | `TaiChinhCongNoCtrl` | UC11, UC20, UC22 | Thành phần "M5 TaiChinhCongNo" |
| Điều khiển | `KhoCtrl` (mở rộng) | thêm UC29 | UC29 thuộc thành phần Kho |
| Điều khiển | `HauBanHangCtrl` (mở rộng) | thêm UC10 | UC10 thuộc thành phần HauBanHang |
| Biên | `FormDangKy` | UC01 | "liên kết Đăng ký (form)", Bảng 6.3 |
| Biên | `FormDoiMatKhau` | UC03 | "hộp thoại Đổi mật khẩu", Bảng 6.3 |
| Biên | `FormNguoiDung` | UC28 | "tab Người dùng", Bảng 6.3 |
| Biên | `FormSanPham` | UC25 | "tab Sản phẩm", Bảng 6.3 |
| Biên | `FormBangGia` | UC26 | "tab Bảng giá", Bảng 6.3 |
| Biên | `FormChinhSachHang` | UC27 | màn hình NB-04 Chính sách hạng |
| Biên | `FormDanhSachSanPham` | UC04 | màn hình KH-02 |
| Biên | `FormChiTietSanPham` | UC05 | màn hình KH-03 |
| Biên | `FormDonHang` | UC09 | màn hình KH-05 |
| Biên | `FormYeuCauHuyTra` | UC10 | "hộp thoại Gửi yêu cầu hủy, trả, đổi", Bảng 6.3 |
| Biên | `FormCongNoCaNhan` | UC11 | "trang Công nợ của khách", Bảng 6.3 |
| Biên | `FormKiemKe` | UC18 | "tab Kiểm kê", Bảng 6.3 |
| Biên | `FormTraCuuTon` | UC29 | "tab Tra cứu tồn", Bảng 6.3 |
| Biên | `FormHoanTien` | UC21 | "tab Tiền chờ hoàn – Đề nghị hoàn", Bảng 6.3 |
| Biên | `FormChiPhi` | UC22 | "tab Chi phí", Bảng 6.3 |

Ghi chú về luồng gọi giữa module: biểu đồ tuần tự UC13 (Hình 3.10) cho thấy `GiaoHangCtrl`
tạo trực tiếp `ButToanGhiNhan` và `KhoanPhaiThu`. Hiện thực đúng như hình.
Không tự "sửa cho chuẩn" bằng cách chuyển qua `ThanhToanCtrl`.

## 1.4. Cấu trúc thư mục

```
FORME-django/
├── AGENTS.md, BRIEF.md, PLAN.md, NOTES.md, README.md, PROMPT-CODEX.md
├── docs/                          # thiết kế hiện thực
├── tai-lieu-goc/                  # RPN3 + 46 hình, chỉ đọc
├── tham-khao/                     # giao diện mẫu cũ, chỉ đọc
├── manage.py
├── requirements.txt               # ghi phiên bản cụ thể
├── .env.mau                       # mẫu biến môi trường, không chứa giá trị thật
├── forme/                         # dự án: settings.py, urls.py, wsgi.py
├── apigateway/                    # middleware, mixin vai trò, trang lỗi, templatetags dùng chung
│   ├── menu.py                     # cấu hình menu duy nhất + context processor giao_dien
│   ├── quyen.py                    # mixin và middleware quyền
│   ├── templatetags/forme.py        # màu trạng thái, định dạng tiền
│   └── management/commands/nap_du_lieu_mau.py  # dữ liệu mẫu lát 0.3
├── m1_tai_khoan/                  # NguoiDung, KhachHang, NhanVien, LichSuHang
│   ├── models.py
│   ├── dieu_khien.py              # XacThucCtrl, TaiKhoanCtrl
│   ├── views.py                   # FormDangNhap, FormDangKy, FormDoiMatKhau, FormNguoiDung
│   ├── du_lieu.py                 # DuLieu* (django.forms)
│   ├── xac_thuc.py                # backend phiên; xác thực chuyển vào XacThucCtrl
│   ├── urls.py
│   └── migrations/
├── m2_san_pham_gia_si/            # DanhMuc, SanPham, BienThe, BacGiaSi, HangKhachHang, ChinhSachHang
├── m3_ban_hang/                   # GioHang, DongGioHang, DonHang, ChiTietDonHang, GiuHang, LichSuTrangThaiDon
├── m4_kho_giao_hang/              # TonKho, PhieuNhap, ChiTietPhieuNhap, PhieuXuat, ChiTietPhieuXuat,
│   └── dieu_khien/                #   PhieuKiemKe, ChiTietKiemKe, VanDon
│       ├── kho.py                 # KhoCtrl
│       └── giao_hang.py           # GiaoHangCtrl
├── m5_tai_chinh_cong_no/          # GiaoDichThanhToan, KhoanPhaiThu, ButToanGhiNhan, ChiPhi
├── m6_hau_ban_hang/               # YeuCauHuyTra, ChiTietYeuCau, DeNghiHoanTien
├── m7_bao_cao/                    # không có model
├── tac_vu_dinh_ky/
│   ├── dieu_khien.py              # TacVuDinhKy
│   └── management/commands/tac_vu_dinh_ky.py
├── tich_hop/                      # CongThanhToanAdapter, VanChuyenAdapter + bản giả lập
├── gia_lap/                       # trang giả lập hệ thống ngoài, KHÔNG phải UC
├── templates/
│   ├── congkhachhang/             # layout.html, kh01..kh05, đăng ký, công nợ cá nhân
│   ├── trangquantri/              # layout.html, nb01..nb05, các tab, báo cáo
│   └── gia_lap/
├── static/
│   ├── css/forme.css
│   ├── img/logo-shirt.svg
│   └── js/                        # chỉ mở hộp thoại, chuyển tab, vẽ biểu đồ Dashboard
└── tinh_huong/                    # test tự động TC01–TC34: test_tc01_moq_thieu.py ...
```

Mỗi ứng dụng `m*` có cùng bộ file như `m1_tai_khoan`. Các ứng dụng đều khai báo trong `INSTALLED_APPS`.
Không cài `django.contrib.admin`.

## 1.5. Cấu hình

`forme/settings.py` đọc mọi giá trị bí mật từ biến môi trường:

| Biến môi trường | Dùng cho |
| --- | --- |
| `DJANGO_SECRET_KEY` | `SECRET_KEY` |
| `DJANGO_DEBUG` | `DEBUG` (mặc định tắt) |
| `DB_NAME` (mặc định `Webbansiquanao`), `DB_USER`, `DB_PASSWORD`, `DB_HOST` (mặc định `localhost`), `DB_PORT` (mặc định `5432`) | `DATABASES` với `ENGINE = "django.db.backends.postgresql"` |
| `KHOA_KY_CONG_THANH_TOAN`, `KHOA_KY_VAN_CHUYEN` | Chữ ký HMAC giả lập (`docs/06`) |

Các giá trị khác trong `settings.py`:

```python
LANGUAGE_CODE = "vi"
TIME_ZONE = "Asia/Ho_Chi_Minh"
USE_TZ = True
# Chỉ khai báo từ lát 0.2, trước migrate đầu tiên:
AUTH_USER_MODEL = "m1_tai_khoan.NguoiDung"
AUTHENTICATION_BACKENDS = ["m1_tai_khoan.xac_thuc.XacThucTenEmailSdt"]
LOGIN_URL = "/dang-nhap"
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
BANSI = { ... }   # tham số nghiệp vụ, xem docs/05 mục 5.5
```

Q9 đã chốt: lát 0.1 chưa khai báo `AUTH_USER_MODEL`, chưa bật auth/session, không migrate; trang chủ không dùng session hay đăng nhập. Lát 0.2 dựng đủ 31 model rồi mới bật auth/session, khai báo custom user và migrate lần đầu. Trước 0.2 có bất kỳ bảng nào thì dừng báo người dùng.

Ghi log nhật ký đăng nhập và thao tác ra `logs/forme.log` bằng `LOGGING` của Django (không ghi vào bảng).

## 1.6. Triển khai

Hình 4.4: một máy chủ ứng dụng, một máy chủ CSDL; CSDL chỉ nhận kết nối từ máy chủ ứng dụng; người dùng và
hệ thống ngoài đi qua HTTPS.

Khi chạy trên máy để demo: một máy, `python manage.py runserver` ở `http://localhost:8000`, PostgreSQL cổng
5432 chỉ lắng nghe `localhost`. HTTPS chưa bật ở môi trường demo; ghi vào báo cáo là khác biệt có chủ ý so với
Hình 4.4.
