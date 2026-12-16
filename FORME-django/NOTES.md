# NOTES

## Quyết định đã chốt

| Quyết định | Lý do |
| --- | --- |
| Chỉ hiện thực đúng RPN3, không thêm chức năng | Giảng viên đối chiếu RPN3 với website |
| **Python 3.12 + Django 5.2** thay cho Java + Spring Boot | Cả nhóm quen Python, đọc và giải thích được code khi vấn đáp; Django có sẵn đăng nhập, CSRF, ORM, migration, test. RPN3 Bảng 4.38 chỉ gợi ý framework |
| **PostgreSQL 16** thay cho MySQL | Thuộc hai lựa chọn RPN3 cho phép. Ràng buộc duy nhất có điều kiện (`UniqueConstraint(condition=...)`) chạy thẳng trên PostgreSQL; MySQL thì Django bỏ qua. RPN3 Bảng 5.13 cũng nhắc PostgreSQL cho ràng buộc bậc giá |
| Không dùng SQLite, kể cả khi test | SQLite không khóa từng dòng, `select_for_update()` không có tác dụng nên TC06, TC07 vô nghĩa |
| Mẫu Django cho tầng trình bày | Render phía máy chủ, không cần framework JavaScript. Hai thư mục mẫu ứng với CongKhachHang và TrangQuanTri trên Hình 4.3 |
| Cấu trúc ứng dụng theo Hình 4.3 | Giảng viên mở biểu đồ thành phần là thấy ngay thư mục tương ứng (`docs/01`) |
| View `Form*` là lớp biên; `*Ctrl` là lớp Python thuần | Giữ đúng Biên – Điều khiển (RPN3 mục 3.1); cấm nghiệp vụ trong view |
| Tên phương thức điều khiển giữ camelCase như biểu đồ tuần tự | Đối chiếu được với RPN3; chấp nhận trái thói quen PEP 8 |
| Trường model đặt đúng tên cột chương 5 | Không cần ánh xạ tên, đọc model là thấy bảng |
| Model người dùng tự định nghĩa `NguoiDung`, kế thừa nhiều bảng cho `KhachHang`, `NhanVien` | Đúng "mỗi lớp một bảng, khóa chính chung" (RPN3 Bảng 5.1) |
| Không bật trang admin của Django | Tránh nhầm với chức năng hệ thống; không phải thêm cột ngoài RPN3 |
| Một dự án, một CSDL, không tách dịch vụ | RPN3 mục 1.6 nói rõ |
| Khóa bi quan `select_for_update()` theo thứ tự `bien_the_id` tăng dần | RPN3 Bảng 5.13, tránh khóa chết |
| Hai hệ thống ngoài là giả lập sau adapter | RPN3 Kết luận: tích hợp thật là bước tiếp theo |
| Giao diện chung theo bản của Người 5, không Bootstrap; tên thương hiệu **FORME** | Đồng nhất cổng khách hàng và trang nội bộ (`docs/08`) |
| Hai bản giao diện cũ (HTML tĩnh, Flask) chỉ là tham khảo | Không ghép thẳng được; những chỗ phải sửa ghi ở `docs/09` |
| Một người cùng agent làm toàn bộ, git cục bộ | Quyết định của người làm; không đẩy lên GitHub |

## Bảo mật

Mức "đủ cho bài tập lớn", **không phải mức phát hành thật**. Phần lớn lấy từ RPN3 Bảng 1.2 và Bảng 4.37.

| | Mục | Căn cứ | Bằng chứng (lát 8.4, 09/12/2026) |
| --- | --- | --- | --- |
| `[x]` | Mật khẩu lưu dạng băm bằng bộ băm mặc định của Django (PBKDF2); không lưu dạng rõ ở đâu, kể cả log và dữ liệu mẫu | Bảng 1.2, UC01 b4 | Không đặt `PASSWORD_HASHERS` (mặc định PBKDF2); chỉ `set_password` (m1_tai_khoan/dieu_khien.py:114, 162, 276; nap_du_lieu_mau.py:111); test `test_uc01_uc03_tai_khoan::test_dang_ky_du_truong_hang_dong_bam_mat_khau_va_dang_nhap_duoc`, `test_uc02_dang_nhap::test_doi_session_id_khoa_dong_goc_va_log_khong_mat_khau`, `test_nap_du_lieu_mau::test_thieu_mat_khau_dung_truoc_khi_ghi` |
| `[x]` | Thông báo lỗi đăng nhập dùng câu chung "thông tin không đúng" | UC02 A1 | "Thông tin đăng nhập không đúng." (m1_tai_khoan/dieu_khien.py:46, 62); `test_uc02_dang_nhap::test_ten_khong_ton_tai_khong_ghi_va_thong_bao_theo_hinh_6_1`, `test_layout_06` |
| `[x]` | Khóa tạm 15 phút sau 5 lần sai liên tiếp (backend xác thực tự viết, ghi `so_lan_sai`, `khoa_den`) | UC02 A1 | `so_lan_sai`, `khoa_den` (m1_tai_khoan/dieu_khien.py:46–66); `test_uc02_dang_nhap::test_sai_bon_lan_lan_nam_khoa_va_het_muoi_lam_phut`, `test_trang_thai_bi_khoa_khong_so_mat_khau_hay_tang_dem` |
| `[x]` | Khách chỉ xem dữ liệu của mình; kiểm tra chủ sở hữu ở lớp điều khiển, không dựa vào ẩn nút | Bảng 1.2, Bảng 4.37, UC09 A1 | Ctrl lọc theo khách (vd. `DatHangCtrl.layKetQuaDatHang` m3_ban_hang/dieu_khien.py:540); TC27 `test_uc09_don_hang::test_tc27_khach_khac_403_mot_dong_log_khong_lo_noi_dung`, `test_uc04_uc06_ban_hang::test_khach_khac_khong_sua_xoa_gio_cua_b`, `test_uc08_thanh_toan::test_quyen_khach_khac_nv_kho_va_ctrl` |
| `[x]` | Người lập khác người duyệt cho hoàn tiền và kiểm kê, kiểm ở cả Python và `CheckConstraint` | Bảng 1.2, BR11, UC21 | `ck_de_nghi_hoan_tach_nhiem` (m6_hau_ban_hang/models.py:141), `ck_phieu_kiem_ke_tach_nhiem` (m4_kho_giao_hang/models.py:213) + kiểm Python (m5 dieu_khien.py:492, KhoCtrl); TC11, TC21 `test_61_kiem_ke::test_tc21_nguoi_lap_tu_duyet_bi_chan` (có IntegrityError) |
| `[x]` | Mọi thay đổi tiền, tồn, hạng đều có lịch sử | Bảng 1.2 | Tiền: `giao_dich_thanh_toan`, `but_toan_ghi_nhan`; tồn: phiếu nhập/xuất/kiểm kê (không sửa sau xác nhận); trạng thái đơn: `lich_su_trang_thai_don`; hạng: `lich_su_hang`; sửa/hủy chi phí: nhật ký thao tác (UC22 b5). Test `test_uc16_xuat_kho::test_xuat_du_gia_von_giu_hang_lich_su_va_khong_doi_lich_su_giu_cu`, `test_uc22_chi_phi` |
| `[x]` | Kết quả cổng thanh toán và webhook vận chuyển xác minh chữ ký HMAC trước khi ghi | UC08 b5 | HMAC-SHA256 (tich_hop/cong_thanh_toan.py:45, tich_hop/van_chuyen.py:31); `test_uc08_thanh_toan::test_a4_sai_chu_ky_va_sai_so_tien_can_doi_soat_khong_ghi_nhan`, `test_uc13_giao_hang::test_webhook_sai_chu_ky_403_khong_ghi`, `test_48_can_doi_soat` |
| `[x]` | `SECRET_KEY`, mật khẩu CSDL, khóa ký đọc từ biến môi trường; không viết vào `settings.py` | – | `bien_bat_buoc("DJANGO_SECRET_KEY")`, `DB_PASSWORD`, `KHOA_KY_CONG_THANH_TOAN`, `KHOA_KY_VAN_CHUYEN` (forme/settings.py:17, 86, 108–109). Grep `MAT_KHAU|SECRET|KHOA_KY|password=` (lát 8.4): không có giá trị ghi cứng; test sinh mật khẩu bằng `secrets.token_urlsafe` |
| `[x]` | File `.env` (nếu dùng) nằm trong `.gitignore` | – | `.gitignore`: `.env`, `*.env` (trừ `.env.mau` không chứa giá trị thật) |
| `[x]` | Truy vấn qua ORM hoặc tham số hóa; `RawSQL`, `cursor.execute` phải truyền tham số, không nối chuỗi | – | `cursor.execute` trong mã ứng dụng chỉ có `pg_advisory_xact_lock(%s)` truyền tham số (m1, m3, m6 dieu_khien.py, nap_du_lieu_mau.py); không có `RawSQL`, `.raw(`, `.extra(`. SQL tay trong `tinh_huong/` cũng dùng tham số |
| `[x]` | Giữ `CsrfViewMiddleware`; chỉ hai điểm nhận từ hệ thống ngoài (đã có chữ ký) dùng `@csrf_exempt` | – | `@csrf_exempt` chỉ ở tich_hop/views.py:24 (webhook vận chuyển) và :53 (kết quả cổng thanh toán), cả hai xác minh HMAC; `test_uc02_dang_nhap::test_csrf_dang_nhap_va_dang_xuat` |
| `[x]` | Không dùng bộ lọc `safe`, `mark_safe` với nội dung người dùng nhập (lý do yêu cầu, mô tả) | – | Grep `|safe`, `mark_safe`, `autoescape off` trong templates và mã: không có |
| `[x]` | Ảnh tải lên: kiểm định dạng ảnh, giới hạn dung lượng, không cho tải tệp thực thi | UC10 b3, UC25 b2 | Pillow verify + định dạng JPEG/PNG/WebP, ghi lại ảnh, giới hạn 5 MiB (m2_san_pham_gia_si/dieu_khien.py:185–204; m5 dieu_khien.py:310). Ba thư mục riêng, giữ nguyên (người soát chốt 09/12/2026): `chung_tu/` (UC19, UC21, UC22, UC17 A1) ngoài MEDIA_ROOT, không có URL nào phục vụ, cột `chung_tu` chỉ giữ đường dẫn tương đối; `anh_bang_chung/` (UC10 b3) ngoài MEDIA_ROOT, chỉ đọc qua `FormAnhBangChung` (`/noi-bo/ban-hang/yeu-cau/<ma>/anh/<tep>`, vai trò BAN_HANG, tên tệp phải nằm trong danh sách ảnh của yêu cầu, chặn `..`); `media/san_pham/` (UC25, Bảng 5.2) trong MEDIA_ROOT, phục vụ công khai qua `/media/` vì là ảnh sản phẩm cho khách xem (Django `static()` chỉ phục vụ khi DEBUG, triển khai thật cần máy chủ web phục vụ `/media/`). Test `test_uc25_san_pham::test_anh_gia_bi_tu_choi_khong_ghi`, `test_anh_qua_5_mib_bi_tu_choi`, `test_uc19_ghi_thu::test_a2_thieu_chung_tu_sai_dinh_dang_so_tien_khong_hop_le`, `test_53_tra_hang::test_uc10_dieu_kien_so_luong_anh_dong_dang_xu_ly_gui_lap` |
| `[~]` | `DEBUG=False` khi demo cuối; `ALLOWED_HOSTS` chỉ `localhost`, `127.0.0.1` | – | `DEBUG` đọc từ `DJANGO_DEBUG`, mặc định tắt (forme/settings.py:18); `ALLOWED_HOSTS = ["localhost", "127.0.0.1"]` (dòng 19). Máy hiện đặt `DJANGO_DEBUG=1`; tắt khi quay demo (8.5). `check --deploy`: 5 cảnh báo, xem BAO-CAO 8.4 |
| `[x]` | Dữ liệu mẫu không chứa thông tin thật của ai | – | nap_du_lieu_mau.py: tên giả ("Nguyễn Văn B", "Cửa hàng B"), email miền `example.invalid`, mật khẩu từ `MAT_KHAU_DEMO` |

Muốn đưa lên Internet với dữ liệu thật thì phải có người hiểu bảo mật rà lại. Việc đó nằm ngoài phạm vi.

## Git – chỉ cục bộ

**Không có remote, không `git push`.** Thư mục dự án là kho git cục bộ khởi tạo bằng `git init -b main`.

Làm trực tiếp trên `main`, không tạo nhánh từng lát. Chỉ khi người dùng nói lát đạt mới chạy:

```
git add .
git commit -m "[0.2] Luoc do 31 bang"
```

Người dùng nói lát chưa đạt và muốn bỏ hết thay đổi thì phải hỏi xác nhận trước khi dùng `git restore` hoặc `git clean`.

Thông điệp commit ghi mã lát, UC, TC: `[2.4] UC07 xacNhanDat - TC04 TC05 TC08`.

Cuối mỗi mốc đặt thẻ: `git tag moc-0`. Demo hỏng thì xem lại thẻ gần nhất bằng `git switch --detach moc-0`.

Không commit: `.venv/`, `.env`, `__pycache__/`, `media/` (ảnh tải lên), `staticfiles/`. Đã có trong `.gitignore`.

Chép dự phòng cả thư mục (kể cả `.git`) sang ổ khác hoặc USB sau mỗi mốc, vì không có bản sao trên mạng.

## Mã thừa có thể dọn

Ghi lại theo GIAO-VIEC "8-dong" Phần A1, 09/12/2026: **không xóa**, nhóm quyết định sau. Không route nào trỏ tới, không
test nào cần (test chỉ kiểm thứ đang chạy).

| Mã | Ở đâu | Vì sao thừa |
| --- | --- | --- |
| `FormTrangTam` | `apigateway/views.py:8` | Trang chủ tạm lát 0.4; các lát UC đã thay, không còn trong `forme/urls.py` |
| `templates/trang_tam.html` | | Chỉ `FormTrangTam` dùng |
| `templates/trang_chu.html` | | `FormTrangChu` ("/") từ lát 8 chuyển hướng theo vai trò, không render template |
| Nhánh "Làm ở lát …" (`span.nav.chua-co`) | `templates/trangquantri/layout.html:38–39`, `templates/congkhachhang/layout.html:19` | Hiện khi mục menu chưa có đường dẫn; mọi mục trong `apigateway/menu.py` đã có đường dẫn nên không bao giờ hiện |

## Để sau

| Việc | Vì sao |
| --- | --- |
| Tích hợp cổng thanh toán, hãng vận chuyển thật | RPN3 Kết luận: bước tiếp theo |
| HTTPS, triển khai hai máy chủ như Hình 4.4 | Môi trường demo một máy |
| Đo hiệu năng 200 người dùng, 5.000 SKU, 100.000 đơn | RPN3 Bảng 1.2: chỉ tiêu thiết kế, chưa đo |
| Dashboard cập nhật theo sự kiện, liên thông sản xuất, hóa đơn điện tử | RPN3 Kết luận: hướng mở rộng |
| Đưa mã lên GitHub | Quyết định riêng, làm sau khi xong |
| Giao diện đẹp hơn phác thảo chương 6 | Ưu tiên thấp nhất |

## Câu hỏi còn treo

Q1–Q9 đã chốt ngày 06/12/2026 tại `docs/07` mục 7.1: Q8 chọn a; Q9 lùi migrate lần đầu sang 0.2. Lát 0.1 chưa khai báo AUTH_USER_MODEL, không auth/session; trước 0.2 có bảng nào thì dừng báo người dùng.

## Nhật ký phiên làm việc

| Ngày | Lát | Kết quả | Ghi chú |
| --- | --- | --- | --- |
| 15/12/2026 | Thêm sản phẩm mẫu | Chờ người dùng kiểm; nhánh claude/cai-tien-giao-dien | Lệnh `nap_san_pham_mau`: 2 danh mục, 12 sản phẩm, 87 SKU, bảng giá nhiều bậc, một phiếu nhập thành phẩm. Ghi qua SanPhamGiaSiCtrl (UC25, UC26) và KhoCtrl (UC15), không dựng thẳng qua model; chạy lại bỏ qua sản phẩm đã có. Ảnh minh họa WebP trong static/img/san-pham, ánh xạ ở BanHangCtrl._anh như AO-A/QUAN-K. Test tinh_huong/test_nap_san_pham_mau.py; 315/315 test đạt. |
| 15/12/2026 | Làm mới giao diện cổng khách hàng | Chờ người dùng kiểm; nhánh ng2/cai-tien-giao-dien | Chỉ đổi trình bày theo yêu cầu "thương mại, hiện đại" (tối giản thời trang + bán sỉ B2B), không thêm chức năng hay đổi nghiệp vụ. Phông Be Vietnam Pro (OFL) đóng gói trong static/fonts. CSS mới static/css/forme-khach.css gắn dưới .cong-khach-hang/.kh-dang-nhap, không ảnh hưởng cổng nội bộ. Thanh trên sticky có ô tìm nhanh gửi tham số tu_khoa của UC04; hàng nút danh mục là liên kết GET tới bộ lọc danh_muc sẵn có. Thẻ sản phẩm ảnh lớn, nhãn tồn trên ảnh, giá và MOQ nổi bật; chi tiết có đường dẫn vị trí và khoảng giá. Đăng nhập chia 2 cột, giữ nguyên nhãn, chữ và liên kết. Nút chính vẫn xanh dương (docs/08 §8.2). Kiểm tra 236 trang × 5 vai trò không tràn ngang, không lỗi JS; 315/315 test đạt. |
| 15/12/2026 | Cổng khách: lượt 2 hướng thương mại điện tử | Chờ người dùng kiểm; nhánh ng2/cai-tien-giao-dien | Người dùng thấy "chưa ecom". Chỉ trình bày, không thêm chức năng: dải thông báo đầu trang và banner nhắc lại chính sách sỉ sẵn có (MOQ cộng gộp, bậc giá, chiết khấu hạng); ô danh mục có ảnh là liên kết GET tới bộ lọc danh_muc của UC04 (ảnh chọn bằng filter anh_danh_muc trong templatetags/forme.py); thẻ sản phẩm có nút "Chọn màu, size & mua" dẫn tới trang chi tiết; bậc giá hiển thị dạng thẻ (vẫn đủ đơn giá và giá sau CK hạng); chân trang nhiều cột. Không dùng nhãn khuyến mãi, đánh giá hay "bán chạy" vì RPN3 không có. 315/315 test đạt; 26 trang khách không tràn, không lỗi JS. |
| 15/12/2026 | Cổng khách: rà theo skill ui-ux-pro-max | Chờ người dùng kiểm; nhánh ng2/cai-tien-giao-dien | Đo tự động 7 trang × 2 khổ (1440, 390): tương phản, vùng bấm, cỡ chữ, nội dung bị cắt. Sửa: nút xanh #367DCB chữ trắng chỉ 4.24:1 nên trong cổng khách dùng #2D6CB5 (5.35:1, vẫn xanh dương theo docs/08); chữ phụ #5E6B82; xanh nhãn trạng thái #17734A; liên kết đứng riêng có vùng bấm ≥ 24 px; chữ tối thiểu 12 px; trên điện thoại dải thông báo, menu, nút danh mục không còn bị cắt. Sau sửa: 0 lỗi ở cả 14 lượt đo; 315/315 test đạt. |
| 16/12/2026 | Ảnh sản phẩm thật từ Unsplash | Chờ người dùng kiểm; nhánh ng2/cai-tien-giao-dien | Người dùng yêu cầu ảnh thật. Tìm qua Unsplash API bằng khóa của người dùng (không lưu khóa trong repo), chọn 14 ảnh gần màu/kiểu từng mẫu, báo lượt tải qua download_location theo hướng dẫn API, cắt 800×1000 (4:5), nén WebP 12–102 KB, thay đúng tên file cũ trong static/img/san-pham nên BanHangCtrl._anh không đổi. Nguồn và tác giả ghi ở static/img/san-pham/NGUON-ANH.md (Giấy phép Unsplash). Khung ảnh cổng khách đổi sang 4:5. 315/315 test đạt; rà tương phản/vùng bấm 0 lỗi. |
| 16/12/2026 | Thêm 20 sản phẩm mẫu (tổng 34) | Chờ người dùng kiểm; nhánh ng2/cai-tien-giao-dien | Người dùng thấy 12 sản phẩm còn ít. Chỉ thêm dữ liệu mẫu vào nap_san_pham_mau, không đổi chức năng: Áo 10, Quần 9, Áo khoác 8, Váy đầm 7; mỗi mẫu có bảng giá bậc (BR02), MOQ, phiếu nhập qua KhoCtrl; thêm 3 SKU sắp hết/hết hàng. Ảnh thật Unsplash cho 20 mẫu, ánh xạ trong BanHangCtrl._anh, nguồn ở NGUON-ANH.md. Chạy local: Sản phẩm mới 20, bỏ qua 12, PN-2612-0002 132 SKU. 315/315 test đạt; 34/34 ảnh tải đúng; 26 trang khách không lỗi; rà tương phản/vùng bấm 0 lỗi. |
| 15/12/2026 | Rà soát giao diện | Chờ người dùng kiểm; nhánh claude/cai-tien-giao-dien | Nút chính nội bộ đổi vàng → xanh dương theo docs/08 mục 8.2 (nền --sky-dam để chữ trắng đạt tương phản 4.5:1); PDF báo cáo rơi về font DejaVu Sans đi kèm khi máy không có font Windows (Linux/Vercel trước đây báo lỗi 400); khôi phục dòng mô tả UC12 và mã UC14 A1/UC21 A1 trên giao diện cho khớp test; sửa tràn ngang trên điện thoại (nhãn sr-only thoát khung cuộn), tiêu đề cột bị ngắt giữa chữ, liên kết "Về danh sách" chữ trắng nền trắng; Nợ quá hạn chỉ tô đỏ khi > 0; giỏ chưa hợp lệ thì khóa nút Đặt hàng. 311/311 test đạt. |
| 06/12/2026 | 0.4 | Người dùng đã nghiệm thu đạt; commit [0.4] trên main | UC02 đúng Hình 3.1; khóa dòng nguoi_dung trong transaction, sai 5 lần khóa 15 phút, không so mật khẩu khi bị khóa; login xoay session id, log không bí mật, logout chỉ POST có CSRF. Năm trang chủ tạm phân quyền; Q8 chờ 1.2. 13 TestCase PostgreSQL đạt; check sạch, không migration. HTTP thật cuahangb và kho đạt trên cổng 8004; cổng 8000 có server cũ, không dừng. |
| 06/12/2026 | 0.1 | Người dùng đã nghiệm thu đạt; commit [0.1] trên main | Python 3.12.10; Django 5.2.20; check đạt; dbshell vào Webbansiquanao bằng bansi; trước/sau HTTP đều 0 bảng; trang chủ/CSS/logo HTTP 200, trang chủ 0 truy vấn và không cookie. Không migrate, chưa khai báo custom user, chưa bật auth/session. |
| 06/12/2026 | 0.2 | Người dùng đã nghiệm thu đạt; commit [0.2] trên main | CSDL trống trước migration đầu tiên. Đủ 31 bảng nghiệp vụ và 6 bảng Django; 61 liên kết PROTECT; 91 ràng buộc tên đã duyệt khớp PostgreSQL. check đạt, makemigrations không còn thay đổi; sáu SQL vi phạm bị chặn đúng tên, rollback sạch. manage.py test chạy 0 test không lỗi; đã xác minh riêng Django tạo/migrate/hủy được CSDL test tạm. Bằng chứng trong logs/0.2-*.txt và SQL tái hiện trong tinh_huong/sql/. |
| 06/12/2026 | 0.2 sửa theo nghiệm thu | Thêm db_default đúng 9 cột; người dùng đã nghiệm thu đạt | Giữ default Python; sinh và áp 5 migration bổ sung, không xóa CSDL. Công cụ tạm _tao_luoc_do_02.py đã xóa trước lượt sửa, không thuộc sản phẩm và chưa từng commit. |
| 06/12/2026 | 0.3 | Người dùng đã nghiệm thu đạt; commit [0.3] trên main | Lệnh nạp qua model trong một transaction; mã cam kết DH-2611-0142, 39 Quần K giá 62.120, vốn 45.000. SQL độc lập: 6 triệu nợ / 2,5 triệu cam kết / 20 triệu hạn mức / 11,5 triệu khả dụng / 51,216 triệu doanh thu thuần / 0 khoản quá hạn. Bốn đơn đạt BR05 tại lúc tạo. 31 bảng có 117 dòng, chạy lại không nhân đôi; thiếu MAT_KHAU_DEMO không thay đổi dòng hoặc xmin. Bốn kiểm thử nạp mới/lặp lại, thiếu mật khẩu, rollback và quá hạn đạt trên CSDL test riêng. Lần nạp đầu lỗi mã hóa thông báo sau khi đã commit dữ liệu; đã sửa đầu ra UTF-8 và xác minh lại. Người dùng đã tự chạy flush, nạp lại và SQL kiểm chứng trên CSDL thật, kết quả đúng. |

| 06/12/2026 | 0.5 | Người dùng cho phép commit sau hai sửa cuối và test đạt; commit [0.5] trên main | CSS chính thức, layout dùng chung, menu một cấu hình theo vai trò; mục chưa có màn hình thật đều mờ/không link. Đủ bộ bảng/thẻ/nhãn/thông báo/dialog xác nhận. Dashboard cho Kế toán và Quản trị đúng Bảng 6.2. 19 TestCase PostgreSQL đạt; HTTP thật năm nhân viên đúng tên/vai trò; check sạch, không migration. Server 8004 đã tắt; server bản mới ở 8000. Cả công cụ browser và computer-use lỗi khởi tạo kernel assets nên chưa kiểm ảnh trực quan; cung cấp bước chụp cho người dùng. |

Sửa nghiệm thu 0.5: đã đổi chữ/thứ tự menu theo danh sách người dùng chốt, bỏ tiêu đề module và menu Cần đối soát. Bảng đối chiếu tại docs/08 8.8; danh sách đối soát nằm trong Ghi nhận thu NB-03, ghi nhớ lát 4.2 và 4.8 tại docs/09 9.3. Chưa commit.

Nghiệm thu 0.5: đã bỏ logo lặp trên thanh bên, chỉ giữ ở thanh trên; mục menu chưa có màn hình dùng opacity 0.5. Toàn bộ 19 test PostgreSQL đạt trong 71.230 giây trước commit.


### Lát 0.6 – đã nghiệm thu, commit [0.6] trên main

Đọc lại AGENTS/PLAN và tiếp tục phần dở. Đã tái hiện lỗi lần sai thứ năm bằng test đỏ, rồi sửa đúng Hình 3.1: lần 1–4 báo số lượt theo Hình 6.1, lần 5 báo “Thông tin đăng nhập không đúng. Tài khoản bị khóa tạm 15 phút.”, lượt tiếp đang khóa báo A2 liên hệ quản trị viên. Ctrl tính số lượt, view chỉ hiển thị; KH-01 viết từng trường, thông báo một lần. Nhãn Tên đăng nhập/Mật khẩu, placeholder gợi ý email/SĐT. Layout khách lấy tên cửa hàng/hạng từ dữ liệu; menu chưa có màn hình mờ và không link. Hai quyết định về phân biệt tài khoản và thương hiệu được ghi docs/07 7.6; logo chỉ thanh trên ở docs/08 8.3.

Toàn bộ `python manage.py test tinh_huong`: 23 test PostgreSQL đạt trong 103.321 giây. HTTP thật KH-01, lỗi tên không tồn tại và Cửa hàng B · Hạng Bạc đạt; không thử khóa tài khoản demo thật. Không có thay đổi migration. Người dùng đã xem trình duyệt và nghiệm thu đạt lát 0.6. Commit [0.6] trên main; hoàn thành Mốc 0, đặt thẻ moc-0 tại commit này. Server bản 0.6 đang chạy cổng 8000. Lát tiếp theo 1.3 chưa bắt đầu.


### Lát 1.3 – UC25, đã nghiệm thu, commit [1.3] trên main

Đã đọc AGENTS/PLAN, RPN3 Bảng 2.6, Bảng 6.3 và bố cục Hình 6.9. Người dùng chốt ảnh 5 MiB/mỗi ảnh, QTV nhập mã sản phẩm và dùng mã gợi ý SKU. Pillow 13.0.0 đã có trong venv và requirements (ReportLab dùng), không cài thêm. Migration mới M2 0002 chỉ bỏ NOT NULL của san_pham.moq, giữ CHECK > 0; đã áp dụng trên Webbansiquanao, MOQ mẫu AO-A=50/QUAN-K=30 giữ nguyên. Quyết định sửa ngoại lệ 0.2 ghi docs/02 và docs/07 7.6.

Ctrl SanPhamGiaSiCtrl thực hiện UC25 b1–5/A1/A2: quyền QUAN_TRI, lỗi trường, transaction sản phẩm+biến thể+tồn mới 0/0/0, không nhập/sửa MOQ. Gợi ý SKU qua POST không ghi, QTV sửa được. Kiểm ảnh nội dung và dung lượng, lưu thư mục san_pham/<mã>/, CSDL chỉ đường dẫn thư mục. Sản phẩm chưa có giá hiệu lực chỉ hiện ghi chú. Chặn xóa mọi SKU đã phát sinh và chỉ hiện Ngừng bán; chưa phát sinh xóa tồn 0 cùng transaction; danh mục còn sản phẩm bị chặn. Ảnh dọn sau commit, lỗi ghi ảnh hoàn tác DB và file mới, không xóa đệ quy.

Bằng chứng: 17 test UC25 ban đầu đạt; sau bổ sung sửa tồn và dọn ảnh, toàn bộ `python manage.py test tinh_huong` đạt **42 test / 91.595 giây**. check sạch; makemigrations --check --dry-run: No changes detected. HTTP thật qtv vào danh sách/thêm sản phẩm trả 200, không có ô MOQ. Chỉ áp migration trên dữ liệu thật; mọi thử tạo/xóa/ảnh/rollback dùng PostgreSQL test và thư mục logs/uc25-* riêng. Không sửa/xóa sản phẩm mẫu thật. Server mới chạy cổng 8000. Chưa commit, dừng chờ người dùng duyệt.


Nghiệm thu 1.3: sửa nhãn danh mục bằng __str__ tường minh cho cả 31 model; người dùng nhận ra tên/mã chứng từ, không có mật khẩu/hash trong chuỗi. Không đổi trường hay ràng buộc trong lượt sửa này, makemigrations --check --dry-run: No changes detected. Test thêm/sửa sản phẩm kiểm lựa chọn Áo/Quần; toàn bộ 43 test PostgreSQL đạt trong 80.216 giây. HTTP thật xác nhận dropdown đã đúng. Người dùng đã cho phép commit sau khi test đạt: [1.3] UC25 danh muc, san pham, bien the. Lát 1.4 chưa bắt đầu.


### Lát 1.4 – UC26, đã nghiệm thu, commit [1.4] trên main

Trước khi code đã đọc Bảng 2.7 UC26 và báo đủ b1–4/A1/A2/A3, đối chiếu BR01–BR03, Bảng 4.11 và 6.3. Báo cáo từng bước/URL/tên phương thức tại docs/03 3.14. SanPhamGiaSiCtrl xử lý giao dịch với khóa dòng sản phẩm, ngày >= hôm nay; bậc đầu bằng MOQ, liên tục/không chồng lấn, giá > 0. Giá tăng theo bậc là cảnh báo A2, QTV xác nhận mới lưu. A3 thay toàn bộ lịch cùng ngày tương lai; không sửa phiên bản đã hiệu lực, không sửa đơn cũ. Lỗi IntegrityError ra lỗi dòng sau rollback toàn bộ. Không bắt bậc cuối vô hạn hoặc thứ tự nhập tăng sẵn. Thêm dòng nhập bằng POST không ghi DB, không giới hạn ngầm bốn dòng mặc định.

Giữ tên chương 4 SanPham.datMOQ và SanPham.layDonGia; helper layBacGiaHieuLuc chọn cùng một phiên bản có max ngày <= ngày tra. Cache san_pham.moq là MOQ vừa lưu, không dùng kiểm đặt hàng/tra giá; hiện hành hiển thị MOQ từ bậc đầu. Không thêm trường/ràng buộc hay chiết khấu/khuyến mãi.

Bằng chứng: 14 test UC26 riêng đạt; bộ toàn bộ cuối cùng `python manage.py test tinh_huong` đạt **58 test / 72.541 giây**. Bao gồm lỗi ExclusionConstraint thật, rollback A3 giữ giá/ MOQ cũ, cảnh báo A2 qua HTTP, giá ngày mai không đổi giá hôm nay, đơn cũ bất biến, quyền NV bán hàng và CSRF. HTTP thật tab Bảng giá/danh sách + chi tiết Áo A trả 200; ba bậc 50–99:120000, 100–299:110000, 300+:100000; giá 100 hôm nay=110000. Check sạch; makemigrations --check --dry-run: No changes detected. Không tạo/thay phiên bản giá trong CSDL thật, mọi phép ghi giá dùng PostgreSQL test. Server bản mới cổng 8000; chưa commit, dừng chờ người dùng.

Theo GIAO-VIEC, chạy lại 58 test toàn bộ đạt 70.995 giây trước commit [1.4]. GIAO-VIEC.md/BAO-CAO.md là file cục bộ, đã thêm .gitignore.


### Lịch sử lượt GIAO-VIEC trước – 1.5 từng chờ chốt, 1.1 khi đó chưa commit

1.5: mẫu dùng nguong_den là cận trên không bao gồm, ba khoảng [0,50 triệu), [50,150 triệu), [150 triệu,vô hạn). Form Hình 6.9 chỉ có Ngưỡng từ; chưa rõ khi thay ngưỡng một hạng có tự tạo phiên bản cho hạng kề để chỉnh Ngưỡng đến cùng ngày hay không, cũng chưa rõ lấy Ngưỡng đến từ hạng kế tiếp tại ngày mới hay giữ cận trên cũ. GIAO-VIEC chỉ định dừng 1.5 trong trường hợp này; chưa code UC27, chưa bật menu Chính sách hạng. Câu hỏi ghi BAO-CAO.md. Không làm tác vụ xét hạng định kỳ.

1.1: UC01 đúng tám trường, mã số thuế tùy chọn; EmailField của Django, SĐT chỉ chữ số và tùy dấu + đầu, tối đa 20 ký tự theo cột SQL (không tự thêm quy tắc đầu số nhà mạng). AUTH_PASSWORD_VALIDATORS dùng bốn validator Django: UserAttributeSimilarity (ten_dang_nhap/ho_ten/email/ten_cua_hang), MinimumLength 8, CommonPassword, NumericPassword. Mật khẩu được kiểm ở Ctrl khi đăng ký/đổi, không áp lại lên mật khẩu demo đã có. Không lưu mật khẩu rõ vào file/log.

TaiKhoanCtrl.dangKy tạo KhachHang kế thừa NguoiDung hạng DONG trong một transaction; cấp mã KH-xxxxx từ số lớn nhất đã có +1, khóa PostgreSQL advisory 110001 để không nhân đôi khi đăng ký đồng thời. Kiểm trùng riêng tên/email/SĐT và ràng buộc SQL; email/SĐT trùng có gợi ý link đăng nhập. Đăng ký thành công về đăng nhập, không tự tạo phiên đăng nhập. Form lỗi giữ dữ liệu ngoài mật khẩu.

UC03: XacThucCtrl.doiMatKhau khóa dòng NguoiDung; kiểm cũ/mới/nhập lại trước khi lưu. Đổi hash, đặt phai_doi_mat_khau=False, update_session_auth_hash giữ phiên hiện tại và xoay session id; phiên khác tự mất hiệu lực do hash thay đổi và bị hủy khi truy cập tiếp. Hộp thoại trong menu tài khoản cả hai layout, POST có CSRF; GET /doi-mat-khau mở lại hộp thoại (lỗi cũng tự mở). Không làm luồng bắt buộc đổi mật khẩu nhân viên mới ở 1.2.

Kết quả phần B: 10 test UC01/UC03 riêng đạt; toàn bộ 68 test đạt 87.059 giây; check sạch, makemigrations No changes detected. HTTP chỉ đọc hai trang 200, không đổi mật khẩu/tạo tài khoản demo thật. Đã ghi đè BAO-CAO.md gồm kết quả nguyên văn, file sửa và câu hỏi 1.5. Phần B chưa commit, dừng chờ soát.

GIAO-VIEC lượt 1.1-commit + 1.5-lam + 1.2-lam: 1.1 đã được soát đạt; chạy lại toàn bộ 68 test đạt 90.927 giây trước commit [1.1]. Phần B/C tiếp theo chưa commit. Hai câu hỏi ngưỡng của 1.5 đã được người dùng chốt trong giao việc mới, thay trạng thái chờ trước đây.


### GIAO-VIEC lượt 1.1-commit + 1.5-lam + 1.2-lam – 06/12/2026

A: đã commit `874bf93 [1.1] UC01 dang ky, UC03 doi mat khau` sau 68 test đạt 90.927 giây; 1.1 [x].

B/1.5: hai câu hỏi đã chốt tại docs/07 7.6. UC27 dùng phiên bản append-only, Ngưỡng đến lấy từ hạng trên tại ngày hiệu lực; tạo kèm hạng dưới nếu cần đổi cận trên, khóa cả ba hạng một transaction, báo rõ tên hạng kèm. Đồng 0, ngưỡng liên tục/cận trên loại trừ, tỷ lệ 0–100%, hạn mức không âm, ngày >= hôm nay. Bảng NB-04 sáu cột Hình 6.9, form phiên bản theo hạng, lịch sử xét hạng và chỉnh tay có lý do; đơn cũ bất biến. Không làm tác vụ hằng tháng 4.7.

C/1.2: UC28 danh sách cả khách/nhân viên đúng hai bộ lọc, tạo/sửa nhân viên, sửa liên hệ/trạng thái khách, khóa/mở khóa, không xóa. Cấp mã NV dưới advisory lock 120001; bảo vệ tự khóa/QTV hoạt động cuối cùng; audit sau commit ai/sửa ai/vai trò/trạng thái, không ghi hash/mật khẩu. Mật khẩu tạm ngẫu nhiên chỉ trong response tạo có never_cache/no-store; không session/messages/log. Q8(a) chuyển đăng nhập có cờ tới UC03, middleware buộc mọi trang ứng dụng về đó tới khi đổi, vẫn cho đăng xuất và tài nguyên kỹ thuật.

Đã đọc UC18/UC21: KHO lập kiểm kê, BAN_HANG lập hoàn, KE_TOAN duyệt cả hai. Một vai trò hợp lệ không có A1 đồng thời lập/duyệt; Ctrl giữ guard dữ liệu nhiều vai trò sai. Không cấm đổi vai trò vì lịch sử; khi làm UC18/UC21 vẫn kiểm khác người lập/duyệt ở chứng từ. Không thêm quyền kép/cột/bảng, không đổi schema.

19 test UC27/UC28 riêng đạt 38.471 giây. Django check sạch, makemigrations --check --dry-run: No changes detected. HTTP server mới cổng 8000: bốn trang chính sách/lịch sử/người dùng/thêm nhân viên trả 200 sau đăng nhập QTV. Không ghi chính sách hay tạo/sửa người dùng thật; các phép ghi thử ở CSDL test. B/C chưa commit, chờ nghiệm thu; kết quả toàn bộ và hướng dẫn thử ghi BAO-CAO.md.

Kết quả cuối lượt: `python manage.py test tinh_huong` đạt **87 test / 139.423 giây**, check sạch, makemigrations No changes detected. Chỉ phần A có commit; 1.5/1.2 giữ [~] chờ nghiệm thu. File untracked tu-dong-codex.ps1 xuất hiện ngoài các thao tác triển khai của lượt này; giữ nguyên, không đưa vào phần B/C.

GIAO-VIEC 1.5-1.2-commit + 2.1-2.2-lam: người soát đã duyệt 1.5/1.2; sửa ngưỡng NB-04 theo triệu từ dữ liệu (cả trường hợp ngưỡng đổi thành 60 triệu), chạy toàn bộ 87 test qua 108.925 giây trước hai commit riêng. Mốc 1 hoàn thành, đặt thẻ moc-1. Phần B tiếp theo 2.1/2.2 không commit.


### Lát 2.1/2.2 – UC04–UC06, chưa commit

A của GIAO-VIEC mới: đã sửa NB-04 ngưỡng theo triệu từ dữ liệu, 87 test qua 108.925 giây; commit 790b2f6 [1.5], 2ccf494 [1.2], thẻ moc-1 tại 2ccf494 trên main. Git sạch trước khi làm B.

B: danh sách/chi tiết/giỏ nối BanHangCtrl và GioHang đúng Bảng 4.15; phiên bản giá hiện hành dùng chung MOQ/giá, lưới chỉ nhãn tồn Q7, không con số tồn trong context/HTML. Khách chỉ thao tác giỏ mình, khóa khách trong transaction, không ghi tồn/giữ hàng/đơn. POST có CSRF, A1/A2/A3; dữ liệu mẫu có sẵn một giỏ rỗng, GET không tự tạo mới. Hình 6.4 giỏ dưới MOQ để giá/thành tiền — và cảnh báo thiếu N; chưa UC07 nên chỉ Tạm tính tiền hàng và nút Đặt hàng mờ ghi 2.3. Tổng/bậc giá tính lại trên server sau gửi/sửa, không thêm JS nghiệp vụ theo docs/08 8.4.

Người dùng đã chốt nhãn thẻ KH-02 lấy tình trạng tốt nhất trong biến thể Đang bán; có test ba mức và bỏ biến thể ngừng bán. Hình 6.2 chỉ có Mới nhất, hiện thực id giảm (bảng không created_at), 8 thẻ/trang. Đọc ảnh từ thư mục media có kiểm giới hạn đường dẫn, không tải ảnh ngoài. Các quyết định/giới hạn trình bày ghi docs/03, docs/05, docs/07, docs/08, docs/09.

25 test riêng UC04–UC06 + layout qua 25.387 giây; toàn bộ ban đầu 102 test qua 115.281 giây. Thêm test đúng chốt nhãn thẻ, kết quả cuối ghi BAO-CAO.md. Check sạch, makemigrations No changes detected. Server mới cổng 8000; GET danh sách/chi tiết/giỏ/lọc Trắng đều 200, đối chiếu giỏ/dòng giỏ/giữ hàng/tồn trước=sau True. Không thêm/sửa/xóa giỏ thật để lấy bằng chứng, chỉ thử ghi trong PostgreSQL test. 2.1/2.2 giữ [~], chưa commit.

Kết quả cuối phần B: toàn bộ **103 test qua / 118.146 giây**, bao gồm test nhãn thẻ theo chốt mới; check sạch, makemigrations No changes detected. BAO-CAO.md đã ghi đủ A/B, kết quả nguyên văn và các bước thử. Chưa commit 2.1/2.2.

GIAO-VIEC 2.1-2.2-commit + 2.3-2.4-lam: đã tái hiện lỗi None trong giỏ rỗng bằng test (thất bại trước sửa), sửa loi_chung|default_if_none, toàn bộ 104 test qua 117.558 giây. Người soát duyệt 2.1/2.2; đóng hai commit riêng trên main. UC07 tiếp theo chưa commit.


### Lượt 2.3-2.4-tiep – 06/12/2026

Không làm lại phần A: main vẫn tại0281c33 [2.2], trước đó d2f1303 [2.1]. Tiếp tục phần B đã có, không viết lại. check sạch và makemigrations --check --dry-run: No changes detected. Lần chạy119 test phiên bị ngắt chỉ có đầu log, không coi là bằng chứng qua. Lượt này chạy lại python manage.py test tinh_huong --noinput để Django tạo lại riêng CSDL test còn sót, toàn bộ **119 test qua / 314.054 giây**. Có15 test UC07, trong đó một TransactionTestCase xác nhận xóa giỏ sau commit thực, không thuộc TC06/TC07 đồng thời.

Đã rà đủ gạch đầu dòng GIAO-VIEC, docs/03/07 và các docs giao dịch/giao diện đã cập nhật. Nút Đặt hàng bật thật, KH-04 đủ phần phải/người nhận, Thanh toán ngay mờ lát4.1. Thông điệp→dòng code Hình3.3 và kết quả nguyên văn ghi BAO-CAO.md (ghi đè). Không thêm bảng/cột/migration, không cài thư viện/sửa biến môi trường Windows.

Server8000 đã chạy lại sau phiên trước dừng. Chỉ HTTP đăng nhập/GET: giỏ trống không >None<, /dat-hang và /dat-hang/xac-nhan quay về giỏ đúng tiền điều kiện. Đơn/chi tiết/lịch sử/giữ/tồn/giỏ thật trước=sau True; không đặt đơn thật hoặc thêm/sửa giỏ để kiểm. 2.3/2.4 giữ[~], chưa commit, chờ nghiệm thu. TC06/TC07 giữ cho2.5.

GIAO-VIEC 2.3-2.4-commit + 2.5-2.6-lam: người soát đã duyệt UC07 bằng CSDL thật. Chạy lại toàn bộ119 test qua239.377giây trước hai commit riêng2.3/2.4. Giữ nguyên đơn thật DH-2612-0001/SAN_SANG_XUAT/10820000, hai dòng giữ50 Đen/M và50 Trắng/M; không xóa/flush. Phần2.5/2.6 tiếp theo chưa commit.


### GIAO-VIEC 2.3-2.4-commit + 2.5-2.6-lam – 06/12/2026

A: toàn bộ119 test qua239.377giây, commit riêng a972f40 [2.3] UC07 b1-5 don nhap, MOQ, gia bac - TC01 TC02 TC03 và d999232 [2.4] UC07 b6-10 han muc, khoa ton, tao don, giu hang - TC04 TC05 TC08. PLAN2.3/2.4[x]. Trước phầnB/C, đơn thật DH-2612-0001 vẫn SAN_SANG_XUAT/10820000, giữ hai dòng50; không xóa/flush.

B: TransactionTestCase2 test, mỗi test5 vòng độc lập bằng SKU/khách fixture riêng từng vòng. Hai ThreadPool worker có hai kết nối riêng, Barrier ở cửa xacNhanDat, xác minh pg_backend_pid khác nhau và đóng kết nối ở finally; không mô phỏng khóa. TC06 qua5 vòng ngay; TC07 thất bại cả5: giỏ đã được request thắng xóa, request chờ lại đọc giỏ nên A1 thay A2. Sửa DatHangCtrl b6 đọc id/số lượng từ DTO server, đọc lại model/trạng thái/giá/chính sách, không lấy giá hay tiền nháp làm thẩm quyền. Khóa KH trước TonKho tăng bien_the_id vẫn giữ nguyên. moFormDatHang(...,donNhap=None) cho trang xác nhận/A2 hiện đúng nháp cả khi giỏ trống; vẫn không POST/GET tạo đơn khi chưa xác nhận. Sau sửa bộ17 test đồng thời+UC07 qua54.033giây, mỗi TC vẫn5 vòng. Thêm hồi quy HTTP nháp chờ→A2→khách chọn trả trước sau khi giỏ bị request thắng xóa.

C: UC09 FormDonHang/BanHangCtrl.layDonCuaKhach,xemChiTietDon; danh sách mới nhất/đúng một lọc trạng thái; chi tiết đầy đủ theo Hình6.5, chỉ đọc. Nút tương lai theo UC08/UC10, disabled ghi4.1/5.1. Chọn403 khác chủ (một dòng log actor/mã đơn),404 không tồn tại. Nhãn lịch sử get_trang_thai_moi_display cùng TextChoices DonHang, không đổi field/migration. Menu Đơn hàng của tôi và link từ thành công bật thật. 11 test riêng UC09+menu qua30.865giây. Kết quả toàn bộ cuối ghi BAO-CAO.md, B/C chưa commit.

Kết quả cuối lượt: toàn bộ **129 test qua/280.054giây**, gồm mỗi TC06/TC07 đều5 vòng thật, hồi quy HTTP A2 khi giỏ trống và UC09/TC27. check sạch, makemigrations No changes detected, diff --check sạch. HTTP danh sách/lọc/chi tiết mẫu/chi tiết đơn thật đều200, không >None<. Snapshot DH-2612-0001/chi tiết/giữ/tồn trước và sau HTTP giống hệt; không xóa/flush/tạo đơn thật. BAO-CAO.md đã ghi đè đủ A/B/C, nguyên nhân gốc và điều kiện nút. B/C giữ[~], chưa commit, chờ nghiệm thu.
