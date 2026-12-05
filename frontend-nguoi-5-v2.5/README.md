# FORME – Frontend Người 5 V2.2

Bản frontend quản lý nội bộ, chạy độc lập HTML/CSS/JS. Giữ ba màu #63A7EA, #0C1B48, #F2EA1E. Không dựa vào phân công cũ trong báo cáo.

## Chạy
Mở index.html hoặc chạy `python -m http.server 8000` trong thư mục này. Truy cập http://localhost:8000. Đổi vai trò ở header để xem các menu. Dữ liệu và lịch sử demo được lưu tại localStorage, lựa chọn vai trò dùng sessionStorage.

## Cấu trúc
- `index.html`: trang vào.
- `pages/`: 18 đường dẫn HTML riêng cho các màn hình; dùng chung layout và bộ dựng UI.
- `assets/js/modules/`: cấu hình riêng 6 nhóm chức năng.
- `assets/js/config.js`: tiện ích, route và tên file.
- `assets/js/workflows.js`: hướng dẫn nghiệp vụ, thống kê, lịch sử demo, kiểm tra SKU mẫu.
- `assets/js/app.js`: UI, modal, bộ lọc, thao tác và lưu dữ liệu demo.
- `assets/css/style.css`: design system, bố cục responsive.
- `docs/doi-chieu-tich-hop.md`: ánh xạ route và Form* theo tài liệu nhóm.

## Giới hạn
Bản này chưa phải Thymeleaf hoặc Spring Boot. Các nghiệp vụ demo chỉ thay đổi dữ liệu mẫu; chưa thực hiện đầy đủ BR/TC, chưa có giao dịch, xác thực/phân quyền server hay cơ sở dữ liệu. Lịch sử demo không phải audit bảo mật. Báo cáo có số liệu minh họa, không phải truy vấn SQL theo kỳ. Không dùng cho dữ liệu thật. Khi tích hợp, cần dùng model attributes, CSRF, route và POST form của Spring MVC; không tự tạo lại logic nghiệp vụ ở frontend. Không ghi đè code nhóm.

## GitHub
Giải nén rồi đặt thư mục này vào repo nhóm. Tạo branch riêng: `git switch -c frontend-nguoi-5-v2`, `git add frontend-nguoi-5-v2/`, `git commit -m "Frontend nguoi 5 V2"`, `git push -u origin frontend-nguoi-5-v2`.

## V2.2
Dọn ghi chú kỹ thuật khỏi giao diện, giữ nguyên dữ liệu và các giới hạn mô phỏng. Không thay đổi khóa lưu trữ trình duyệt. Phần chọn vai trò và đăng xuất chỉ mô phỏng, không phải xác thực máy chủ. Trang giả lập vận chuyển vẫn ghi rõ là mô phỏng.


## Cập nhật V2.5
- Sử dụng ZIP người dùng gửi làm mã nguồn gốc.
- Logo SVG nền trong suốt, đồng nhất tất cả màn hình.
- Hai biểu đồ Dashboard hỗ trợ rê chuột, chạm, bàn phím và hiển thị tooltip.
- Chuỗi số liệu biểu đồ vẫn là dữ liệu mẫu cố định, chưa kết nối Backend.
