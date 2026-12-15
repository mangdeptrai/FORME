# 09. Yêu cầu giao diện rút ra từ hai bản cũ

Trước khi có kiến trúc chung, hai thành viên đã làm hai bản giao diện mẫu (nằm ở `tham-khao/`):

| Bản | Công nghệ | Phạm vi |
| --- | --- | --- |
| `tham-khao/frontend-nguoi-4/` | Flask (Python) | Phía khách hàng (UC01–11) và quản trị (UC25–28) |
| `tham-khao/frontend-nguoi-5/` | HTML tĩnh + JavaScript | Nội bộ: NV bán hàng, NV kho, Kế toán (UC12–24, UC29) |

**Không chép mã từ hai bản này.** Được giữ lại: bố cục, câu chữ hướng dẫn, cách trình bày bảng. Bản Người 5
là nền của hệ thống giao diện chung (`docs/08`).

Hai bảng dưới liệt kê **những chỗ hai bản cũ làm khác RPN3**. Khi làm giao diện của một lát, agent phải đối
chiếu bảng tương ứng và làm theo cột "Phải thành". Mỗi mục có căn cứ trong RPN3.

## 9.1. Phía khách hàng và quản trị (từ bản Flask)

Áp dụng cho các lát 0.6, 1.1–1.5, 2.1–2.4, 2.6, 4.1 (trang giả lập cổng), 4.3 (UC11), 5.1, 5.3, 5.4 (UC10).

Chuyển sang Django: **không chép mã Python** của bản Flask; dữ liệu và tính toán (MOQ, giá bậc, chiết khấu,
hạn mức) do lớp điều khiển trả về, mẫu chỉ hiển thị. Màu và tên thương hiệu theo `docs/08` (FORME, bộ màu
của Người 5), bỏ tên "ALTAVAL".

| # | Bản cũ | Phải thành | Căn cứ |
| --- | --- | --- | --- |
| 1 | Chọn một biến thể + một ô số lượng | **Lưới màu × kích thước**, nhập số lượng từng ô, tự cộng tổng, báo đạt MOQ | UC05 b3–4, Hình 6.3 |
| 2 | Giỏ hàng gộp theo sản phẩm, mất biến thể | Giỏ hiện từng dòng biến thể, nhóm theo sản phẩm, cột Biến thể, SL, MOQ (đạt/chưa), Đơn giá bậc, Thành tiền | UC06 b3, Hình 6.4 |
| 3 | Ô số lượng ép tối thiểu bằng MOQ | Không ép; MOQ tính trên tổng biến thể, chưa đạt thì cảnh báo dòng | BR02, UC06 A2 |
| 4 | Hiện "Tồn kho tham khảo 500" | Chỉ hiện Còn hàng / Sắp hết / Hết hàng trên từng ô lưới | UC05 b3 |
| 5 | Chưa có giá sau chiết khấu | Bảng bậc giá kèm cột giá sau chiết khấu theo hạng | UC05 b2 |
| 6 | Đặt hàng và thanh toán gộp làm một; đơn tạo khi bấm thanh toán | Tách: đặt hàng xong ra mã đơn; đơn trả trước có nút "Thanh toán ngay" sang UC08 | UC07 b10, UC08 |
| 7 | "Mua chịu" luôn tắt | Hiện khi hạng có hạn mức > 0, kèm khung hạn mức, dư nợ, cam kết, còn khả dụng | UC07 b1, Hình 6.4 |
| 8 | Tóm tắt chưa có chiết khấu, phí vận chuyển | Bảng: Tiền hàng, Chiết khấu hạng x%, Phí vận chuyển, Tổng thanh toán | UC07 b4, Hình 6.4 |
| 9 | Chưa có | Vượt hạn mức thì hiện lý do, hạn mức còn lại, hỏi chuyển sang trả trước | UC07 A2 |
| 10 | Trạng thái "Chờ xác nhận", "Giao thành công" | Nhãn từ `get_..._display` (nhãn của `TextChoices`), ví dụ Chờ thanh toán, Hoàn thành | `docs/08` mục 8.6 |
| 11 | Danh sách đơn hiện đơn của mọi người | Chỉ đơn của khách đăng nhập, lọc theo trạng thái | UC09 b1, A1 |
| 12 | Chi tiết đơn sơ sài | Dòng hàng, tiền, hình thức và trạng thái thanh toán, mã vận đơn, lịch sử trạng thái, yêu cầu liên quan, hạn giữ hàng còn lại, nút theo trạng thái | UC09 b3–4, Hình 6.5 |
| 13 | Trang thanh toán nội bộ | Trang **giả lập cổng** ở `/gia-lap/...`, dải chữ "Trang giả lập", các nút ở `docs/06` mục 6.2 | `docs/06`, `docs/08` mục 8.5 |
| 14 | Chưa có | Hộp thoại Gửi yêu cầu hủy, trả, đổi | UC10, Bảng 6.3 |
| 15 | Chưa có | Trang Công nợ của khách | UC11 |
| 16 | Đăng ký chỉ có tên, email, SĐT, mật khẩu | Tên cửa hàng, họ tên người liên hệ, email, SĐT, địa chỉ, mã số thuế (không bắt buộc), tên đăng nhập, mật khẩu | UC01 b1 |
| 17 | Đăng nhập nhận mật khẩu bất kỳ | Do BE xác thực; giao diện hiện "thông tin không đúng" kèm số lần thử còn lại | UC02 A1, Hình 6.1 |
| 18 | Có nút Xóa sản phẩm không kiểm phát sinh | Sản phẩm/biến thể đã có đơn hoặc phiếu kho không hiện nút xóa, chỉ Ngừng bán; chưa phát sinh được xóa có xác nhận, theo chốt lát 1.3 | UC25 A2 |
| 19 | Sửa được tồn kho trong form sản phẩm | Bỏ ô tồn kho | BR07, UC15 |
| 20 | Trạng thái "Sắp hết hàng" | Chỉ Đang bán, Ngừng bán | Bảng 4.36 |
| 21 | Biến thể là chuỗi chữ | Bảng biến thể: màu, kích thước, SKU (hệ thống gợi ý), trạng thái | UC25 b3 |
| 22 | Sửa đè bảng giá | Hiện phiên bản đang hiệu lực và đã lên lịch; form **tạo phiên bản mới** có MOQ, các bậc, ngày hiệu lực; báo dòng lỗi chồng lấn | UC26 |
| 23 | Sửa đè chính sách hạng; Vàng hạn mức 100 tr | Form tạo phiên bản mới có ngày hiệu lực; dữ liệu do BE trả (Vàng 50 tr theo Bảng 1.6); thêm điều chỉnh hạng thủ công có lý do; xem lịch sử xét hạng | UC27, Hình 6.9 |
| 24 | Có nút Xóa người dùng | Chỉ thêm, sửa, khóa, mở khóa; nhân viên mới nhận mật khẩu tạm | UC28 |

## 9.2. Nội bộ (từ bản HTML của Người 5)

Áp dụng cho các lát 0.5, 3.1–3.4, 4.2–4.8, 5.1–5.4 (UC14, UC17), 6.1, 6.2, 7.1–7.3.

Chuyển sang Django: giữ bộ màu, logo, thanh bên, thẻ chỉ số, bảng, hộp thoại, hai biểu đồ Dashboard.
Bỏ JavaScript dựng bảng từ cấu hình, dữ liệu trong `localStorage`, ô chọn vai trò. Mỗi trang thành mẫu
Django dùng `{% for %}` trên dữ liệu thật, form POST có `{% csrf_token %}`.

| # | Bản cũ | Phải thành | Căn cứ |
| --- | --- | --- | --- |
| 1 | Nút chính màu vàng | Nút chính xanh dương `--sky`; vàng cho mục menu đang chọn | Bảng 6.1, `docs/08` mục 8.2 |
| 2 | Nhãn trạng thái một màu xanh | Ba màu xanh lá đạt, vàng cảnh báo, đỏ lỗi, thêm xám cho đã hủy | Bảng 6.1 |
| 3 | Ô chọn vai trò ở thanh trên | Menu theo vai trò đăng nhập (`nhan_vien.vai_tro`); bỏ ô chọn | Bảng 6.1 |
| 4 | Mỗi tab là một trang riêng | Gom thành màn hình NB-01, NB-02, NB-03 có thanh tab, mỗi tab vẫn giữ đường dẫn riêng | Bảng 6.2, 6.3, `docs/08` mục 8.5 |
| 5 | Giả lập chuyển đơn sang "Giao thành công" | Đơn sang **Hoàn thành**; nhãn từ `get_..._display` | Hình 3.5 |
| 6 | Giao hàng: "Chờ tạo vận đơn", "Chờ bàn giao" | Trạng thái đơn **Đã xuất kho**; cột Vận đơn trống hay có mã quyết định nút | Hình 3.5, UC13 |
| 7 | Yêu cầu: "Đã chốt" | Đúng 8 trạng thái YeuCauHuyTra | Bảng 4.36 |
| 8 | Công nợ: "Trong hạn" | Chưa đến hạn, Quá hạn, Tất toán | Hình 3.16 |
| 9 | Ghi thu: "Đã ghi nhận" | Thành công (trạng thái giao dịch) | Hình 3.15 |
| 10 | Chi phí: "Hiệu lực"; Hao hụt có nút Sửa, Hủy | Bỏ cột trạng thái; thêm cột Loại chi phí; **HAO_HUT, HANG_HONG không có nút Sửa, Hủy** | UC22 b5, ghi chú |
| 11 | Dashboard nhóm "Chờ xử lý" | Số đơn theo **9 trạng thái** DonHang; thẻ doanh thu thuần, lợi nhuận gộp, kết quả kinh doanh, dư nợ, nợ quá hạn, giá trị tồn; ghi thời điểm dữ liệu | UC24, Hình 6.10 |
| 12 | Đơn ngoại lệ thiếu cột | Lý do (3 loại), số đã thu, thời hạn xử lý còn lại, tồn khả dụng từng SKU; thẻ đếm theo lý do | UC12 b2, Hình 6.6 |
| 13 | Giao hàng thiếu nhánh | Nhập mã vận đơn thủ công (A1), cập nhật thủ công kèm lý do (A4) | UC13 |
| 14 | Yêu cầu thiếu loại Hủy | Cột Loại: Hủy, Trả, Đổi | UC10, UC14 |
| 15 | Ghi thu thiếu trường | Số tiền, phương thức, ngày thu, mã tham chiếu, chứng từ | UC19 b2 |
| 16 | Công nợ thiếu thẻ | Hạn mức, dư nợ, cam kết, hạn mức còn khả dụng | NB-03, Hình 6.8 |
| 17 | Hoàn tiền thiếu cột; chưa có Tiền chờ hoàn | Nguồn phát sinh, lý do, người lập, giao dịch thu gốc, số đã hoàn; tab Tiền chờ hoàn | UC21 b1, Bảng 6.3 |
| 18 | Nhận hàng: ô "Lỗi SX" cho cả hàng hoàn | Hàng trả: Đạt, Lỗi SX, Không chấp nhận; hàng hoàn: Đạt, Hỏng, Không chấp nhận | UC17 b2 |
| 19 | Nhập kho thiếu kết quả | Sau xác nhận hiện tồn và giá vốn bình quân mới | UC15 b6 |
| 20 | Xuất kho | Giữ cách quét đủ từng SKU mới mở nút; thêm nút **Báo thiếu hàng** khi chưa đủ | Hình 6.7 |
| 21 | Báo cáo số liệu cố định | Dữ liệu từ `BaoCaoCtrl`, chọn kỳ hoặc ngày chốt, xuất Excel, PDF; lọc theo khách hoặc danh mục thì để trống cả dòng Chi phí và dòng Kết quả kinh doanh, kèm ghi chú "chỉ tính cho toàn doanh nghiệp" | UC23, UC23.4 A3 |


## 9.3. Đối chiếu phạm vi layout 0.5 với mục 9.2

| Mục 9.2 | Kết quả ở 0.5 | Phần còn lại / lát |
| --- | --- | --- |
| 1 | Đã sửa: nút chính xanh dương; vàng cho chọn menu, nút nguy hiểm viền đỏ | Áp dụng hành động thật ở từng UC |
| 2 | Đã sửa bộ CSS đủ ok/warn/bad/off/info và bộ lọc màu theo enum | Nhãn cụ thể lấy get_*_display ở từng màn hình |
| 3 | Đã sửa: menu tập trung theo vai trò thật, thanh trên tên/vai trò thật; không bộ chọn vai trò | Không còn việc layout |
| 4 | Có CSS tabs dùng liên kết thật; không tạo màn hình/tab giả | Nối NB-01 ở 3.4/4.4/5.1, NB-02 ở 3.1–3.3/5.2/6.1, NB-03 ở 4.2–4.8 |
| 5 | Bộ lọc màu và thành phần nhãn sẵn sàng | Trạng thái đơn thật, không giả lập đổi nhãn: 3.4 |
| 6 | Không thêm nhãn ngoài enum | Giao hàng/vận đơn: 3.4 |
| 7 | Dùng nhãn enum, không tạo nhãn Đã chốt | Yêu cầu hủy/trả/đổi: 5.1–5.4 |
| 8 | Màu Chưa đến hạn/Quá hạn/Tất toán đã có | Công nợ thật: 4.3 |
| 9 | Màu THANH_CONG đã có | Ghi thu thật: 4.2 |
| 10 | Chỉ có CSS nút nguy hiểm/xác nhận chung | Chi phí và quyền sửa/hủy: 4.6 |
| 11 | Có bộ thẻ chỉ số/bảng/nhãn chung; trang tạm không có số liệu | Dashboard thật đủ trạng thái và thời điểm: 7.3 |
| 12 | Có bộ bảng/thẻ chung; không thêm dòng ngoại lệ giả | Ngoại lệ thật: 4.4 |
| 13 | Chưa thuộc layout | Nhánh giao hàng: 3.4 |
| 14 | Chưa thuộc layout | Loại yêu cầu Hủy: 5.1 |
| 15 | Có CSS form/lỗi trường chung | Đầy đủ trường ghi thu: 4.2 |
| 16 | Có bộ thẻ và màu cảnh báo chung | Tính/hiện số công nợ: 4.3 |
| 17 | Chỉ mục menu mờ Đề nghị hoàn tiền | Chứng từ và chức năng hoàn: 4.5 |
| 18 | Chưa thuộc layout | Phân loại kiểm nhận: 5.2–5.4 |
| 19 | Chưa thuộc layout | Đã có tồn/giá vốn sau nhập ở 3.1 |
| 20 | Có CSS disabled, lỗi/xác nhận chung | Quét đủ và Báo thiếu hàng: 3.3 |
| 21 | Các mục báo cáo mờ, không liên kết/số cố định | Dữ liệu/lọc/xuất báo cáo và ghi chú A3: 7.1–7.2 |

Nền tảng 9.2: không Bootstrap, không framework JS, không localStorage hay JS dựng bảng; JS 0.5 chỉ mở/đóng dialog. Nội dung thật vẫn do Ctrl trả, template hiển thị; hiện tại năm trang chủ chỉ có tên màn hình.


Sửa theo nghiệm thu lát 0.5: chữ và thứ tự menu phải theo bảng docs/08 mục 8.8, không thêm tiêu đề module. **Q3 – Cần đối soát không có mục menu riêng**; là danh sách trong **NB-03, trang Ghi nhận thu**. Lát **4.2 (UC19)** phải dành vị trí trong trang Ghi nhận thu cho danh sách này; lát **4.8** nối dữ liệu và thao tác Xác nhận/Từ chối theo Hình 3.15. Không tạo màn hình/menu Cần đối soát riêng.


Lát 1.3 đã thực hiện mục 9.1 #18–21: kiểm xóa ở Ctrl và ẩn nút theo phát sinh, không có ô chỉnh tồn, trạng thái từ TextChoices đúng nhãn, bảng biến thể có màu/kích thước/SKU sửa được/trạng thái. Form sản phẩm không có MOQ; gợi ý SKU bằng POST không ghi dữ liệu và không dùng JS dựng bảng. Tab Sản phẩm dùng layout Hình 6.9; chưa thực hiện UC26/UC27.

Lát 1.4 đã sửa mục 9.1 #22: hiện phiên bản đang hiệu lực, đã lên lịch và lịch sử; chỉ tạo phiên bản mới, không ghi đè giá đã hiệu lực. A3 được phép thay lịch cùng ngày tương lai; A2 giá tăng yêu cầu xác nhận, không bị cấm.


### Đối chiếu lát 2.1/2.2

Mục 9.1 #1–5 đã nối dữ liệu thật: lưới màu × size (cộng/tính lại trên server sau gửi UC06 theo giới hạn JS của docs/08), giỏ từng biến thể nhóm sản phẩm, không ép tối thiểu MOQ từng ô, chỉ nhãn tồn không số, bảng giá sau CK theo hạng. KH-04 hiện chỉ phần giỏ và Tạm tính tiền hàng. #6–9 (đặt hàng/thanh toán/mua chịu/CK-phí-tổng), thông tin người nhận của Hình 6.4 thuộc UC07/lát 2.3; không thêm sớm. #11–15 vẫn thuộc lát tương ứng sau này.


### Đối chiếu lát2.3/2.4 – UC07

Mục9.1 #6–9 đã nối đúng UC07: đặt rồi mới thanh toán (UC08 còn mờ), mua chịu theo hạn mức, bảng tổng có CK/phí/tổng, thiếu hạn mức đề nghị chuyển trả trước chờ khách đồng ý. Phần phải KH-04 và người nhận theo Hình6.4 đã có, không dùng số liệu viết cứng. #11–15 vẫn chờ các lát UC09/hậu mãi/tài chính tương ứng. Chỉ UC07, không làm test đồng thời TC06/TC07 của2.5.


### Lát2.6 – UC09

9.1 #11 đã sửa danh sách chỉ đơn chính khách, đúng một lọc trạng thái. #12 đã có dòng hàng/tiền/hình thức và trạng thái thanh toán/vận đơn/lịch sử/yêu cầu liên quan/hạn giữ và nút theo trạng thái. Nút UC08/UC10 vẫn mờ ghi lát4.1/5.1; #13–15 còn thuộc cổng giả lập/yêu cầu/công nợ sau. Bố cục nguồn Hình6.5 đã mở đối chiếu.

### Kho3.1–3.3

9.2 #4: NB-02 dùng tab chung với màn hình đã có; tab chưa làm mờ, không link. #19 đã hiển thị tồn/giá vốn sau nhập ở3.1. #20: một ô quét SKU + số lượng, cộng dồn trên server để mở nút khi đủ nguyên đơn; có Báo thiếu hàng chuyển ngoại lệ, không trừ một phần. Không JavaScript dựng bảng/tính nghiệp vụ hay localStorage; dữ liệu thật, CSRF ở tất cả POST. Nhận hàng trả/hoàn5.2, Kiểm kê6.1 và Giao hàng3.4 vẫn chờ.
