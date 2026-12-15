# Câu lệnh cho Codex

Dùng lần lượt từ trên xuống. Codex tự đọc `AGENTS.md`; các câu lệnh dưới chỉ nói việc cần làm.

Mở terminal (PowerShell) ở thư mục dự án, chạy `codex`, rồi dán từng khối vào ô nhập.

---

## Câu lệnh 1 – Cài môi trường (một lần)

```
Bước này tôi CHO PHÉP bạn cài phần mềm trên máy Windows của tôi để chuẩn bị môi trường cho dự án
Django + PostgreSQL. Chỉ cài từ nguồn chính thức (winget hoặc trang chủ của nhà phát triển). Mỗi lệnh cài,
gỡ, hoặc sửa biến môi trường đều cho tôi xem trước rồi mới chạy. Chưa viết code dự án trong bước này.

Làm theo thứ tự, báo kết quả sau mỗi bước, gặp lỗi thì dừng lại hỏi tôi:

1. Kiểm tra winget --version. Không có winget thì dừng và hướng dẫn tôi cài.

2. Python: kiểm tra py --list và python --version. Chưa có Python 3.12 thì cài bằng
   winget install Python.Python.3.12
   Không gỡ bản Python khác đang có nếu chưa hỏi tôi. Kiểm tra lại py -3.12 --version.

3. PostgreSQL: chạy winget search postgresql, chọn gói PostgreSQL 16 chính thức, cho tôi xem tên gói
   trước khi cài. Cài xong:
   - Bảo đảm dịch vụ PostgreSQL đang chạy, tự khởi động cùng Windows, chỉ lắng nghe localhost cổng 5432.
   - Hỏi tôi mật khẩu cho tài khoản quản trị postgres. Không tự nghĩ mật khẩu.
   - Thêm thư mục bin của PostgreSQL vào PATH người dùng. Kiểm tra psql --version.
   - Tạo tài khoản ứng dụng tên bansi, có quyền CREATEDB (để Django tạo CSDL test), không phải superuser.
     Hỏi tôi mật khẩu cho tài khoản này.
   - Tạo cơ sở dữ liệu: CREATE DATABASE "Webbansiquanao" OWNER bansi ENCODING 'UTF8';

4. Biến môi trường ở mức người dùng (setx), không ghi vào file nào trong thư mục dự án:
   DB_NAME=Webbansiquanao, DB_USER=bansi, DB_PASSWORD=<mật khẩu tôi vừa đưa>, DB_HOST=localhost,
   DB_PORT=5432, DJANGO_DEBUG=1.
   Tự sinh ngẫu nhiên bằng python -c "import secrets; print(secrets.token_urlsafe(50))" cho ba biến:
   DJANGO_SECRET_KEY, KHOA_KY_CONG_THANH_TOAN, KHOA_KY_VAN_CHUYEN.
   Hỏi tôi một mật khẩu chung cho các tài khoản demo, đặt vào MAT_KHAU_DEMO.

5. Tổng kết bằng bảng: py -3.12 --version, psql --version, git --version, kết quả đăng nhập thử
   psql -U bansi -h localhost -d Webbansiquanao -c "select current_user, version();"
   và danh sách tên các biến môi trường đã đặt (không in giá trị mật khẩu, khóa).
   Nhắc tôi đóng terminal, mở terminal mới rồi chạy Codex lại. Dừng ở đây.
```

Trong lúc chạy, Windows sẽ hỏi quyền quản trị khi cài Python và PostgreSQL: bấm Yes. Codex sẽ hỏi
ba mật khẩu: tài khoản `postgres`, tài khoản `bansi`, và mật khẩu demo. Tự đặt và ghi nhớ.

---

## Câu lệnh 2 – Đọc tài liệu và báo cáo (một lần, sau khi mở terminal mới)

```
Tôi và bạn sẽ làm TOÀN BỘ website này trên máy này, không đẩy lên GitHub.

Đọc AGENTS.md trước. Sau đó đọc theo thứ tự: README.md, BRIEF.md, PLAN.md, NOTES.md, docs/01 đến
docs/09, tai-lieu-goc/README.md. Mở tai-lieu-goc/RPN3-dac-ta-day-du.md và ảnh trong
tai-lieu-goc/bieu-do/ khi cần tra chi tiết.

Rồi khởi tạo git cục bộ: git init -b main, git add ., git commit -m "Bo tai lieu thiet ke".
Chạy git remote -v để xác nhận không có remote nào.

Báo cáo đúng sáu mục rồi DỪNG LẠI chờ tôi xác nhận. Chưa viết code dự án:

1. Tóm tắt trong 5 câu: hệ thống làm gì, thế nào là thành công, công nghệ gì, giao diện theo đâu.
2. Bảng "Thứ tự làm" trong PLAN.md: bao nhiêu lát, chia thành những mốc nào, lát nào rủi ro nhất, vì sao.
3. Cách dự án giữ đúng Biên – Điều khiển – Thực thể của RPN3 trên Django: view Form*, lớp *Ctrl, model;
   và ba điều Django dễ làm lệch mà AGENTS.md cấm.
4. Lát 0.1: phạm vi, các file sẽ tạo, phiên bản thư viện sẽ ghi trong requirements.txt, bằng chứng cần có.
5. Kiểm tra môi trường: py -3.12 --version, psql --version, git status, git remote -v, và đăng nhập thử
   PostgreSQL bằng biến DB_USER, DB_PASSWORD. Thiếu gì thì nói rõ.
6. Câu hỏi Q1–Q8 ở docs/07 mục 7.1: tóm tắt từng câu kèm đề xuất, câu nào chặn lát nào. Nêu thêm chỗ
   nào bạn thấy RPN3 hoặc docs thiếu, mâu thuẫn. Không tự suy diễn để lấp vào.
```

---

## Chốt câu hỏi treo

Đọc mục 6 trong báo cáo. Đồng ý mọi đề xuất trong `docs/07`:

```
Chốt Q1 đến Q8 theo đề xuất trong docs/07 (Q8 chọn phương án a). Ghi vào cột "Nhóm chốt" của từng câu,
ghi Q8 vào bảng 7.6 là sai lệch so với Bảng 5.4, rồi commit riêng với thông điệp "Chot Q1-Q8".
```

Không đồng ý câu nào thì nói rõ, ví dụ `Q1: phí vận chuyển 150.000 đ cho mọi đơn.`

---

## Câu lệnh 3 – Làm từng lát (lặp đến hết)

Bắt đầu một lát:

```
Làm lát tiếp theo trong bảng "Thứ tự làm" của PLAN.md. Chỉ một lát, trực tiếp trên main, không tạo nhánh theo lát.
Làm cả model, lớp điều khiển, view và template nếu lát có giao diện. Lát có giao diện thì đối chiếu
docs/08 và bảng tương ứng trong docs/09. Lát có TC thì viết test trong tinh_huong/.
Xong thì dừng, đưa bằng chứng theo cột "Bằng chứng": kết quả lệnh dán nguyên văn, câu SQL kèm kết quả,
và các bước để tôi mở trình duyệt kiểm. Chưa commit, chờ người dùng nói lát đạt.
```

Bạn kiểm: chạy lệnh Codex đưa, mở `http://localhost:8000`, bấm thử, so con số với RPN3.

Đạt:

```
Lát đạt. Commit trực tiếp trên main theo NOTES.md mục Git, cập nhật trạng thái lát thành [x]
và bảng "Lát đang làm" trong PLAN.md.
```

Chưa đạt: nói rõ thấy gì, mong đợi gì.

```
Chưa đạt. TC04 ra hạn mức còn 1.180.000, RPN3 ghi 680.000. Tái hiện, tìm nguyên nhân rồi sửa.
```

Hết một mốc:

```
Đặt thẻ git moc-<số mốc> trên main.
```

Sau mỗi mốc, chép cả thư mục dự án (kể cả thư mục ẩn `.git`) sang ổ khác hoặc USB.

---

## Mỗi phiên làm việc mới

Codex không nhớ phiên trước. Mở phiên mới thì gõ:

```
Đọc AGENTS.md và PLAN.md. Cho tôi biết lát gần nhất đã nghiệm thu và commit trên main và lát tiếp theo, rồi dừng chờ tôi.
```

Nếu bảng "Lát đang làm" lệch với lịch sử git, bảo Codex đối chiếu `git log --oneline main` để biết đúng.

---

## Dấu hiệu Codex làm sai

| Thấy | Nhắc |
| --- | --- |
| Nhắc tới OTP, khuyến mãi, đánh giá sản phẩm, Bootstrap | `BRIEF.md` mục "Không làm" |
| Viết truy vấn, đổi trạng thái hay `transaction.atomic` trong `views.py` | `AGENTS.md` mục "Tách lớp: bắt buộc" |
| Đổi `xacNhanDat` thành `xac_nhan_dat` | `AGENTS.md` mục "Quy tắc đặt tên" |
| Bật `django.contrib.admin`, dùng SQLite, dùng `auth_group` cho vai trò | `AGENTS.md` mục "Những điều không được làm" |
| Tự đặt nhãn trạng thái khác RPN3 ("Chờ xác nhận", "Giao thành công") | `docs/08` mục 8.6 |
| Làm nhiều lát một lượt, hoặc báo "đã xong" không có kết quả lệnh | Quy tắc mỗi lượt một lát, có bằng chứng |
| Chạy `git push`, `git remote add` | Dừng ngay: chỉ làm cục bộ |

## Nếu Codex không chạy được lệnh

Codex có thể bị chặn mạng khi `pip install` ở lát 0.1, hoặc hỏi xin quyền chạy lệnh. Cho phép nếu đúng là
lệnh của lát đang làm. Vẫn bị chặn thì tự chạy lệnh đó trong terminal (sau khi
`.venv\Scripts\activate`) rồi dán kết quả lại cho Codex.
