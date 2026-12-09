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

| | Mục | Căn cứ |
| --- | --- | --- |
| `[ ]` | Mật khẩu lưu dạng băm bằng bộ băm mặc định của Django (PBKDF2); không lưu dạng rõ ở đâu, kể cả log và dữ liệu mẫu | Bảng 1.2, UC01 b4 |
| `[ ]` | Thông báo lỗi đăng nhập dùng câu chung "thông tin không đúng" | UC02 A1 |
| `[ ]` | Khóa tạm 15 phút sau 5 lần sai liên tiếp (backend xác thực tự viết, ghi `so_lan_sai`, `khoa_den`) | UC02 A1 |
| `[ ]` | Khách chỉ xem dữ liệu của mình; kiểm tra chủ sở hữu ở lớp điều khiển, không dựa vào ẩn nút | Bảng 1.2, Bảng 4.37, UC09 A1 |
| `[ ]` | Người lập khác người duyệt cho hoàn tiền và kiểm kê, kiểm ở cả Python và `CheckConstraint` | Bảng 1.2, BR11, UC21 |
| `[ ]` | Mọi thay đổi tiền, tồn, hạng đều có lịch sử | Bảng 1.2 |
| `[ ]` | Kết quả cổng thanh toán và webhook vận chuyển xác minh chữ ký HMAC trước khi ghi | UC08 b5 |
| `[ ]` | `SECRET_KEY`, mật khẩu CSDL, khóa ký đọc từ biến môi trường; không viết vào `settings.py` | – |
| `[ ]` | File `.env` (nếu dùng) nằm trong `.gitignore` | – |
| `[ ]` | Truy vấn qua ORM hoặc tham số hóa; `RawSQL`, `cursor.execute` phải truyền tham số, không nối chuỗi | – |
| `[ ]` | Giữ `CsrfViewMiddleware`; chỉ hai điểm nhận từ hệ thống ngoài (đã có chữ ký) dùng `@csrf_exempt` | – |
| `[ ]` | Không dùng bộ lọc `safe`, `mark_safe` với nội dung người dùng nhập (lý do yêu cầu, mô tả) | – |
| `[ ]` | Ảnh tải lên: kiểm định dạng ảnh, giới hạn dung lượng, không cho tải tệp thực thi | UC10 b3, UC25 b2 |
| `[ ]` | `DEBUG=False` khi demo cuối; `ALLOWED_HOSTS` chỉ `localhost`, `127.0.0.1` | – |
| `[ ]` | Dữ liệu mẫu không chứa thông tin thật của ai | – |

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

### Người 2 – lát 2.1–2.6, 4.4, 5.1, 5.3, 5.4, phần UC14 của 5.2 (08/12/2026) – CHƯA chạy, chờ nghiệm thu

Viết mã trên máy không có Django/psycopg (không tải được gói), chỉ kiểm `py_compile`. Chưa chạy check, migration check hay test; chưa commit. Chi tiết, điểm nối và cách kiểm ở `../BAN-GIAO-NGUOI-2.md`; quyết định tạm ở docs/07 mục cuối; đường dẫn ở docs/03 3.18. Không thêm bảng/cột/migration.
