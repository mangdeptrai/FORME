# Bàn giao phần Người 1 – FORME (bản Django)

Website quản lý bán sỉ quần áo theo RPN3 (PTHTTTQL, D24 – Nhóm 03).
Người 1: **nền móng, dữ liệu nền** (module M1 Tài khoản, M2 Sản phẩm – giá sỉ – hạng). Phần **báo cáo** (UC23, UC24) chưa làm.

Thư mục này là mã nguồn tại thẻ git `moc-1` (ngày 06/12/2026): đã xong Mốc 0 và Mốc 1 trong `PLAN.md`, 87 test tự động qua.

## 1. Đã làm

| Lát | Nội dung | UC / căn cứ RPN3 |
| --- | --- | --- |
| 0.1 | Khung dự án Django, thư mục theo biểu đồ thành phần | Hình 4.3 |
| 0.2 | Đủ **31 bảng** đúng tên cột chương 5, ràng buộc CHECK/UNIQUE có điều kiện/EXCLUDE (bậc giá không chồng lấn) | Chương 5, Bảng 5.11 |
| 0.3 | Lệnh `nap_du_lieu_mau`: dữ liệu theo ví dụ xuyên suốt (Cửa hàng B hạng Bạc: dư nợ 6 tr, cam kết 2,5 tr, còn khả dụng 11,5 tr) | Mục 1.1.5, Hình 6.4, 6.8 |
| 0.4 | Đăng nhập, khóa 15 phút sau 5 lần sai, phân quyền theo vai trò | UC02, Hình 3.1 |
| 0.5 | Giao diện nội bộ: thanh trên, menu theo vai trò đúng chữ hình | Hình 6.6–6.10, Bảng 6.1 |
| 0.6 | Giao diện cổng khách hàng, KH-01 | Hình 6.1 |
| 1.1 | Đăng ký khách sỉ, đổi mật khẩu | UC01, UC03 |
| 1.2 | Quản lý người dùng, phân quyền, nhân viên mới phải đổi mật khẩu lần đầu | UC28 |
| 1.3 | Danh mục, sản phẩm, biến thể (SKU gợi ý, chặn xóa khi đã phát sinh) | UC25 |
| 1.4 | MOQ và bậc giá theo phiên bản có ngày hiệu lực | UC26, BR01–BR03 |
| 1.5 | Chính sách hạng theo phiên bản, điều chỉnh hạng thủ công có lý do | UC27, NB-04 Hình 6.9 |

Đối chiếu UC → đường dẫn → lớp biên → lớp điều khiển → phương thức: `docs/03-doi-chieu-usecase.md`.
Các chỗ RPN3 không ghi rõ và cách nhóm đã chốt: `docs/07-sai-lech-va-bo-sung.md` mục 7.6.

## 2. Cách tổ chức code (giữ Biên – Điều khiển – Thực thể của RPN3)

- `Form*` (lớp biên) = view Django trong `views.py`: chỉ nhận form, gọi lớp điều khiển, trả template.
- `*Ctrl` (lớp điều khiển) trong `dieu_khien.py`: toàn bộ nghiệp vụ, giao dịch, khóa dòng, kiểm BR.
  Tên phương thức giữ camelCase đúng biểu đồ tuần tự, ví dụ `XacThucCtrl.dangNhap`.
- Model (thực thể): tên bảng, tên cột đúng chương 5.
- Ứng dụng theo module: `m1_tai_khoan`, `m2_san_pham_gia_si`, … `m7_bao_cao`; `apigateway` cho phân quyền, menu.
- Test nghiệm thu trong `tinh_huong/`.

## 3. Chạy trên máy khác

Cần: Python 3.12, PostgreSQL 16 (không dùng SQLite).

1. Tạo tài khoản và CSDL PostgreSQL (thay `<mật khẩu>`):
   ```
   psql -U postgres -c "CREATE USER bansi WITH PASSWORD '<mật khẩu>' CREATEDB;"
   psql -U postgres -c "CREATE DATABASE \"Webbansiquanao\" OWNER bansi ENCODING 'UTF8';"
   ```
2. Đặt biến môi trường (danh sách trong `.env.mau`; mật khẩu không ghi trong file nào của dự án). PowerShell:
   ```
   setx DB_NAME Webbansiquanao
   setx DB_USER bansi
   setx DB_PASSWORD <mật khẩu>
   setx DB_HOST localhost
   setx DB_PORT 5432
   setx DJANGO_DEBUG 1
   setx DJANGO_SECRET_KEY <chuỗi ngẫu nhiên dài>
   setx KHOA_KY_CONG_THANH_TOAN <chuỗi ngẫu nhiên>
   setx KHOA_KY_VAN_CHUYEN <chuỗi ngẫu nhiên>
   setx MAT_KHAU_DEMO <mật khẩu demo>
   ```
   Mở terminal mới sau khi `setx`.
3. Trong thư mục dự án:
   ```
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe manage.py migrate
   .\.venv\Scripts\python.exe manage.py nap_du_lieu_mau
   .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
   ```
4. Mở http://127.0.0.1:8000/dang-nhap. Tài khoản mẫu, mật khẩu = `MAT_KHAU_DEMO`:

   | Tên đăng nhập | Vai trò |
   | --- | --- |
   | `qtv` | Quản trị viên |
   | `banhang` | NV bán hàng |
   | `kho` | NV kho |
   | `ketoan_mai`, `ketoan_ha` | Kế toán |
   | `cuahangb` | Khách hàng (Cửa hàng B, hạng Bạc) |

5. Chạy test: `.\.venv\Scripts\python.exe manage.py test tinh_huong` (khoảng 5 phút, cần quyền CREATEDB).
6. Làm mới dữ liệu demo: `manage.py flush --no-input` rồi `manage.py nap_du_lieu_mau`.

## 4. Thử nhanh phần Người 1

- `qtv` → Danh mục, sản phẩm: thêm biến thể trùng màu–size bị chặn; Áo thun A đã có đơn chỉ cho Ngừng bán (UC25 A1, A2).
- `qtv` → MOQ và bậc giá: Áo thun A 50–99: 120.000, 100–299: 110.000, từ 300: 100.000; nhập 50–199 rồi 100–299 bị chặn.
- `qtv` → Chính sách hạng: ba hạng đúng Hình 6.9; điều chỉnh hạng thủ công bắt buộc lý do.
- `qtv` → Người dùng: thêm nhân viên nhận mật khẩu tạm, lần đăng nhập đầu bị bắt đổi.
- Đăng nhập sai 5 lần → khóa tạm 15 phút; lần thử sau báo "liên hệ quản trị viên" (UC02 A1, A2).
- `/dang-ky`: đăng ký khách mới ra hạng Đồng; email trùng gợi ý đăng nhập (UC01 A2).

## 5. Chưa thuộc thư mục này

- Phần báo cáo của Người 1 (UC23 báo cáo, UC24 Dashboard – lát 7.1–7.3): làm sau khi có dữ liệu bán hàng, kho, tài chính.
- Phần các bạn khác (bán hàng, kho, tài chính, hậu bán hàng, kiểm kê – Mốc 2 đến 6) đang làm tiếp trên cùng dự án.
