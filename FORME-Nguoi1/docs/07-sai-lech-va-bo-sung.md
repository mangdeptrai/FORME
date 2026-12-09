# 07. Sai lệch, bổ sung và câu hỏi chờ quyết định

Giảng viên đối chiếu RPN3 với website. Mọi chỗ code khác hoặc thêm so với RPN3 đều phải ghi ở đây,
để nhóm kịp cập nhật tài liệu hoặc giải thích khi vấn đáp. Một sai lệch không được ghi là một câu
hỏi không trả lời được.

## 7.1. Cần nhóm quyết định trước khi code phần liên quan

RPN3 không nêu đủ thông tin cho các điểm dưới. **Agent không được tự quyết.** Mỗi điểm có
đề xuất; nhóm chọn đề xuất hoặc cách khác, rồi ghi kết quả vào cột cuối.

| # | Điểm thiếu | Nơi gặp | Đề xuất | Nhóm chốt |
| --- | --- | --- | --- | --- |
| Q1 | **Cách tính phí vận chuyển.** RPN3 chỉ có ví dụ 150.000 đ (mục 1.1.5, Hình 6.4), không nêu công thức | UC07 b4 | Một tham số cố định `BANSI["PHI_VAN_CHUYEN"] = 150000` trong `settings.py` | Chốt theo đề xuất – 06/12/2026 |
| Q2 | **NV bán hàng lập đề nghị hoàn ở đâu** cho nguồn `THU_SAU_HUY`, `NGOAI_LE`, `GIAO_THAT_BAI`. Bảng 6.3 chỉ ghi hộp thoại "Lập đề nghị hoàn" ở tab Yêu cầu của NB-01; danh sách "Tiền chờ hoàn" lại đặt ở NB-03 (Kế toán) | UC08 A6, UC12 b5, UC13 A3, UC19 A4 | Cùng hộp thoại "Lập đề nghị hoàn" đặt trên chi tiết đơn ở NB-01 (đơn ngoại lệ, tab Giao hàng); NB-01 có thêm danh sách Tiền chờ hoàn chỉ đọc để NV thấy việc cần làm | Chốt theo đề xuất – 06/12/2026 |
| Q3 | **Kế toán xử lý giao dịch `CAN_DOI_SOAT` ở màn hình nào.** Hình 3.15 có hai bước "Kế toán xác nhận hợp lệ / từ chối", UC08 A4 ghi "Kế toán kiểm tra", nhưng không UC nào mô tả màn hình | Hình 3.15 | Một danh sách giao dịch `CAN_DOI_SOAT` trên NB-03, hai nút Xác nhận / Từ chối, thuộc `ThanhToanCtrl` | Chốt theo đề xuất – 06/12/2026 |
| Q4 | **"Thông báo cho khách, NV bán hàng"** xuất hiện ở nhiều UC nhưng 31 bảng không có bảng thông báo | UC07, UC10, UC12, UC13, UC16, UC14 | Không thêm bảng. "Thông báo" = việc xuất hiện trong hàng đợi của người nhận (NB-01, NB-02, NB-03) và trạng thái hiện trên KH-05, kèm ghi log | Chốt theo đề xuất – 06/12/2026 |
| Q5 | **"Đề nghị kiểm kê" sinh từ UC16 A1** không có bảng hay trạng thái riêng | UC16 A1, UC18 mô tả | Không thêm bảng. Tab Kiểm kê hiện danh sách SKU của các đơn đang có lý do `THIEU_HANG_KHI_XUAT` (truy vấn) | Chốt theo đề xuất – 06/12/2026 |
| Q7 | **Ngưỡng "sắp hết"** ở lưới màu × kích thước. RPN3 chỉ nêu ba nhãn còn hàng, sắp hết, hết hàng | UC05 b3 | Tham số `BANSI["NGUONG_SAP_HET"]` trong `settings.py`, mặc định khi tồn khả dụng dưới MOQ của sản phẩm | Chốt theo đề xuất – 06/12/2026 |
| Q6 | **"NV ghi ngày hẹn kiểm tra lại"** nhưng `don_hang` không có cột ngày hẹn | UC12 A1 | Ghi vào `lich_su_trang_thai_don.ly_do` dạng văn bản, không thêm cột | Chốt theo đề xuất – 06/12/2026 |
| Q8 | **"Nhân viên mới phải đổi mật khẩu ở lần đăng nhập đầu"** nhưng `nguoi_dung` (Bảng 5.4) không có cột nào lưu việc này, và không suy ra chắc chắn được từ các cột hiện có | UC03 mô tả, UC28 b5 | Hai cách, nhóm chọn một: **(a)** thêm cột `phai_doi_mat_khau BOOLEAN NOT NULL DEFAULT FALSE` vào `nguoi_dung`, ghi vào 7.6 là sai lệch so với Bảng 5.4 và bổ sung vào báo cáo; **(b)** không thêm cột, không bắt buộc, chỉ hiện lời nhắc đổi mật khẩu trên trang chủ nhân viên mới. Đề xuất: **(a)**, vì đúng luồng UC28 b5 | Chốt theo đề xuất – 06/12/2026; chọn phương án a |

Q8 chặn lát 1.2, Q7 chặn lát 2.1, Q1 chặn lát 2.3, Q2 chặn lát 4.4, Q3 chặn lát 4.8 trong `PLAN.md`. Người dùng chốt trước khi tới các lát đó.

### Điểm cần làm rõ khi rà soát ngày 06/12/2026 (đã chốt)

| # | Điểm cần làm rõ | Ảnh hưởng | Đề xuất để người dùng quyết định | Nhóm chốt |
| --- | --- | --- | --- | --- |
| Q9 | `docs/01` đặt `AUTH_USER_MODEL = "m1_tai_khoan.NguoiDung"` ngay từ cấu hình; lát 0.1 yêu cầu `check` và `migrate`, nhưng lát 0.2 mới tạo 31 model và migration đầu tiên. Django yêu cầu model người dùng tùy chỉnh có trong migration đầu tiên của ứng dụng, không nên migrate bằng `auth.User` rồi đổi sau. | Chặn việc chốt phạm vi và bằng chứng migration của lát 0.1 | Chuyển model `NguoiDung` đúng Bảng 5.4 và migration cần thiết sang 0.1; hoặc lùi bằng chứng `migrate` sang 0.2 và ghi rõ cấu hình trung gian. | Chốt lùi migrate – 06/12/2026: 0.1 không migrate, chưa khai báo AUTH_USER_MODEL, trang chủ không dùng session/đăng nhập; 0.2 tạo đủ 31 model gồm cột Q8, khai báo AUTH_USER_MODEL rồi migrate lần đầu. Trước 0.2 có bất kỳ bảng nào thì dừng báo người dùng. |

Căn cứ kỹ thuật Q9: [tài liệu Django 5.2 về model người dùng tùy chỉnh](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/#changing-to-a-custom-user-model-mid-project).

Các điểm rà soát đã chốt ngày 06/12/2026:

- docs/06: gộp tự hủy sau 72 giờ vào hết hạn giữ hàng theo BR08, đúng bốn nhóm.
- UC23.4 A3: lọc theo khách hoặc danh mục thì để trống cả dòng Chi phí và dòng Kết quả kinh doanh, kèm ghi chú "chỉ tính cho toàn doanh nghiệp"; đồng bộ PLAN và docs/09.
- PLAN cột Chờ: Q4 ở 2.4, Q5 ở 3.3, Q6 ở 4.4.

## 7.2. Lớp bổ sung để phủ đủ 29 UC

RPN3 Bảng 3.1 chỉ đặt tên lớp cho các UC có biểu đồ hành vi. Các lớp dưới đây được thêm để chạy
được, tên đặt theo đúng quy ước mục 3.1 hoặc theo tên thành phần Hình 4.3. Nhóm nên bổ sung
vào Bảng 3.1 của báo cáo.

| Loại | Lớp | UC | Căn cứ đặt tên |
| --- | --- | --- | --- |
| Điều khiển | `TaiKhoanCtrl` | UC01, UC28 | Thành phần "M1 TaiKhoan" |
| Điều khiển | `SanPhamGiaSiCtrl` | UC25, UC26, UC27 | Thành phần "M2 SanPhamGiaSi" |
| Điều khiển | `BanHangCtrl` | UC04, UC05, UC06, UC09 | Thành phần "M3 BanHang" |
| Điều khiển | `TaiChinhCongNoCtrl` | UC11, UC20, UC22 | Thành phần "M5 TaiChinhCongNo" |
| Mở rộng phạm vi | `KhoCtrl` | thêm UC29 | UC29 thuộc thành phần Kho |
| Mở rộng phạm vi | `HauBanHangCtrl` | thêm UC10 | UC10 thuộc thành phần HauBanHang |
| Biên kỹ thuật | `FormDangXuat`, `FormTrangTam` | UC02, khung 0.4 | Đăng xuất POST và năm trang chủ tạm theo yêu cầu đã duyệt; không thêm màn hình nghiệp vụ |
| Kỹ thuật | `DuLieuDangNhap`, `XacThucTenEmailSdt`, `VaiTroYeuCau`, `BaoVeNoiBo`, `LoiDangNhap` | UC02, quyền truy cập | Form nhập, backend phiên, mixin/middleware và lỗi trả về cho view |
| Biên kỹ thuật | `FormTrangChu` | Không thuộc UC | Trang chủ trống của khung 0.1, không nghiệp vụ/session/đăng nhập |
| Biên | `FormDangKy`, `FormDoiMatKhau`, `FormNguoiDung` | UC01, UC03, UC28 | Bảng 6.3 |
| Kỹ thuật | `DuLieuBangGia`, `DuLieuBacGia`, `BoDuLieuBacGia`, `LoiBangGia`, `CanhBaoGiaTang` | UC26 | Form/formset cơ bản, lỗi dòng và cảnh báo xác nhận A2; không thêm bảng/trường |
| Kỹ thuật | `DuLieuDanhMuc`, `DuLieuSanPham`, `DuLieuBienThe`, `BoDuLieuBienThe`, `LoiDuLieuSanPham` | UC25 | Django Form/formset kiểm nhập cơ bản và lỗi trường; Ctrl xử lý nghiệp vụ |
| Biên | `FormSanPham`, `FormBangGia`, `FormChinhSachHang` | UC25, UC26, UC27 | Bảng 6.3, NB-04 |
| Biên | `FormDanhSachSanPham`, `FormChiTietSanPham`, `FormDonHang` | UC04, UC05, UC09 | KH-02, KH-03, KH-05 |
| Biên | `FormYeuCauHuyTra`, `FormCongNoCaNhan` | UC10, UC11 | Bảng 6.3 |
| Biên | `FormKiemKe`, `FormTraCuuTon` | UC18, UC29 | Bảng 6.3 |
| Biên | `FormHoanTien`, `FormChiPhi` | UC21, UC22 | Bảng 6.3 |

## 7.3. Phương thức điều khiển bổ sung

Các phương thức đánh dấu `(bổ sung)` ở `docs/03`. Tên đặt theo động từ trong bảng đặc tả.
Nhóm bổ sung vào mô tả lớp nếu muốn.

Agent ghi thêm vào bảng này mỗi khi tạo một phương thức công khai mới ở lớp `*Ctrl`
mà RPN3 không có trên biểu đồ tuần tự.

| Lớp | Phương thức | UC, bước |
| --- | --- | --- |
| `SanPhamGiaSiCtrl` | `layDanhSachBangGia()`, `layBangGia(san_pham_id)`, `taoPhienBanBangGia(san_pham_id, moq, ngay_hieu_luc, cac_bac, xac_nhan_gia_tang)` | UC26 b1–4, A1–A3; Bảng 2.7 không có biểu đồ tuần tự |
| `SanPham` | `layBacGiaHieuLuc(ngay=None)` | Helper chọn cùng một phiên bản cho datMOQ/layDonGia (hai tên giữ đúng Bảng 4.11) |
| `SanPhamGiaSiCtrl` | `layTrangSanPham()`, `layFormSanPham(san_pham_id)` | UC25 b1: tải danh sách/form, quyền xóa và ghi chú bảng giá |
| `SanPhamGiaSiCtrl` | `luuDanhMuc(du_lieu, danh_muc_id)` | UC25 b1, b4–5 / A1: thêm/sửa danh mục |
| `SanPhamGiaSiCtrl` | `luuSanPham(du_lieu, cac_bien_the, san_pham_id, anh)` | UC25 b2–5: một transaction sản phẩm + biến thể + tồn mới |
| `SanPhamGiaSiCtrl` | `goiYSku(ma_san_pham, mau_sac, kich_thuoc)`, `luuBienThe(san_pham_id, du_lieu, bien_the_id)` | UC25 b3–5: gợi ý SKU, QTV sửa được; lưu biến thể |
| `SanPhamGiaSiCtrl` | `xoaDanhMuc(id)`, `xoaSanPham(id)`, `xoaBienThe(id)`, `ngungBan(san_pham_id, bien_the_id)` | UC25 A2: chặn xóa đã phát sinh; cho xóa chưa phát sinh và tồn 0, chỉ POST có CSRF |
| `XacThucCtrl` | `dangXuat()` | Thao tác đăng xuất POST đã duyệt ở lát 0.4; gọi logout của Django |

## 7.4. Chi tiết hiện thực (không đổi nghiệp vụ)

Những điểm sau là cách hiện thực kỹ thuật, không thêm chức năng, nhưng nên ghi vào báo cáo
phần cài đặt để giảng viên không bất ngờ.

| Điểm | Lý do |
| --- | --- |
| Python, Django, PostgreSQL thay cho gợi ý "Java Spring" trong RPN3 Bảng 4.38 | Bảng 4.38 chỉ là gợi ý; nhóm quen Python; PostgreSQL thuộc lựa chọn RPN3 cho phép |
| Lớp `Form*` là class-based view của Django, lớp `*Ctrl` là lớp Python thuần | Giữ đúng ngữ nghĩa Biên – Điều khiển của RPN3 mục 3.1 |
| Phương thức điều khiển giữ camelCase như thông điệp biểu đồ tuần tự | Để đối chiếu RPN3; trái thói quen PEP 8 có chủ ý |
| Lớp kiểm tra dữ liệu nhập của Django đặt tên `DuLieu*` | Tránh nhầm với lớp biên `Form*` |
| Ràng buộc duy nhất có điều kiện dùng `UniqueConstraint(condition=...)` của PostgreSQL; bậc giá dùng thêm `ExclusionConstraint` | RPN3 Bảng 5.13 nêu PostgreSQL làm được bằng EXCLUDE |
| Kế thừa `NguoiDung` bằng kế thừa nhiều bảng của Django, khóa liên kết đặt tên `id` | Đúng RPN3 Bảng 5.1 |
| Django tự tạo bảng của chính nó (`django_migrations`, `django_session`, `django_content_type`, `auth_permission`, ...) | Bảng hạ tầng của framework, không chứa dữ liệu nghiệp vụ, không tính vào 31 bảng |
| Nhật ký đăng nhập, nhật ký thao tác ghi ra **file log** | RPN3 UC22 b5: "không lưu trong 31 bảng nghiệp vụ" |
| Phiên đăng nhập lưu ở bảng `django_session` | Hạ tầng của framework; UC03 "hủy các phiên khác" do Django tự làm khi đổi mật khẩu |
| Tham số thời hạn giữ hàng, ngoại lệ, đổi trả, phí vận chuyển đặt trong `settings.py` | RPN3 Bảng 1.2 gọi là tham số cấu hình nhưng 31 bảng không có bảng tham số |
| Tác vụ định kỳ là lệnh quản trị Django, chạy lặp khi demo hoặc qua Task Scheduler | Django không có bộ hẹn giờ sẵn |
| Cổng thanh toán, vận chuyển là giả lập sau adapter | RPN3 Kết luận: tích hợp thật là bước tiếp theo |
| Môi trường demo chưa bật HTTPS | Khác Hình 4.4; chỉ chạy trên máy cá nhân |
| Ảnh lưu trên đĩa máy chủ, CSDL lưu đường dẫn thư mục | Đúng RPN3 Bảng 5.2 |

## 7.5. Ghi chú về UC28 A1

`NhanVien.vaiTro` trong RPN3 là **một giá trị** (Bảng 4.36). Vì vậy một nhân viên không thể đồng
thời giữ vai trò lập (BAN_HANG, KHO) và vai trò duyệt (KE_TOAN) theo cấu trúc dữ liệu. Vẫn hiện
thực kiểm tra ở UC28 b4 cho đúng luồng, và kiểm tra `nguoi_duyet_id ≠ nguoi_lap_id` ở từng chứng từ
(`de_nghi_hoan_tien`, `phieu_kiem_ke`). Không đổi thành quan hệ nhiều vai trò.

## 7.6. Nhật ký sai lệch phát sinh khi code

Thêm dòng mới, không xóa dòng cũ.

| Ngày | Lát | UC / BR | Nội dung sai lệch | Lý do | Đã sửa tài liệu? |
| --- | --- | --- | --- | --- | --- |
| 06/12/2026 | 1.3 | UC25 b2, UC26 / RPN3 5.4 | Sửa riêng san_pham.moq từ NOT NULL thành NULL; NULL = chưa khai báo bảng giá; giữ CHECK > 0 | Người dùng sửa quyết định “? → NOT NULL” của lát 0.2 cho riêng cột MOQ vì UC25 không nhập MOQ | docs/02 2.8–2.9, model và migration 0002; MOQ mẫu giữ nguyên |
| 06/12/2026 | 0.6 | UC02 / Hình 6.1 | Hiện số lần thử còn lại cho tài khoản tồn tại; tên không tồn tại chỉ báo câu chung, nên người ngoài phân biệt được tài khoản có tồn tại hay không | Chấp nhận vì bám thiết kế Hình 6.1, phạm vi bài tập lớn; người dùng đã chốt | Đã ghi tại đây; số lần do XacThucCtrl tính, view không tính |
| 06/12/2026 | 0.6 | Thương hiệu / chương 6 | Tên thương hiệu FORME thay cho “SỈ QUẦN ÁO B2B” và “QUẢN LÝ BÁN SỈ – NỘI BỘ” trên phác thảo chương 6 | Quyết định nhóm ở docs/08 mục 8.1; bố cục, chữ menu, nhãn trường giữ đúng hình | docs/08 và template dùng FORME; tài liệu gốc giữ nguyên |
| 06/12/2026 | 0.2, 1.2 | UC03, UC28 / Q8 | Thêm `nguoi_dung.phai_doi_mat_khau BOOLEAN NOT NULL DEFAULT FALSE`, ngoài Bảng 5.4 RPN3 | Người dùng chọn Q8(a) để bắt buộc đổi mật khẩu lần đầu | Đã cập nhật docs/02 và PLAN; báo cáo RPN3 cần bổ sung, tài liệu gốc giữ nguyên |

### Bổ sung quyết định lát 0.2 – 06/12/2026

| Ngày | Lát | UC / BR | Nội dung sai lệch | Lý do | Đã sửa tài liệu? |
| --- | --- | --- | --- | --- | --- |
| 06/12/2026 | 0.2 | Kế thừa / Bảng 5.4 | Tên trường Python liên kết cha là nguoi_dung_goc; SQL vẫn là id, parent_link=True, primary_key=True, PROTECT, related_name khach_hang/nhan_vien | Django cấm che trường id của cha cụ thể; người dùng duyệt ngoại lệ tên Python | docs/02 đã sửa; RPN3 gốc giữ nguyên |
| 06/12/2026 | 0.2 | UC13 b3, b4, A2, A3, b6; Hình 3.10 tt14 | Bổ sung rõ enum VanDon: DA_TAO, DANG_GIAO, GIAO_LAI, HOAN_HANG, THANH_CONG; TextChoices và CHECK | Chốt tập mã còn thiếu từ các bước UC13 theo chỉ định người dùng | docs/08 đã thêm nhãn; RPN3 gốc giữ nguyên |

Các điểm lược đồ khác đã được duyệt: PROTECT toàn bộ FK; mặc định NOT NULL cho ô chưa rõ với ba ngoại lệ tại docs/02 mục 2.8; độ dài thông tin nhận 150/20/255; DanhMuc DANG_DUNG/NGUNG không CHECK; HANG_TRA cũng bắt buộc phiếu xuất gốc; bốn quy tắc liên bảng kiểm ở Ctrl có giao dịch/khóa, không trigger; ba lượng phân loại default 0; không thêm UNIQUE/CHECK ngoài danh sách đã duyệt; created_at/updated_at tự ghi thời điểm, thời điểm nghiệp vụ và trạng thái không default; BR11 dùng NHAP làm lượt đếm mở; múi giờ Asia/Ho_Chi_Minh.

### Dữ liệu mẫu lát 0.3 – đã duyệt ngày 06/12/2026

| Ngày | Lát | UC / BR | Nội dung chốt hoặc sai khác | Lý do / căn cứ | Trạng thái |
| --- | --- | --- | --- | --- | --- |
| 06/12/2026 | 0.3 | UC26, BR02, ví dụ cam kết | Tự chọn Quần kaki K: một bậc từ MOQ 30 đến vô hạn, đơn giá 62.120 đ; giá vốn nhập 45.000 đ, tồn nhập 200 chiếc Be/30 | RPN3 không ghi giá quần. Chọn 39 × 62.120 = 2.422.680 đ để tạo cam kết 2.500.000 đ khi áp đề xuất làm tròn bên dưới | Đã duyệt |
| 06/12/2026 | 0.3 | BR03 / tiền nguyên đồng | Tính chiết khấu tổng đơn bằng Decimal rồi làm tròn đến đồng với ROUND_HALF_UP. Đơn K có 3% = 72.680,40 đ, làm tròn 72.680 đ; tổng 2.422.680 − 72.680 + 150.000 = 2.500.000 đ | RPN3 chưa quy định làm tròn. Nếu không làm tròn thì tiền hàng cần là 2.350.000 / 0,97, không nguyên đồng; không thể đạt đồng thời các yêu cầu bằng các cột DECIMAL(15,0). Chưa suy rộng cách làm tròn trả/đổi hàng | Đã duyệt; áp dụng chung UC07 theo docs/05 mục 5.7 |
| 06/12/2026 | 0.3 | BR05; Hình 6.8 | Giữ mã DH-2610-0110, DH-2610-0087, DH-2609-0051 và số dư 4 triệu, 2 triệu, 0; chuyển ngày chứng từ sang mốc tương đối theo lần nạp đầu. Giao thành công lần lượt D−2, D−4, D−6; đến hạn D+13, D+11, D+9 | Người dùng yêu cầu khác ngày cố định của hình để không có nợ quá hạn làm hỏng TC04. Hai khoản còn dư CHUA_DEN_HAN; khoản số dư 0 vẫn TAT_TOAN đúng hình và máy trạng thái. Tiền tố mã không dùng suy ra ngày chứng từ | Đã duyệt |
| 06/12/2026 | 0.3 | BR04, UC27 A2 | Tự chọn ba đơn hoàn thành, mỗi đơn 160 áo A, 40 chiếc mỗi SKU, giá 110.000 đ. Doanh thu thuần tổng 51.216.000 đ. Khi dựng lịch sử ban đầu, B từ Đồng được QTV điều chỉnh thủ công sang Bạc trước đơn đầu, có LichSuHang và lý do dữ liệu mẫu | Bảng 6.8 không ghi lượng và tổng tiền gốc. Các đơn đều dưới hạn mức 20 triệu; doanh thu cuối cùng nằm trong ngưỡng Bạc, không có trả trễ | Đã duyệt |

Chạy lại không nhân đôi và không tự sửa chứng từ đã xác nhận: nhận diện bằng mã duy nhất, kiểm tra bộ mẫu đã đầy đủ và còn đúng điều kiện thời gian. Nếu dữ liệu đã được demo làm thay đổi hoặc ngày đến hạn không còn ở tương lai, dừng báo người dùng thay vì âm thầm đổi ngày, đặt lại trạng thái, xóa hay nạp chồng. Lệnh không xóa dữ liệu; trước demo người dùng tự chạy `python manage.py flush --no-input` rồi `python manage.py nap_du_lieu_mau` theo README. Mẫu hợp lệ khoảng 9 ngày; hết hạn thì dừng và in đúng hai lệnh này.

Kỹ thuật nhập lịch sử đã duyệt: chỉ trong giao dịch nạp mẫu lần đầu, đặt lại created_at/updated_at của bản ghi vừa tạo theo mốc lịch sử đã duyệt để không có đơn được giao trước ngày tạo; giữ nguyên khai báo auto_now_add/auto_now của model. Không áp dụng việc đặt lại này cho bản ghi đã tồn tại khi chạy lại.

Đơn cam kết dùng mã `DH-2611-0142`, tạo tại T, sau khoản THU T−1 của DH-2610-0110.
Giữ 39 Quần K Be/30, không hạn giữ. Lệnh nạp chỉ ghi qua model trong một giao dịch,
không gọi Ctrl, không có chức năng xóa và không cung cấp logic nghiệp vụ dùng lại.
Các tổng và BR05 tại từng thời điểm tạo đơn được đối chiếu bằng SQL riêng trong tinh_huong/sql/0_3_kiem_chung.sql.

### Chi tiết kỹ thuật lát 0.4

- `NguoiDung.timTheoTen`, `kiemTraKhoa`, `soKhopMatKhau`, `tangSoLanSai` giữ tên Bảng 4.4, không thêm cột. Tìm tên/email/SĐT theo UC02 b3. Nếu một chuỗi khớp nhiều tài khoản ở các cột khác nhau, từ chối bằng thông báo chung, không tự chọn tài khoản hoặc thêm ràng buộc.
- `XacThucCtrl` giữ khóa dòng gốc trong transaction; lỗi đăng nhập được báo sau khi thoát transaction để bộ đếm không bị rollback. `taoPhien` dùng login và đổi session id; `ghiNhatKy` sau commit chỉ ghi id và vai trò vào logs/forme.log.
- Chỉ khu vực của vai trò được truy cập; riêng báo cáo dành Kế toán và Quản trị theo docs/03 mục 3.7. Luồng bắt buộc đổi mật khẩu Q8(a) đã được hiện thực ở lát 1.2, đang chờ nghiệm thu.


### Chi tiết UC25 lát 1.3 đã được người dùng chốt

- QTV nhập mã sản phẩm; dùng mã này gợi ý SKU (ví dụ AO-A + Đen + M → AO-A-DEN-M), QTV sửa SKU được. Mã sản phẩm giới hạn chữ Latin/số/-/_ để dùng an toàn làm tên thư mục, không thêm CHECK vào CSDL.
- Ảnh tối đa **5 MiB mỗi ảnh** do người dùng chốt. Kiểm nội dung bằng Pillow **13.0.0**, đã có trong venv và requirements do ReportLab dùng; không cài thêm. Chỉ nhận JPEG/PNG/WebP, không dựa vào tên hoặc Content-Type. Decode/kiểm ảnh rồi ghi tên UUID với phần mở rộng đúng nội dung vào MEDIA_ROOT/san_pham/<mã>/; CSDL chỉ giữ thư mục tương đối. Khi đổi mã, chuyển bằng sao chép từng ảnh rồi dọn thư mục cũ sau commit; không xóa thư mục đệ quy. Ghi ảnh lỗi thì rollback dữ liệu và gỡ file vừa tạo.
- UC25 A2 theo yêu cầu hiện tại: ngoại lệ quy tắc không xóa cứng là sản phẩm/biến thể **chưa phát sinh**. Ctrl kiểm mọi tham chiếu (đơn, phiếu nhập/xuất/kiểm kê, giữ hàng/giỏ/yêu cầu nếu có), chỉ bỏ TonKho 0/0/vốn 0; danh mục còn sản phẩm không xóa. Sản phẩm đã phát sinh chỉ Ngừng bán, không có nút xóa. Khi xóa sản phẩm chưa phát sinh, xóa các bậc giá cấu hình của chính sản phẩm và biến thể/tồn 0 trong transaction; ảnh dọn sau commit.
- MOQ cho phép NULL theo quyết định đã ghi trong 7.6/2.9; không nhập/sửa MOQ ở UC25. Chỉ ghi chú chưa có bảng giá hiệu lực; việc chặn bán thực hiện ở 2.x. Bảo vệ QUAN_TRI tại mixin và mọi phương thức công khai của Ctrl. Không viết nghiệp vụ trong view, không thêm bộ lọc/tìm kiếm/trường model.

Bổ sung nghiệm thu 1.3: cả 31 model khai báo __str__ cho hiển thị Django (tên người/danh mục/hạng, mã sản phẩm/SKU, mã chứng từ hoặc chứng từ gốc cho dòng chi tiết). Đây là phương thức kỹ thuật hiển thị, không đổi lược đồ hay nghiệp vụ RPN3. Danh mục trong form sản phẩm hiển thị Áo/Quần thay cho DanhMuc object.


### Chi tiết UC26 lát 1.4 (không thay lược đồ)

Thực hiện đủ A1/A2/A3 theo Bảng 2.7. Ngày hiệu lực >= hôm nay; cùng ngày đã hiệu lực không ghi đè, cùng ngày tương lai thay phiên bản lên lịch. Khóa dòng SanPham trước mọi thay giá; kiểm dòng và ghi cả phiên bản trong transaction, lỗi CSDL hoàn tác cả các dòng lịch cũ vừa xóa và MOQ cache. Không thêm điều kiện ngoài đặc tả (giá tăng được sau xác nhận, bậc cuối có thể hữu hạn, thứ tự nhập được chuẩn hóa). Cache SanPham.moq là MOQ vừa lưu; cả MOQ áp dụng và đơn giá lấy từ bậc cùng phiên bản hiệu lực, không dựa cache. Không sửa đơn cũ. Chi tiết từng bước/đường dẫn/tên phương thức tại docs/03 3.14.


### Phần B GIAO-VIEC: UC01/UC03, câu hỏi UC27

Hai câu hỏi UC27 từng chặn 1.5 đã được chốt ở GIAO-VIEC lượt 1.1-commit + 1.5-lam + 1.2-lam; áp dụng quyết định bên dưới. Mẫu dùng cận trên loại trừ.

Các phương thức Ctrl ở lát 1.1: `TaiKhoanCtrl.dangKy(du_lieu)` (UC01 b3–5/A1/A2); `XacThucCtrl.doiMatKhau(cu, moi, nhap_lai)` (UC03 b3–4/A1, giữ tên doiMatKhau chương 4); `XacThucCtrl.layFormDoiMatKhau()` là helper chọn layout/trang chủ theo vai trò cho hộp thoại, không thêm nghiệp vụ. Lớp kỹ thuật bổ sung: DuLieuDangKy, DuLieuDoiMatKhau, LoiTaiKhoan. Lớp biên FormDangKy và FormDoiMatKhau đã được khai báo tại 7.2, nay được hiện thực. Không thêm bảng/cột; mã KH cấp bằng advisory lock và unique constraint đã có.


### UC27 lát 1.5 – hai quyết định ngưỡng đã chốt (06/12/2026)

RPN3 UC27 b2/Hình 6.9 chỉ nhập **Ngưỡng từ**, nhưng b3 yêu cầu liên tục; RPN3 không chỉ cách cập nhật hạng kề. Người dùng chốt:

1. **Có tự tạo phiên bản hạng kề cùng ngày.** Lưu hạng X, Ngưỡng từ T, ngày D: T phải lớn hơn Ngưỡng từ của hạng thấp hơn và nhỏ hơn Ngưỡng từ hạng cao hơn đang hiệu lực tại D. Đồng luôn bắt đầu 0. Tạo dòng X mới; không sửa dòng cũ. Nếu cận trên hạng thấp hơn khác T, tạo đúng một dòng mới cho hạng đó cùng D, sao chép chiết khấu/hạn mức/thời hạn nợ/Ngưỡng từ, chỉ đổi Ngưỡng đến thành T. Mọi dòng cùng transaction. Màn hình báo “Đã tạo kèm phiên bản hạng <tên> để giữ ngưỡng liên tục”.
2. **Ngưỡng đến của X lấy từ Ngưỡng từ hạng cao hơn hiệu lực tại D**; Vàng không có cận trên. Cận trên không bao gồm: Đồng [0,T Bạc), Bạc [T Bạc,T Vàng), Vàng [T Vàng,vô hạn).

Lớp form kỹ thuật bổ sung: DuLieuChinhSachHang, DuLieuDieuChinhHang; các helper đọc layChinhSachHang/layLichSuXetHang phục vụ trình bày. Chi tiết kỹ thuật để append-only không sửa dòng cũ: `HangKhachHang.chinhSachHieuLuc(ngay)` (đúng tên Bảng 4.7) chọn ngày lớn nhất <= ngày tra, cùng ngày lấy dòng có pk lớn nhất (dòng tạo sau), kể cả phiên bản kèm. Không thêm cột/UNIQUE. Phiên bản tương lai không thay hôm nay; các đơn cũ giữ bản chụp. Đổi hạng thủ công có lý do bắt buộc, ghi một LichSuHang với người thực hiện. Tác vụ xét hạng định kỳ vẫn thuộc 4.7.

### UC28 lát 1.2 – Q8(a), tách nhiệm và lớp kỹ thuật (06/12/2026)

UC21: BAN_HANG lập đề nghị hoàn, KE_TOAN duyệt/thực hiện. UC18: KHO lập phiếu kiểm kê, KE_TOAN duyệt. Vì `NhanVien.vai_tro` chỉ một giá trị, A1 không xảy ra từ form một vai trò hợp lệ; Ctrl vẫn từ chối đầu vào nhiều vai trò chứa KE_TOAN cùng BAN_HANG/KHO. Không thêm vai trò kép hoặc cấm đổi vai trò do lịch sử. Khi làm UC18/UC21 vẫn kiểm người duyệt khác người lập, kể cả người lập đã đổi vai trò.

`FormNguoiDung` / `TaiKhoanCtrl.luuNhanVien`, `khoaTaiKhoan` theo 7.2/3.1. Lớp kỹ thuật mới: DuLieuNguoiDung, DuLieuLocNguoiDung; middleware BatBuocDoiMatKhau thực hiện Q8(a), cho qua UC03/đăng xuất và static/media. Các helper đọc của Ctrl phục vụ biểu diễn, không thêm nghiệp vụ. Mật khẩu tạm ngẫu nhiên chỉ trong response POST tạo thành công có no-store; không lưu session/messages/file/log, CSDL chỉ băm. Tất cả lưu/thay quyền có nhật ký sau commit không chứa mật khẩu.


### Người 2 – lát 2.1–2.6, 4.4, 5.1–5.4 (phần UC14), 08/12/2026 – CHỜ NHÓM XÁC NHẬN

Lớp/phương thức bổ sung (7.2, 7.3): `BanHangCtrl.timSanPham, xemChiTiet, layGioHang, themVaoGio, suaGio, xoaKhoiGio, layDonCuaKhach, xemChiTietDon`; `DatHangCtrl.layDonNgoaiLe, xemDonNgoaiLe, giuLaiHang, henKiemTraLai, huyDonNgoaiLe, xuLyThuDu, lapDeNghiHoanTien, layTienChoHoan`; `HauBanHangCtrl.loaiHopLe, layFormYeuCau, guiYeuCau, layDanhSachYeuCau, xemYeuCau, duyetYeuCau, tuChoiYeuCau, chuyenSangTra, dongPhanThieu, chotYeuCau, lapDeNghiHoanTien, ketQuaKiemNhan, ketQuaGiaoDoi, kiemTraHoanTat, nghiaVuHoan, conPhaiDeNghi`; `TacVuDinhKy.hetHanGiuHang, tuHuyQuaHanNgoaiLe`. Lớp kỹ thuật: `DonNhap`, `LoiNghiepVu, LoiDuLieu, LoiMOQ, LoiHanMuc, LoiThieuTon, LoiTongThayDoi`, `DuLieuTimSanPham, DuLieuDatHang, DuLieuLyDo, DuLieuHenKiemTra, DuLieuSoTien, DuLieuYeuCau`, `capMa` (mã chứng từ TIỀN-TỐ-YYMM-NNNN, khóa tư vấn). Không thêm bảng, cột, trạng thái, migration.

| Ngày | Lát | UC / BR | Nội dung sai lệch hoặc quyết định tạm | Lý do | Cần nhóm chốt? |
| --- | --- | --- | --- | --- | --- |
| 08/12/2026 | 2.3 | UC07 b2–b5 | Đơn nháp (tt 8) giữ trong phiên Django giữa "Lập đơn" và "Xác nhận đặt hàng", không ghi CSDL | Hình 3.3 có đơn nháp nhưng 31 bảng không có trạng thái nháp; b6 tính lại và so tổng (23a) | Không |
| 08/12/2026 | 2.4 | BR05 | `coNoQuaHan` coi là quá hạn cả khoản còn số dư đã qua ngày đến hạn khi tác vụ 4.7 chưa chuyển QUA_HAN | Tránh phụ thuộc lịch chạy tác vụ | Không |
| 08/12/2026 | 4.4 | BR08, UC12 A5 | Tự hủy 72 giờ chỉ áp dụng đơn ngoại lệ lý do QUA_HAN_GIU chưa thu đồng nào; THIEU_HANG_KHI_XUAT, DA_TT_THIEU_HANG không tự hủy | UC12 A5 và BR08 mô tả trong ngữ cảnh quá hạn giữ | Có |
| 08/12/2026 | 5.1 | UC10, Bảng 6.3 | Gửi yêu cầu là trang `GET POST /don-hang/{maDon}/yeu-cau` (đúng đường dẫn docs/03) thay vì hộp thoại | Trả/đổi cần bảng dòng, biến thể đổi và tải ảnh | Có |
| 08/12/2026 | 5.1 | UC14 A1 | Lý do từ chối không có cột: ghi vào `lich_su_trang_thai_don.ly_do` của đơn (không đổi trạng thái đơn, như Q6) và logs/forme.log | Khách xem được ở tab Lịch sử trạng thái | Có |
| 08/12/2026 | 5.1, 5.3 | Hình 3.18b tt 15 | Khi chốt có nghĩa vụ hoàn, hệ thống lập đề nghị với `nguoi_lap` = NV bán hàng đã duyệt yêu cầu (`nguoi_xu_ly`) | Kích hoạt có thể đến từ kho, nhưng người lập phải là NV bán hàng (Bảng 4.34) | Có |
| 08/12/2026 | 5.2, 5.3 | UC14 b4, b5, UC17 | Lệnh nhận hàng = `PhieuNhap` Nháp chưa có dòng; lượng trên lệnh lấy từ `ChiTietYeuCau.so_luong_yeu_cau` (HANG_TRA) hoặc `ChiTietPhieuXuat` gốc (HOAN_NHAP). KhoCtrl (UC17) ghi dòng khi xác nhận rồi gọi `ketQuaKiemNhan` | Giá vốn gốc đã ghi sẵn trên `ChiTietYeuCau.gia_von_don_vi` lúc duyệt | Báo người làm UC17 |
| 08/12/2026 | 5.3 | BR16 | Giá trị trả làm tròn đến đồng ROUND_HALF_UP trên tổng (mở rộng docs/05 5.7) | 5.7 chưa suy rộng cho trả/đổi | Có |
| 08/12/2026 | 5.3 | UC14 A5 | "Đóng phần thiếu" chỉ cho phép khi đã quá 7 ngày từ lần kiểm nhận gần nhất (chưa nhận thì từ lúc gửi) | A5 "khách không gửi tiếp trong 7 ngày" | Có |
| 08/12/2026 | 5.4 | UC14 A3 | Duyệt đổi một phần: `so_luong_yeu_cau` của dòng giảm về lượng NV duyệt; chỉ giữ hàng thay thế cho lượng đó | Không có cột lượng duyệt | Có |
| 08/12/2026 | 5.4 | UC14 b6 | Phiếu xuất đổi `DOI_HANG` do hệ thống lập khi chốt, `nhan_vien` = NV xử lý yêu cầu, gắn `yeu_cau_huy_tra_id` (không gắn đơn); vận đơn đổi tạo ở `DA_TAO`, bàn giao do UC13 | UC14 b6 ghi "hệ thống lập phiếu xuất đổi" | Có |
