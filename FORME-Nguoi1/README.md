# FORME – Website quản lý bán sỉ quần áo (bản Django)

Hiện thực bản phân tích thiết kế RPN3 (đồ án Phân tích hệ thống thông tin quản lý, D24 – Nhóm 03)
bằng **Python 3.12, Django 5.2, PostgreSQL 16**. Một người cùng Codex làm toàn bộ, chạy trên máy cá nhân,
không đẩy lên GitHub.

Mốc **0** (lát **0.1–0.6**) đã được người dùng nghiệm thu đạt và commit trên `main`;
thẻ `moc-0` đánh dấu mốc này. Lát **1.3** (UC25) đã nghiệm thu và commit trên `main`; lát **1.4** (UC26) đã nghiệm thu và commit.
Tiếp tục theo `PLAN.md`, chỉ commit lát khi người dùng nói đạt.

## Bắt đầu

Làm theo `PROMPT-CODEX.md` từ trên xuống:

1. Giải nén vào một thư mục, ví dụ `D:\FORME-django`. Mở terminal ở đó, chạy `codex`.
2. Dán **câu lệnh 1**: Codex cài Python, PostgreSQL, tạo CSDL, đặt biến môi trường.
3. Mở terminal mới, chạy `codex` lại, dán **câu lệnh 2**: Codex đọc tài liệu, khởi tạo git cục bộ, báo cáo.
4. Chốt câu hỏi Q1–Q8, rồi lặp **câu lệnh 3** cho từng lát đến hết.

## Cấu trúc

```
AGENTS.md          quy tắc bắt buộc cho Codex (Codex tự đọc)
BRIEF.md           làm gì, thế nào là thành công
PLAN.md            thứ tự làm 44 lát, mỗi lát: chờ gì, TC nào, bằng chứng gì
NOTES.md           quyết định đã chốt, bảo mật, git cục bộ
PROMPT-CODEX.md    các câu lệnh dùng với Codex từ đầu đến cuối
docs/              chín file thiết kế hiện thực:
                   01 kiến trúc Django      02 cơ sở dữ liệu       03 đối chiếu 29 UC
                   04 máy trạng thái        05 quy tắc, giao dịch  06 hệ thống ngoài, tác vụ định kỳ
                   07 sai lệch, câu hỏi     08 giao diện chung     09 yêu cầu giao diện từ bản cũ
tai-lieu-goc/      RPN3 đầy đủ + 46 hình – NGUỒN SỰ THẬT, chỉ đọc
tham-khao/         hai bản giao diện mẫu cũ (Flask, HTML) – chỉ đọc
```

## Chạy khung 0.1 (chưa migrate)

Mục này mô tả mốc 0.1 đã nghiệm thu. Hiện đã làm 0.2 theo phê duyệt: custom user được bật,
migration đầu tiên đã chạy, gồm 31 bảng nghiệp vụ và 6 bảng hệ thống Django. Không áp lại điều kiện
"CSDL trống trước 0.2" cho CSDL đã migrate thành công ở chính lát 0.2.

Mở PowerShell mới tại thư mục chứa `manage.py` để nhận các biến môi trường người dùng đã đặt:

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py dbshell
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Mở `http://127.0.0.1:8000/`: trang chủ trống chỉ có logo FORME, không dùng session hay đăng nhập.
**Không chạy migrate ở 0.1.** Trước 0.2, CSDL có bất kỳ bảng nào thì dừng báo người dùng.
Lát 0.2 tạo đủ 31 model, khai báo custom user `NguoiDung` rồi mới migrate lần đầu theo Q9.

## Chạy sau khi đã hoàn thành các lát liên quan

Trước buổi demo, chủ động làm mới dữ liệu bằng hai lệnh sau. `flush` xóa toàn bộ dữ liệu trong
CSDL đang cấu hình, gồm tài khoản và các chứng từ, nhưng giữ lược đồ; chỉ dùng cho bộ demo:

```powershell
python manage.py flush --no-input
python manage.py nap_du_lieu_mau
```

Dữ liệu mẫu còn đúng điều kiện TC04 khoảng **9 ngày sau lần nạp**. Lệnh nạp không có chức năng xóa;
chạy lại khi mẫu còn nguyên thì không ghi thêm hoặc đổi ngày. Khi mẫu đã quá hạn, lệnh dừng và in
đúng hai lệnh trên để người dùng tự chạy. `MAT_KHAU_DEMO` phải có trong môi trường trước khi nạp;
thiếu biến thì lệnh dừng trước khi ghi, không dùng mật khẩu dự phòng.

CSDL PostgreSQL trên máy này có tên chính xác `Webbansiquanao`, chủ sở hữu `bansi`.
Biến môi trường người dùng `DB_NAME` phải là `Webbansiquanao` (giữ nguyên chữ hoa `W`);
`DB_USER=bansi`, `DB_HOST=localhost`, `DB_PORT=5432`. Mật khẩu và khóa chỉ đọc từ biến môi trường.

```
.venv\Scripts\activate
python manage.py migrate
python manage.py nap_du_lieu_mau
python manage.py runserver
```

Mở `http://localhost:8000/dang-nhap`. Cửa sổ terminal thứ hai chạy tác vụ định kỳ khi demo:
`python manage.py tac_vu_dinh_ky --lap 60`.

Kiểm thử: `python manage.py test` (toàn bộ) hoặc `python manage.py test tinh_huong` (34 tình huống RPN3).

## Điều quan trọng nhất

Giảng viên cầm RPN3 đối chiếu với website. Không thêm chức năng, không đổi tên, luồng đúng từng bước.
Lý do đầy đủ ở `AGENTS.md`.

## Thử lát 0.4 – đăng nhập và phân quyền

Lát 0.4 đã nghiệm thu và commit; lát 0.5 đã nghiệm thu và commit; lát 0.6 đã nghiệm thu và commit; Mốc 0 hoàn thành. Từ nay chạy `python manage.py runserver 127.0.0.1:8000`. Mở `http://127.0.0.1:8000/dang-nhap`; tài khoản demo `cuahangb` về KH-02 `/san-pham`, `kho` về NB-02 `/noi-bo/kho/xuat-kho`. Mật khẩu lấy từ `MAT_KHAU_DEMO`, không ghi ở tài liệu. Nút Đăng xuất gửi POST có CSRF; truy cập GET `/dang-xuat` trả 405 và giữ phiên. Khách vào trang nội bộ hoặc Kho vào Công nợ nhận 403. Các trang chủ chỉ là trang tạm, chưa có nội dung nghiệp vụ. Chạy `python manage.py test tinh_huong` để kiểm chứng UC02 trên PostgreSQL test.


## Thử layout lát 0.5

Mở `/dang-nhap`, dùng mật khẩu từ `MAT_KHAU_DEMO`; đăng nhập lần lượt `banhang`, `kho`, `ketoan_mai`, `ketoan_ha`, `qtv`. Mỗi lần chụp thanh trên, thanh bên và tên trang tạm, rồi bấm Đăng xuất trước tài khoản tiếp theo. Thanh trên lấy tên và vai trò thật; không có bộ chọn vai trò. Các mục menu chưa có màn hình thật đều mờ, không có liên kết, ghi lát sẽ làm. Bốn trang chủ tạm nội bộ dùng layout nội bộ; từ 0.6, trang khách hàng dùng layout cổng khách hàng, không có thanh bên. Bảng đối chiếu layout/những việc để sau nằm ở `docs/09` mục 9.3. Cổng 8004 đã tắt.


## Thử lát 0.6

Mở http://127.0.0.1:8000/dang-nhap, Ctrl+F5 để nạp CSS mới. KH-01 dùng thẻ giữa nền xanh đậm; mỗi lỗi chỉ hiện một lần. Với tài khoản chưa có lần sai, sai hai lần thì còn 3 lượt; lần sai thứ năm báo khóa tạm 15 phút, lượt kế tiếp liên hệ quản trị viên. Tên không tồn tại không hiện số lượt. Dùng tài khoản cuahangb với mật khẩu từ MAT_KHAU_DEMO để xem /san-pham: thanh trên Cửa hàng B · Hạng Bạc, menu chưa có màn hình thật mờ và không link; nội dung vẫn chỉ tên KH-02. Các thử khóa thực hiện tự động trên PostgreSQL test, không khóa tài khoản demo thật.


## Thử lát 1.3 – danh mục, sản phẩm, biến thể (UC25)

Đăng nhập qtv, mở http://127.0.0.1:8000/noi-bo/quan-tri/san-pham hoặc menu Danh mục, sản phẩm. Thêm/sửa danh mục ngay dưới danh sách. Chọn Thêm sản phẩm, QTV nhập mã, tên, danh mục, mô tả, trạng thái; không có ô MOQ. Khai báo màu/kích thước, bấm Gợi ý SKU, sửa SKU nếu cần rồi chọn ảnh và Lưu sản phẩm và biến thể. Ảnh JPEG/PNG/WebP tối đa 5 MiB, được lưu dưới media/san_pham/<mã>/; CSDL chỉ giữ thư mục. Sản phẩm mới chưa có bảng giá hiệu lực hiện ghi chú chưa được bán, khai báo tại UC26/tab Bảng giá (lát 1.4).

Áo thun A đã có chứng từ: mở Sửa sẽ không có nút Xóa sản phẩm/biến thể, chỉ Ngừng bán. Sản phẩm mới chưa phát sinh có nút xóa và xác nhận; tồn 0 được xóa cùng transaction. Không dùng thao tác này để thử xóa dữ liệu mẫu thật; bộ test đã kiểm tra A2 và xóa hợp lệ trên PostgreSQL test riêng. Chạy `python manage.py test tinh_huong` để kiểm chứng. Nhân viên kho vào URL trên nhận 403.


## Thử lát 1.4 – UC26 Bảng giá

Đăng nhập qtv, mở http://127.0.0.1:8000/noi-bo/quan-tri/bang-gia (menu MOQ và bậc giá / tab Bảng giá), chọn Giá sỉ của Áo thun A. Trang hiện MOQ 50 và ba bậc giá đang hiệu lực, lịch sử phiên bản. Form mới nhập MOQ/ngày hiệu lực chung và từng bậc. Ngày không trước hôm nay; bậc phải liên tục, không chồng lấn, bậc đầu bằng MOQ, giá > 0. Giá tăng ở bậc sau sẽ cảnh báo để QTV xác nhận rồi lưu. Bậc cuối Đến có thể trống (vô hạn).

Lưu ngày mai không đổi MOQ/giá áp dụng hôm nay. Lưu lại cùng ngày tương lai thay cả phiên bản lên lịch ngày đó; phiên bản đã hiệu lực không được ghi đè. Đơn cũ giữ nguyên giá đã chụp. Các phép thử ghi/thay lịch/rollback đã chạy trên CSDL test; không tạo phiên bản giá mới cho dữ liệu mẫu thật khi kiểm HTTP. `python manage.py test tinh_huong` chạy toàn bộ test. Phần tra giá dùng lại ở 2.x giữ tên SanPham.datMOQ và SanPham.layDonGia theo Bảng 4.11.


## Thử phần B – lát 1.1, chưa commit

Mở /dang-nhap → Đăng ký khách sỉ (link đã bật), nhập đúng tám trường; mã số thuế có thể trống, dùng mật khẩu mới đủ mạnh theo hướng dẫn form. Đăng ký thành công về đăng nhập và tài khoản ở hạng Đồng. Không ghi mật khẩu vào file cấu hình hay báo cáo.

Sau đăng nhập, bấm tên tài khoản trên thanh trên (khách hoặc nội bộ) → Đổi mật khẩu. Nhập cũ, mới và nhập lại → Lưu. Phiên hiện tại còn, phiên ở trình duyệt khác mất hiệu lực khi truy cập tiếp. Không thử đổi mật khẩu demo thật nếu muốn giữ bộ demo; các kiểm thử hai phiên đã chạy trên CSDL test. UC27/lát 1.5 chưa code do câu hỏi ngưỡng đã ghi BAO-CAO.md theo GIAO-VIEC.
