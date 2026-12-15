# BRIEF

## Làm cái gì

Website quản lý bán sỉ quần áo cho một doanh nghiệp may mặc có xưởng riêng, bán cho cửa hàng
và cá nhân kinh doanh. Hiện thực đúng bản thiết kế RPN3 (`tai-lieu-goc/RPN3-dac-ta-day-du.md`).

Phạm vi theo RPN3: từ nhập thành phẩm vào kho đến bán hàng, giữ hàng, xuất kho nguyên đơn,
giao hàng, thu tiền, công nợ, hủy/trả/đổi, hoàn tiền và báo cáo. Không gồm quy trình sản xuất.

## Cho ai dùng

Năm tác nhân con người (RPN3 Bảng 1.3): Khách hàng, NV bán hàng, NV kho, Kế toán, Quản trị viên.
Hai hệ thống ngoài: Cổng thanh toán, Đơn vị vận chuyển.

## Thành công nghĩa là gì

Giảng viên cầm RPN3, chỉ vào bất kỳ Use Case, quy tắc BR, biểu đồ trạng thái hay tình huống
kiểm thử nào, và website làm **đúng như tài liệu viết**: đúng màn hình, đúng thứ tự bước,
đúng nhánh phụ, đúng con số.

Thước đo cụ thể, theo thứ tự ưu tiên:

1. **34 tình huống TC01–TC34** ở phụ lục RPN3 cho kết quả đúng như cột "Kết quả mong đợi".
2. **Ví dụ xuyên suốt** (RPN3 mục 1.1.5) tái hiện được trên web với đúng từng con số:
   tổng thanh toán 10.820.000 đ, nghĩa vụ sau đặt 19.320.000 đ, doanh thu thuần 10.670.000 đ,
   lợi nhuận gộp 3.670.000 đ.
3. Đủ 29 Use Case, mỗi Use Case đủ luồng chính và mọi nhánh phụ.
4. Năm biểu đồ trạng thái không có bước chuyển nào ngoài biểu đồ.
5. Giao diện theo quy ước RPN3 Bảng 6.1, 10 phác thảo ở chương 6 và hệ thống giao diện chung ở `docs/08`.

Giao diện đứng cuối. Không đánh đổi mục 1–4 để lấy mục 5.

## Không làm

Mọi thứ RPN3 không có. Cụ thể không làm: OTP, đăng nhập mạng xã hội, đánh giá sản phẩm,
mã khuyến mãi, chat hỗ trợ, thông báo đẩy, email, ứng dụng di động, đa ngôn ngữ,
quy trình sản xuất, hóa đơn điện tử. Hai mục cuối RPN3 ghi là hướng mở rộng, không thuộc phạm vi.

## Mức sản phẩm

**Dùng được, chưa phải sẵn sàng phát hành.** Chạy trên máy cá nhân và máy chấm bài,
dữ liệu giả, tiền giả. Không đưa lên Internet công khai, không nhập dữ liệu thật của ai.

Hai hệ thống ngoài là mô-đun giả lập nằm sau adapter. RPN3 phần Kết luận ghi rõ tích hợp
thật là bước tiếp theo, chưa thuộc phạm vi hiện tại.

## Ràng buộc

| Ràng buộc | Nội dung |
| --- | --- |
| Công nghệ | Python 3.12, Django 5.2, PostgreSQL 16; giao diện mẫu Django theo `docs/08` (gốc từ bản Người 5), không Bootstrap |
| Căn cứ chọn | RPN3 Bảng 4.38 chỉ **gợi ý** framework back-end (kèm dấu "…") và ghi CSDL "MySQL hoặc PostgreSQL". Nhóm quen Python; PostgreSQL hỗ trợ thẳng các ràng buộc duy nhất có điều kiện ở chương 5 |
| Tên gọi | Giữ nguyên 100% tên trong RPN3 |
| CSDL | 31 bảng theo chương 5. Không thêm bảng |
| Người làm | Một thành viên cùng agent làm toàn bộ; cả nhóm 5 người phải đọc hiểu được code khi bị hỏi |

## Đọc tiếp

`PLAN.md` để biết đang ở lát nào. `NOTES.md` cho các quyết định đã chốt.
`AGENTS.md` cho quy tắc làm việc với agent, `PROMPT-CODEX.md` cho các câu lệnh dùng với Codex.
