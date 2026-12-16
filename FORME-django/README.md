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

Mở `http://127.0.0.1:8000/`: từ lát 8, `/` chuyển tới `/dang-nhap` (chưa đăng nhập) hoặc trang đích theo vai trò.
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

**Thêm sản phẩm mẫu (tùy chọn).** Sau `nap_du_lieu_mau`, có thể chạy thêm:

```powershell
python manage.py nap_san_pham_mau
```

Lệnh thêm 2 danh mục mới (Áo khoác, Váy đầm) và 32 sản phẩm (219 SKU), mỗi sản phẩm có bảng giá
sỉ nhiều bậc và tồn kho từ một phiếu nhập thành phẩm. Dữ liệu được ghi qua đúng các lớp điều khiển
của UC25, UC26, UC15 bằng tài khoản Quản trị viên và NV kho, nên đi qua đủ các bước kiểm tra như khi
thao tác trên màn hình. Lệnh không tạo đơn hàng hay công nợ, và chạy lại thì bỏ qua sản phẩm đã có.
Ảnh minh họa nằm ở `static/img/san-pham/`; khi Quản trị viên tải ảnh thật lên (UC25), ảnh tải lên được ưu tiên hiển thị.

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

## Chạy bản ZIP cập nhật trên Windows

Tại thư mục có `manage.py`, tạo môi trường Python bằng PowerShell. Dùng các biến PostgreSQL và khóa ứng dụng đã cấu hình theo `.env.mau`. File mẫu chỉ liệt kê tên biến.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Với cơ sở dữ liệu demo mới, đặt `MAT_KHAU_DEMO` và chạy `manage.py nap_du_lieu_mau` trước khi mở web. Với cơ sở dữ liệu đang dùng, bước migrate đủ để chạy bản cập nhật mà vẫn giữ dữ liệu. Khách hàng và nhân viên bán hàng mở **Thông báo** trên thanh đầu trang. Trên Linux/Vercel không có font Windows, xuất PDF tự dùng font DejaVu Sans đi kèm ở `m7_bao_cao/fonts/`; muốn đổi font thì đặt `BANSI_FONT_PDF`.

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


### Thử UC04–UC06 (lát 2.1/2.2, chưa commit)

Server cổng 8000, đăng nhập cuahangb với mật khẩu demo hiện tại. Mở /san-pham để lọc danh mục/màu/kích thước/khoảng giá, chọn Áo thun A để xem lưới màu × size và giá sau chiết khấu. Nhập 50 Đen/M và 50 Trắng/M rồi Thêm vào giỏ: /gio-hang phải hiện 100/50, giá bậc 110.000 đ, thành tiền 11.000.000 đ. Thêm 20 Quần kaki K Be/30 vẫn lưu nhưng cảnh báo thiếu 10, giá/thành tiền —. Cập nhật hoặc xóa dòng bằng nút trong giỏ. Thêm/sửa/xóa giỏ không giữ hàng. Chỉ có Tạm tính tiền hàng; Đặt hàng đang mờ và ghi lát 2.3, chưa có UC07. Các phép thử ghi tự động thực hiện ở CSDL test; các bước trên khi tự bấm sẽ thay đổi giỏ demo thật.


### Thử UC07 (lát 2.3/2.4, chưa commit)

Đăng nhập cuahangb tại http://127.0.0.1:8000/dang-nhap, thêm 50 Áo thun A Đen/M và 50 Trắng/M vào giỏ. Từ /gio-hang chọn Đặt hàng để tới /dat-hang, kiểm thông tin nhận mặc định và hình thức thanh toán. Chọn Mua chịu, Xem bảng tổng hợp: tiền hàng11.000.000, CK Bạc3%330.000, phí150.000, tổng10.820.000. Xác nhận đặt hàng mới tạo đơn và giữ hàng; thành công có mã DH-YYMM-NNNN, trạng thái Sẵn sàng xuất kho, giỏ được xóa. Nếu chọn Trả trước thì Chờ thanh toán và giữ48h; Thanh toán ngay còn mờ ghi lát4.1. Giá/chính sách thay đổi sẽ yêu cầu xác nhận lại; thiếu hạn mức hoặc có nợ quá hạn phải hỏi chuyển trả trước, không tự chuyển.

Các bước xác nhận trên ghi đơn/giữ hàng thật trong bộ demo. Kiểm thử tự động dùng PostgreSQL test, không đặt đơn thật để lấy bằng chứng. TC06/TC07 đồng thời để lát2.5.


### Thử UC09 (lát2.6, chưa commit)

Đăng nhập cuahangb rồi mở http://127.0.0.1:8000/don-hang hoặc menu Đơn hàng của tôi. Chỉ lọc trạng thái, đơn mới nhất đứng trước. Mở DH-2610-0110 để xem chi tiết,5 dòng lịch sử, vận đơn/giao dịch; mở DH-2612-0001 thật đã có từ lượt soát UC07 để xem Sẵn sàng xuất kho. Các trang chỉ đọc, không làm mất giữ hàng của đơn này. Thanh toán ngay/Yêu cầu hủy-trả-đổi chỉ hiện khi đủ điều kiện và vẫn mờ ghi lát4.1/5.1. Khách khác mở mã đơn không sở hữu nhận403 và có log, mã không tồn tại404. Đơn đặt thành công có link Xem chi tiết đơn. Không xóa đơn DH-2612-0001; Mốc3 còn dùng thử xuất kho, chỉ người dùng tự flush+nạp trước buổi demo.

## Thử lát 3.4 – UC13 giao hàng và vận chuyển giả lập

- NV bán hàng mở **Giao hàng** (`/noi-bo/ban-hang/giao-hang`): đơn Đã xuất kho có nút **Tạo vận đơn**, rồi
  **Xác nhận bàn giao**; đơn Đang giao có mục **Cập nhật thủ công** (bắt buộc lý do và bằng chứng, UC13 A4).
- Trang giả lập hãng vận chuyển: `/gia-lap/van-chuyen`. **Chỉ mở khi `DJANGO_DEBUG=1` hoặc khi đăng nhập bằng
  tài khoản nhân viên**; người khác nhận 404. Trang này đóng vai tác nhân ngoài, không thuộc 29 UC (docs/06 6.3).
  Mỗi dòng vận đơn có nút Giao thành công; Giao không thành công, giao lại; Hoàn hàng; Gửi lại sự kiện giao
  thành công. Các nút gửi thẳng tới `POST /tich-hop/van-chuyen/webhook` với chữ ký HMAC bằng
  `KHOA_KY_VAN_CHUYEN` và `quay_lai=1`, nên sau khi bấm trình duyệt quay lại trang giả lập kèm thông báo
  (gọi máy-máy không có `quay_lai` thì webhook trả JSON). Nút **Lỗi kết nối khi tạo vận đơn** làm lần Tạo vận đơn kế tiếp báo
  lỗi để thử nhập mã vận đơn thủ công (UC13 A1); cờ lưu trong cache của tiến trình `runserver`.

## Thử lát 4.1–4.3 – thanh toán, ghi thu, công nợ

- Khách đặt đơn **Trả trước**, bấm **Thanh toán ngay** (trang đặt hàng thành công hoặc chi tiết đơn) -> sang trang
  giả lập cổng `/gia-lap/cong-thanh-toan` (mở khi `DJANGO_DEBUG=1` hoặc khi đã đăng nhập). Năm nút: Thanh toán thành
  công; Khách hủy / cổng từ chối; Không gửi kết quả; Gửi kết quả sai chữ ký hoặc sai số tiền; Gửi lại kết quả lần nữa.
  Mỗi nút đưa trình duyệt về trang **Kết quả thanh toán** (`/thanh-toan/quay-ve?maGD=...`).
- Sau nút **Không gửi kết quả**, giao dịch ở Chờ xác minh. Chạy `.\.venv\Scripts\python.exe manage.py tac_vu_dinh_ky --viec
  doi_soat_cong` để đối soát (hoặc `--lap 60` trong một cửa sổ riêng khi demo). Bản giả lập cổng lưu yêu cầu trong thư
  mục `gia_lap_du_lieu/` (đã bỏ qua trong git).
- Kế toán: **Ghi nhận thu** (`/noi-bo/tai-chinh/ghi-thu`) – chọn đơn trả trước / khoản phải thu, nhập số tiền, phương
  thức, ngày thu, mã tham chiếu ngân hàng, đính kèm chứng từ (ảnh JPEG/PNG/WebP hoặc PDF, tối đa 5 MiB). Chứng từ lưu ở
  thư mục `chung_tu/` (không phục vụ công khai, đã bỏ qua trong git).
- Kế toán: **Công nợ khách hàng** (`/noi-bo/tai-chinh/cong-no`) – chọn khách, lọc Sắp đến hạn / Quá hạn, **Xuất danh sách
  nhắc nợ** (.xlsx). Khách: menu **Công nợ** (`/cong-no`), nút **Trả nợ** đi qua cổng giả lập.

## Thử lát 4.4 – UC12 đơn ngoại lệ, hết hạn giữ hàng

Rút ngắn thời hạn khi demo (docs/05 mục 5.5), ví dụ trong PowerShell trước khi chạy server và tác vụ:
`$env:BANSI_GIU_HANG_GIO = "0.05"` (3 phút giữ hàng), `$env:BANSI_NGOAI_LE_GIO = "0.1"` (6 phút xử lý ngoại lệ).

1. Cửa hàng B đặt một đơn trả trước, không thanh toán.
2. Hết hạn giữ: `.\.venv\Scripts\python.exe manage.py tac_vu_dinh_ky --viec het_han_giu_hang` (hoặc `tac_vu_dinh_ky --lap 60`).
   Đơn vào NB-01 "Đơn ngoại lệ" (đăng nhập `banhang`), lý do "Quá hạn giữ", tồn đã giữ giảm.
3. "Giữ lại hàng": đơn về Chờ thanh toán với hạn giữ mới, tạo bản ghi giữ hàng mới; lần quá hạn sau không giữ lại được nữa (A3).
4. Hoặc khách thanh toán đủ khi đơn đang ngoại lệ (KH-05 "Thanh toán ngay"): đủ hàng thì Sẵn sàng xuất kho; thiếu thì
   "Đã TT, thiếu hàng" (TC12).
5. "Hủy": đơn Đã hủy, giải phóng hàng. Tiền về sau hủy (cổng hoặc Kế toán ghi thu chuyển khoản) vào danh sách Tiền chờ hoàn
   ở cuối NB-01 (TC13, TC33); NV mở chi tiết đơn, "Lập đề nghị hoàn".
6. Hết thời hạn xử lý ngoại lệ mà chưa thu đồng nào: chạy lại tác vụ, đơn tự hủy (A5).

## Thử lát 4.5 – UC21 duyệt và thực hiện hoàn tiền

1. Có đơn trong Tiền chờ hoàn (xem lát 4.4 bước 5); `banhang` mở chi tiết đơn trên NB-01, "Lập đề nghị hoàn".
2. Đăng nhập `ketoan_mai`, NB-03 "Đề nghị hoàn tiền", mở đề nghị: thấy các khoản thu gốc và số đã hoàn trước đó.
   "Duyệt" (Kế toán khác người lập). Tổng đề nghị vượt tổng đã thu thì bị chặn (A1).
3. "Thực hiện hoàn": thu gốc chuyển khoản/tiền mặt thì nhập mã tham chiếu và chứng từ; thu gốc online thì gửi tới cổng.
   Chọn kết quả cổng ở `/gia-lap/cong-thanh-toan/hoan-tien`: thành công, từ chối (A2, thử lại được), không phản hồi
   (A3, TC15: Chờ xác minh, chưa cho hoàn lại). Đối soát: `.\.venv\Scripts\python.exe manage.py tac_vu_dinh_ky --viec doi_soat_cong`.

## Thử lát 4.6 – UC22 chi phí

Đăng nhập `ketoan_mai`, NB-03 "Chi phí": ghi khoản chi (số tiền 0 hoặc ngày mai bị chặn – A1); "Sửa" khoản nhập tay, giá trị
cũ ghi vào `logs/forme.log`; "Hủy" khoản nhập tay (trang xác nhận) xóa dòng và ghi giá trị cũ vào log. Dòng hao hụt, hàng
hỏng do hệ thống ghi (gắn phiếu kiểm kê, phiếu nhập) không có nút Sửa, Hủy.

## Thử lát 4.7 – chuyển nợ quá hạn, xét hạng

Ngày giả lập bằng `--ngay` (chỉ áp cho hai việc này):
- `.\.venv\Scripts\python.exe manage.py tac_vu_dinh_ky --viec chuyen_no_qua_han --ngay 2026-12-25`: khoản phải thu qua
  ngày đến hạn còn số dư chuyển Quá hạn (NB-03 Công nợ khách hàng); khách đó chọn mua chịu bị từ chối (TC05).
- `... --viec xet_hang --ngay 2027-01-01`: xét hạng mọi khách một lần mỗi tháng; đổi hạng thì có dòng ở NB-04 lịch sử xét
  hạng. Không nâng nếu có nợ quá hạn hoặc trả trễ trong 3 tháng. Đơn đã đặt giữ chiết khấu cũ (TC08).

## Thử lát 4.8 – giao dịch Cần đối soát

Tạo giao dịch Cần đối soát: KH-05 "Thanh toán ngay", trên trang cổng giả lập chọn nút sai số tiền. Đăng nhập `ketoan_mai`,
NB-03 "Ghi nhận thu", bảng "Giao dịch cần đối soát": "Xác nhận" (ghi nhận như kết quả đúng) hoặc nhập lý do rồi "Từ chối"
(Thất bại, đơn không đổi).

## Thử lát 5.1 – yêu cầu hủy trước xuất (chưa commit)

Đăng nhập `cuahangb`, mở một đơn chưa xuất kho ở "Đơn hàng của tôi", bấm "Yêu cầu hủy đơn", nhập lý do, gửi (mã YC-…).
Đăng nhập `banhang`, NB-01 tab "Yêu cầu hủy/trả/đổi", mở yêu cầu: "Duyệt" (đơn Đã hủy; đơn đã thu tiền thì có đề nghị
hoàn chờ Kế toán duyệt ở NB-03) hoặc nhập lý do rồi "Từ chối". Kế toán duyệt và thực hiện hoàn: yêu cầu Hoàn tất.

## Thử lát 5.2 – hủy sau xuất, hoàn hàng (chưa commit)

Đơn Đã xuất chưa bàn giao: khách gửi "Yêu cầu hủy đơn", NV bán hàng duyệt -> có lệnh nhận hàng. Đăng nhập `kho`, NB-02 tab
"Nhận hàng trả/hoàn", mở lệnh, nhập Đạt / Lỗi / Không chấp nhận cho từng SKU rồi "Xác nhận phân loại"; nhận chưa đủ thì
có lệnh nhận tiếp. Đủ lượng xuất thì đơn mới chuyển Đã hủy. Giao thất bại (trang giả lập vận chuyển "Hoàn hàng") đi cùng
màn hình này.
