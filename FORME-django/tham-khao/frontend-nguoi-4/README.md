# ALTAVAL Wholesale – Frontend Flask

Website bán sỉ quần áo: khách hàng xem sản phẩm / bảng giá sỉ / đặt hàng, quản trị viên quản lý người dùng, sản phẩm, bảng giá sỉ và chính sách hạng.

## Chạy trên Windows
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Mở `http://127.0.0.1:5000`.

## Đăng nhập
- **Quản trị viên:** nhập tên đăng nhập `admin` (hoặc `NV001`, hoặc email `minhanh@bansi.vn`, hoặc bất kỳ email dạng `admin@...`), mật khẩu bất kỳ.
- **Khách hàng:** nhập email/SĐT bất kỳ, ví dụ `anphat@gmail.com`, hoặc đăng ký tài khoản mới.
- Tài khoản bị khóa sẽ không đăng nhập được. Các trang `/noi-bo/...` chỉ dành cho quản trị viên.

## Chức năng quản trị
- **Người dùng:** thêm, sửa, khóa / mở khóa, xóa (luôn giữ lại ít nhất 1 quản trị viên hoạt động).
- **Sản phẩm:** thêm, sửa, xóa.
- **Bảng giá sỉ:** sửa MOQ và các bậc giá của từng sản phẩm (thêm / bớt bậc). Giá trong giỏ hàng được tính theo bậc số lượng này.
- **Chính sách hạng:** sửa chiết khấu, hạn mức công nợ, thời hạn nợ, doanh số xét hạng.

## Giao diện
- Phông chữ Inter (fallback: Segoe UI / Roboto / Arial).
- Bảng màu: xanh đậm `#0D2B57`, xanh nhạt `#DCEBFA`, vàng `#D6AE45`; toàn bộ khai báo ở `:root` trong `static/style.css`.

## Lưu ý
Dữ liệu lưu trong bộ nhớ và trở về dữ liệu mẫu khi khởi động lại ứng dụng. Mật khẩu chưa được kiểm tra / lưu trữ; xác thực, phân quyền và nghiệp vụ thực tế thuộc phần Backend.
