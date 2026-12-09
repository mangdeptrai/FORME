# PLAN

Bảng lát cắt. Mỗi lát đủ nhỏ để giao cho agent trong một lượt, và **kiểm được bằng thứ khác với
chính agent vừa viết**.

Quy tắc:

- Làm lần lượt theo bảng "Thứ tự làm". Mỗi lát làm **cả nghiệp vụ lẫn giao diện**, nối giao diện vào
  lớp điều khiển thật, không dùng dữ liệu tạm.
- Xong một lát, kiểm bằng cột Bằng chứng; người dùng nói lát đạt mới commit trực tiếp trên `main` cục bộ
  (`NOTES.md` mục Git). Không gộp hai lát; không tạo nhánh theo lát.
- Cột **Chờ**: các lát hoặc câu hỏi `docs/07` phải xong trước khi bắt đầu.
- Cột **TC**: mã tình huống kiểm thử ở phụ lục RPN3 (Bảng PL.1). Lát có TC thì bằng chứng bắt buộc gồm
  kết quả mong đợi chép từ RPN3, kết quả thực tế, và test tự động trong `tinh_huong/`
  chạy bằng `python manage.py test tinh_huong`.

Trạng thái: `[ ]` chưa làm, `[~]` đang làm, `[x]` đã được nghiệm thu và commit trên `main`.

## Thứ tự làm

| # | Lát | Lưu ý |
| --- | --- | --- |
| 1 | 0.1 |  |
| 2 | 0.2 | lát rủi ro nhất |
| 3 | 0.3 |  |
| 4 | 0.4 |  |
| 5 | 0.5 |  |
| 6 | 0.6 |  |
| 7 | 1.3 |  |
| 8 | 1.4 |  |
| 9 | 1.5 |  |
| 10 | 1.1 |  |
| 11 | 1.2 | chốt Q8 trước |
| 12 | 2.1 | chốt Q7 trước |
| 13 | 2.2 |  |
| 14 | 2.3 | chốt Q1 trước |
| 15 | 2.4 | lát khó nhất của bán hàng |
| 16 | 2.5 |  |
| 17 | 2.6 |  |
| 18 | 3.1 |  |
| 19 | 3.2 |  |
| 20 | 3.3 |  |
| 21 | 3.4 |  |
| 22 | 3.5 | kiểm chứng ví dụ xuyên suốt |
| 23 | 4.1 |  |
| 24 | 4.2 |  |
| 25 | 4.3 |  |
| 26 | 4.4 | chốt Q2 trước |
| 27 | 4.5 |  |
| 28 | 4.6 |  |
| 29 | 4.7 |  |
| 30 | 4.8 | chốt Q3 trước |
| 31 | 5.1 |  |
| 32 | 5.2 |  |
| 33 | 5.3 |  |
| 34 | 5.4 |  |
| 35 | 6.1 |  |
| 36 | 6.2 |  |
| 37 | 7.1 |  |
| 38 | 7.2 |  |
| 39 | 7.3 |  |
| 40 | 8.1 |  |
| 41 | 8.2 |  |
| 42 | 8.3 |  |
| 43 | 8.4 |  |
| 44 | 8.5 |  |

## Mốc 0: Nền móng

| | Lát | UC | TC | Chờ | Bằng chứng |
| --- | --- | --- | --- | --- | --- |
| `[x]` | **0.1** Khung dự án Django theo cấu trúc `docs/01`: `.venv`, `requirements.txt` ghi phiên bản, dự án `forme`, các ứng dụng theo module, `settings.py` đọc biến môi trường, kết nối PostgreSQL; chép logo và CSS của Người 5 vào `static/` làm tạm; trang chủ trống không dùng session/đăng nhập; chưa khai báo `AUTH_USER_MODEL`, không migrate | – | – | Q9 (đã chốt) | `python manage.py check` không lỗi; SQL xác nhận CSDL chưa có bất kỳ bảng nào; `python manage.py runserver` và ảnh chụp trang chủ trống; `python manage.py dbshell` vào được `Webbansiquanao` |
| `[x]` | **0.2** Đủ 31 model, enum `TextChoices` có nhãn theo `docs/08` mục 8.6, ràng buộc chương 5, gồm cột `NguoiDung.phai_doi_mat_khau` theo Q8; khai báo `AUTH_USER_MODEL = "m1_tai_khoan.NguoiDung"`; migration đầu tiên | – | – | 0.1, Q8, Q9 (đã chốt) | Trước khi làm: CSDL có bất kỳ bảng nào thì dừng báo người dùng; đủ model rồi mới chạy `python manage.py migrate` lần đầu; `python manage.py makemigrations --check --dry-run` báo không còn thay đổi; truy vấn `information_schema` đếm đúng 31 bảng nghiệp vụ (không tính bảng `django_*`, `auth_*`); `\d+` 5 bảng bất kỳ đối chiếu tay với RPN3 mục 5.4; chèn thử 3 dòng vi phạm ràng buộc ở `docs/02` mục 2.4 và dán lỗi trả về |
| `[x]` | **0.3** Dữ liệu mẫu bằng lệnh quản trị `nap_du_lieu_mau` theo `docs/02` mục 2.7, chạy lại nhiều lần không nhân đôi | – | – | 0.2 | SQL tính dư nợ Cửa hàng B = 6.000.000, cam kết = 2.500.000 theo công thức Bảng 5.14; chạy lệnh hai lần, số dòng không đổi |
| `[x]` | **0.4** Đăng nhập UC02 đủ A1, A2; phân quyền theo vai trò; trang chủ theo vai trò (`docs/03` mục 3.8). Năm trang chủ là trang tạm chỉ tên màn hình và nút đăng xuất, có phân quyền; thay KH-02 ở 2.1, NB-01 ở 4.4, NB-02 ở 3.3, NB-03 ở 4.3, NB-05 ở 7.3. Trang đăng nhập đơn giản dùng `forme.css`, hoàn thiện ở 0.6 | UC02 | – | 0.3 | Đăng nhập bằng tên, email, số điện thoại đều được; sai 5 lần bị khóa 15 phút; khách vào `/noi-bo/...` bị chặn; test tự động cho cả ba điều |
| `[x]` | **0.5** `forme.css` chính thức và layout nội bộ `templates/trangquantri/layout.html`: thanh bên theo vai trò, thanh trên cố định, nhãn trạng thái, bảng, thẻ chỉ số, hộp thoại theo `docs/08` | – | – | 0.4 | Ảnh chụp layout với 5 vai trò, mỗi vai trò chỉ thấy menu của mình |
| `[x]` | **0.6** Layout cổng khách hàng `templates/congkhachhang/layout.html` và hoàn thiện KH-01 Đăng nhập theo Hình 6.1 | UC02 | – | 0.5 | Ảnh chụp KH-01 cạnh Hình 6.1; lỗi chung "thông tin không đúng" kèm số lần thử còn lại |

Lát 0.2 là lát rủi ro nhất cả dự án: sai lược đồ ở đây thì mọi lát sau phải sửa theo.

## Mốc 1: Dữ liệu nền (M1, M2)

| | Lát | UC | TC | Chờ | Bằng chứng |
| --- | --- | --- | --- | --- | --- |
| `[x]` | **1.3** Danh mục, sản phẩm, biến thể | UC25 | – | 0.4, 0.5 | Biến thể mới có `ton_kho` bằng 0; trùng tổ hợp màu–kích thước bị chặn; sản phẩm đã có đơn chỉ cho Ngừng bán (A2), không có nút xóa |
| `[x]` | **1.4** MOQ và bậc giá sỉ theo phiên bản có ngày hiệu lực | UC26 | – | 1.3 | Nhập 50–199 rồi 100–299 bị chặn chồng lấn; bậc đầu khác MOQ bị chặn; phiên bản ngày tương lai chưa áp dụng hôm nay |
| `[x]` | **1.5** Chính sách hạng theo phiên bản; điều chỉnh hạng thủ công | UC27 | – | 1.3 | Tạo phiên bản mới có ngày hiệu lực; điều chỉnh thủ công bắt buộc lý do, ghi `lich_su_hang` (A2) |
| `[x]` | **1.1** Đăng ký và đổi mật khẩu | UC01, UC03 | – | 0.6 | Đăng ký đủ trường UC01 b1, ra hạng Đồng; trùng email gợi ý đăng nhập (A2); đổi mật khẩu hủy phiên ở trình duyệt khác |
| `[x]` | **1.2** Quản lý người dùng và phân quyền | UC28 | – | 0.5, Q8 | Nhân viên mới bị bắt đổi mật khẩu lần đầu; tự khóa mình hoặc gỡ QTV cuối cùng bị từ chối (A2); không có nút xóa |

Làm theo thứ tự **1.3 → 1.4 → 1.5 → 1.1 → 1.2**: dữ liệu sản phẩm, bảng giá, hạng cần cho Mốc 2, 3.

## Mốc 2: Bán hàng (M3)

Chặn bởi **Q7** (lát 2.1) và **Q1** (lát 2.3) ở `docs/07`.

| | Lát | UC | TC | Chờ | Bằng chứng |
| --- | --- | --- | --- | --- | --- |
| `[~]` | **2.1** Danh sách và chi tiết sản phẩm | UC04, UC05 | – | 1.4, 1.5, 0.6, Q7 | Thẻ có MOQ và giá bậc thấp nhất; chi tiết hiện giá sau chiết khấu theo hạng; **lưới màu × kích thước** hiện "còn hàng / sắp hết / hết hàng", không hiện số tồn |
| `[~]` | **2.2** Giỏ hàng theo từng biến thể | UC06 | – | 2.1 | Giỏ lưu từng SKU, nhóm theo sản phẩm, báo MOQ (A2); sửa được số lượng; `ton_da_giu` **không đổi** khi thêm giỏ |
| `[~]` | **2.3** Đặt hàng bước 1–5: form, đơn nháp, gộp dòng, MOQ, giá bậc, bảng tổng hợp | UC07 | TC01, TC02, TC03 | 2.2, Q1 | Ba TC đạt; khách hạng Đồng không thấy "Mua chịu" |
| `[~]` | **2.4** Đặt hàng bước 6–10: giao dịch, kiểm hạn mức, khóa tồn, tạo đơn, giữ hàng | UC07 | TC04, TC05, TC08 | 2.3, Q4 | TC04 ra đúng 10.820.000 / 19.320.000 / còn 680.000; SQL xác nhận `ton_da_giu` tăng 50 mỗi SKU; đơn mới ở Chờ thanh toán hoặc Sẵn sàng xuất kho |
| `[~]` | **2.5** Đặt hàng đồng thời | UC07 | TC06, TC07 | 2.4 | **Test tự động chạy hai luồng song song**; chỉ một đơn được tạo; tồn khả dụng không âm |
| `[~]` | **2.6** Theo dõi đơn hàng | UC09 | TC27 | 2.4 | Chỉ thấy đơn của mình; mở mã đơn của khách khác bị từ chối và có dòng log; chi tiết đủ mục UC09 b3 |

## Mốc 3: Kho và giao hàng (M4)

| | Lát | UC | TC | Chờ | Bằng chứng |
| --- | --- | --- | --- | --- | --- |
| `[ ]` | **3.1** Nhập kho thành phẩm, giá vốn bình quân | UC15 | – | 1.3, 0.5 | Tính tay theo BR10 cho 2 lần nhập liên tiếp, so với `gia_von_binh_quan` trong CSDL |
| `[ ]` | **3.2** Tra cứu tồn kho | UC29 | – | 3.1 | Ba số tồn đúng; NV kho thấy giá vốn, NV bán hàng không thấy (kiểm cả ở lớp điều khiển, không chỉ ẩn cột) |
| `[ ]` | **3.3** Xuất kho theo đơn | UC16 | TC16, TC17 | 2.4, 3.1, Q5 | Thiếu một SKU: không trừ tồn SKU nào, đơn vào ngoại lệ; bấm xác nhận hai lần không trừ lần hai |
| `[ ]` | **3.4** Vận chuyển giả lập; tạo vận đơn, bàn giao, ghi nhận giao thành công | UC13 | TC18 | 3.3 | Một bút toán BAN_HANG duy nhất; khoản phải thu đến hạn đúng `so_ngay_no` của đơn; trang giả lập vận chuyển có đủ nút ở `docs/06` mục 6.3 |
| `[ ]` | **3.5** Kiểm chứng ví dụ xuyên suốt đến bước ghi nhận | – | – | 3.4 | Chạy bước 1–9 kịch bản `docs/03` mục 3.9; SQL đọc `but_toan_ghi_nhan` ra đúng 11.000.000 / 330.000 / 7.000.000 |

Lát 3.5 là mốc kiểm chứng quan trọng nhất sau 0.2. Chụp ảnh đưa vào báo cáo.

## Mốc 4: Tài chính và đơn ngoại lệ (M5, UC12)

Chặn bởi **Q2** (lát 4.4) và **Q3** (lát 4.8) ở `docs/07`.

| | Lát | UC | TC | Chờ | Bằng chứng |
| --- | --- | --- | --- | --- | --- |
| `[ ]` | **4.1** Cổng giả lập; thanh toán đơn trả trước | UC08 | TC09, TC10 | 2.4 | Gửi kết quả hai lần chỉ một khoản thu; chuyển 6/10 triệu ra Thu một phần, còn 4 triệu, chưa xuất được; trang giả lập cổng có đủ nút ở `docs/06` mục 6.2 |
| `[ ]` | **4.2** Ghi nhận thanh toán thủ công | UC19 | TC14 | 3.4 | Ghi 2 triệu vào khoản còn 1 triệu bị chặn; trùng mã tham chiếu hiện giao dịch đã ghi (A1); form có ngày thu và chứng từ |
| `[ ]` | **4.3** Công nợ cá nhân và công nợ khách hàng | UC11, UC20 | – | 3.4, 4.1, 4.2 | Hạn mức còn khả dụng của B khớp TC04; khách Đồng hiện "Không có khoản phải trả" (UC11 A1); NB-03 có đủ thẻ hạn mức, dư nợ, cam kết, còn khả dụng |
| `[~]` | **4.4** Tác vụ hết hạn giữ hàng, tự hủy 72 giờ; xử lý đơn ngoại lệ | UC12 | TC12, TC13, TC33 | 2.4, 4.1, 4.2, Q2, Q6 | Đặt biến môi trường rút ngắn thời hạn (`docs/05` mục 5.5); đơn hết hạn vào ngoại lệ; giữ lại tạo **bản ghi mới**; giữ lại lần hai bị chặn (A3); tiền về sau hủy vào Tiền chờ hoàn |
| `[ ]` | **4.5** Duyệt và thực hiện hoàn tiền; danh sách Tiền chờ hoàn | UC21 | TC11, TC15, TC30 | 4.1, 4.4 | Người lập tự duyệt bị chặn; không nhận kết quả thì không cho hoàn lại; TC30 đúng từng con số |
| `[ ]` | **4.6** Quản lý chi phí | UC22 | – | 0.4, 0.5 | Chi phí ngày tương lai bị chặn; HAO_HUT, HANG_HONG **không có nút sửa, hủy** |
| `[ ]` | **4.7** Tác vụ chuyển nợ quá hạn và xét hạng hằng tháng | UC20, UC27 b5 | – | 3.4, 4.4 | Khoản phải thu qua hạn còn số dư chuyển Quá hạn; xét hạng ghi `lich_su_hang` đúng BR04 (test với ngày giả lập) |
| `[ ]` | **4.8** Xử lý giao dịch Cần đối soát | Hình 3.15 | – | 4.1, Q3 | Giao dịch sai chữ ký về Cần đối soát; Kế toán xác nhận hợp lệ hoặc từ chối đúng Hình 3.15 |

`TacVuDinhKy` là một lệnh quản trị duy nhất (`docs/06` mục 6.4); lát 4.1, 4.4, 4.5, 4.7 lần lượt thêm việc vào đó.

## Mốc 5: Hậu bán hàng (M6)

| | Lát | UC | TC | Chờ | Bằng chứng |
| --- | --- | --- | --- | --- | --- |
| `[~]` | **5.1** Gửi và duyệt yêu cầu hủy trước xuất | UC10, UC14 | TC11 | 2.6, 4.5 | Hủy chỉ hiện khi chưa bàn giao; hủy đơn đã thu tạo đề nghị, yêu cầu ở Chờ hoàn tiền |
| `[~]` | **5.2** Hủy sau xuất chưa bàn giao; giao thất bại hoàn hàng | UC14 b4, UC13 A3, UC17 | – | 3.4, 5.1 | Phiếu `HOAN_NHAP` gắn phiếu xuất gốc; nhập lại theo giá vốn đã xuất; đơn chỉ hủy sau khi kho xử lý đủ |
| `[~]` | **5.3** Trả hàng, nhận nhiều đợt, chốt một lần | UC10, UC14 b5, UC17 | TC22, TC23, TC26, TC31 | 5.2 | TC22 đúng 1.067.000 / 700.000; TC23 giảm nợ 2 triệu, đề nghị 3 triệu; đợt đầu chưa có TRA_HANG |
| `[~]` | **5.4** Đổi hàng | UC14 b6, A3, A4, UC17 | TC24, TC25, TC32 | 5.3 | Đúng các con số Bảng 5.12 |

## Mốc 6: Kiểm kê (UC18)

| | Lát | UC | TC | Chờ | Bằng chứng |
| --- | --- | --- | --- | --- | --- |
| `[ ]` | **6.1** Lập phiếu, đếm, chốt, duyệt | UC18 | TC20, TC21, TC34 | 3.3 | Duyệt cộng chênh lệch vào tồn hiện tại; duyệt lần hai bị chặn; người lập tự duyệt bị chặn; xuất trong lượt đếm phải chờ |
| `[ ]` | **6.2** Kiểm kê giảm ảnh hưởng hàng đã giữ | UC18 A3 | TC19 | 6.1, 4.4 | Phân bổ bị giải phóng, đơn vào ngoại lệ, cùng một giao dịch |

## Mốc 7: Báo cáo (M7)

| | Lát | UC | TC | Chờ | Bằng chứng |
| --- | --- | --- | --- | --- | --- |
| `[ ]` | **7.1** Báo cáo doanh thu, công nợ, tồn kho | UC23.1–23.3 | TC28 | 3.5, 4.3, 5.3 | **Tính bằng SQL viết tay** rồi so với màn hình; báo cáo tồn quá khứ dùng giá vốn tại ngày chốt |
| `[ ]` | **7.2** Báo cáo kết quả kinh doanh, xuất Excel, PDF | UC23.4 | – | 7.1, 4.6, 6.1 | Ví dụ xuyên suốt ra doanh thu thuần 10.670.000, lợi nhuận gộp 3.670.000; lọc theo khách hoặc danh mục thì để trống cả dòng Chi phí và dòng Kết quả kinh doanh, kèm ghi chú "chỉ tính cho toàn doanh nghiệp" (A3) |
| `[ ]` | **7.3** Dashboard | UC24 | TC29 | 7.2 | Thẻ cùng kỳ khớp báo cáo UC23; số đơn theo đủ 9 trạng thái DonHang |

## Mốc 8: Hoàn thiện và nghiệm thu

| | Lát | UC | TC | Chờ | Bằng chứng |
| --- | --- | --- | --- | --- | --- |
| `[ ]` | **8.1** Chạy lại đủ 34 TC | – | – | – | `python manage.py test` toàn bộ, mọi test trong `tinh_huong/` xanh; bảng TC01–TC34 Đạt/Không đạt |
| `[ ]` | **8.2** Rà bảng đối chiếu | – | – | – | Mở lần lượt 29 UC theo `docs/03`, không đường dẫn nào sai |
| `[ ]` | **8.3** Chốt file sai lệch | – | – | – | `docs/07` mục 7.1 không còn câu hỏi treo; nhóm đã cập nhật báo cáo nộp thầy |
| `[ ]` | **8.4** Rà bảo mật | – | – | – | Tick đủ mục Bảo mật trong `NOTES.md` |
| `[ ]` | **8.5** Demo ví dụ xuyên suốt | – | – | – | Quay màn hình 10 bước ở `docs/03` mục 3.9 |

## Lát đang làm

| Lát đang làm | Nhánh | Lát gần nhất đã nghiệm thu và commit |
| --- | --- | --- |
| Người 2: 2.1–2.6, 4.4, 5.1, 5.3, 5.4, phần UC14 của 5.2 – đã code, chờ chạy test và nghiệm thu (BAN-GIAO-NGUOI-2.md) | `main` | 1.2 |
