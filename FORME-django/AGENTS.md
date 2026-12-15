# AGENTS.md

Quy tắc bắt buộc cho agent lập trình (Codex) làm việc trong thư mục này.

## Dự án là gì

Hiện thực **website quản lý bán sỉ quần áo cho doanh nghiệp tự sản xuất**, đúng theo bản phân tích
thiết kế RPN3 (đồ án môn Phân tích hệ thống thông tin quản lý, D24 – Nhóm 03), bằng **Python, Django,
PostgreSQL**.

Bản thiết kế đầy đủ nằm ở `tai-lieu-goc/RPN3-dac-ta-day-du.md`, kèm 46 hình trong
`tai-lieu-goc/bieu-do/`. **Đó là nguồn sự thật duy nhất.**

Giảng viên sẽ cầm RPN3 đối chiếu trực tiếp với website đang chạy. Vì vậy:

- **Không bịa thêm chức năng.** Chỉ hiện thực đúng 29 Use Case, 16 quy tắc BR01–BR16, 31 bảng,
  10 màn hình trong RPN3. Không thêm OTP, đánh giá sản phẩm, khuyến mãi, chat, thông báo đẩy hay bất cứ
  thứ gì RPN3 không có, kể cả khi đó là "thông lệ của web thương mại điện tử".
- **Luồng phải đúng từng bước.** Thứ tự bước, nhánh phụ A1, A2..., điều kiện chuyển trạng thái phải khớp
  bảng đặc tả ở chương 2 và biểu đồ ở chương 3.
- **Không đổi tên.** Tên lớp, phương thức điều khiển, bảng, cột, mã trạng thái giữ đúng như RPN3
  (quy tắc cụ thể ở mục "Quy tắc đặt tên").

Nếu một cách làm "chuẩn Django" làm lệch tên hoặc lệch luồng so với RPN3, chọn cách bám RPN3.

## Chế độ làm việc: một người, cục bộ

- Một người dùng cùng agent làm **toàn bộ** dự án, lần lượt theo bảng "Thứ tự làm" ở `PLAN.md`.
  Mỗi lát làm **cả nghiệp vụ lẫn giao diện** (model, lớp điều khiển, view, template) rồi mới sang lát sau.
- **Chỉ làm trên máy này.** Không `git push`, không `git remote add`, không `git clone` kho nào vào đây.
  Thấy `git remote -v` có remote thì dừng lại báo người dùng.
- Câu hỏi Q1–Q9 ở `docs/07` do **người dùng** chốt. Người dùng nói chốt theo đề xuất thì ghi
  "Chốt theo đề xuất – <ngày>" vào cột cuối của từng câu.

## Đầu mỗi phiên làm việc

1. Đọc `BRIEF.md`, `PLAN.md`, `NOTES.md`. Khi làm giao diện, đọc thêm `docs/08` và `docs/09`.
2. Xem bảng "Thứ tự làm" và "Lát đang làm" ở `PLAN.md`, nói rõ lát tiếp theo. Kiểm tra cột "Chờ":
   lát phụ thuộc chưa nghiệm thu và commit trên `main` thì báo lại.
3. Câu hỏi ở `docs/07` đang chặn lát đó mà chưa chốt thì hỏi người dùng trước.
4. Chờ người dùng xác nhận rồi mới viết code. Chỉ làm đúng lát đó.

Xong một lát thì dừng, đưa bằng chứng theo cột "Bằng chứng" của lát đó, chờ người dùng kiểm.
Làm trực tiếp trên `main`, không tạo nhánh theo lát. Chỉ commit khi người dùng nói lát đạt; thông điệp có mã lát. Nếu người dùng muốn bỏ hết thay đổi của lát chưa đạt, hỏi xác nhận trước khi dùng `git restore` hoặc `git clean`.

## Quy tắc bằng chứng

"Đã xong" không phải bằng chứng. Mỗi lát phải kèm một trong các thứ sau:

- Kết quả lệnh dán nguyên văn (`python manage.py test ...`, câu SQL kèm kết quả trả về)
- Các bước bấm để người dùng tự tái hiện trên trình duyệt
- Ảnh chụp màn hình

Kiểm chứng phải bằng **thứ khác với chính đoạn code vừa viết**: test tự động, câu SQL viết tay chạy bằng
`psql`, mở trình duyệt. Không tự đọc lại code rồi kết luận đúng.

Phụ lục RPN3 có 34 tình huống kiểm thử TC01–TC34. Đó là tiêu chí nghiệm thu chính thức.
Lát nào liên quan TC nào thì viết test tự động cho TC đó trong `tinh_huong/`, ghi rõ kết quả mong đợi
chép từ RPN3 và kết quả thực tế.

Khi người dùng báo lỗi: tái hiện trước, tìm nguyên nhân gốc, rồi mới sửa.
Sửa ba lần chưa được thì dừng, mô tả lại vấn đề và hỏi.

## Quy tắc đặt tên

| Thứ | Quy tắc | Ví dụ |
| --- | --- | --- |
| Lớp model (thực thể) | Đúng tên lớp chương 4, PascalCase | `DonHang`, `GiuHang`, `ButToanGhiNhan` |
| Bảng | Đúng chương 5, đặt tường minh `class Meta: db_table` | `db_table = "don_hang"` |
| Trường model | **Đúng tên cột chương 5**, snake_case; `db_column` không cần nếu trùng | `hinh_thuc_tt`, `so_lan_giu_lai`, `het_han_luc` |
| Khóa ngoại | Tên trường bỏ hậu tố `_id`; Django tự tạo cột `<tên>_id`, phải trùng tên cột chương 5 | `nguoi_lap = ForeignKey(NhanVien, ...)` → cột `nguoi_lap_id` |
| Lớp biên | `Form` + chức năng (RPN3 mục 3.1), là class-based view của Django | `FormDatHang` |
| Lớp điều khiển | Chức năng + `Ctrl` (RPN3 mục 3.1), lớp Python thuần | `DatHangCtrl` |
| Phương thức điều khiển | **Đúng tên thông điệp trên biểu đồ tuần tự**, giữ camelCase dù trái PEP 8 | `xacNhanDat(don_nhap)`, `xacNhanXuat(don_id, ds_quet)` |
| Phương thức model | Đúng tên phương thức chương 4 mục 4.4, giữ camelCase | `TonKho.giu(so_luong)`, `GiuHang.xacNhanXuat()` |
| Mã trạng thái, loại | Đúng Bảng 4.36, dùng `models.TextChoices` | `SAN_SANG_XUAT`, `CHO_XU_LY_NGOAI_LE` |

Lý do giữ camelCase cho phương thức: giảng viên dò từ biểu đồ tuần tự sang code. Tham số và biến cục bộ
viết snake_case bình thường. Cấu hình công cụ kiểm tra kiểu code (nếu có) bỏ qua quy tắc N802 cho các
phương thức này.

## Quy tắc truy vết

Mỗi phương thức hiện thực một bước đặc tả phải có chú thích mã UC, số bước và số thông điệp:

```python
# UC07 bước 6–8, thông điệp 23–35 (Hình 3.3): một giao dịch dữ liệu, khung critical
@transaction.atomic
def xacNhanDat(self, don_nhap: DonNhap) -> KetQuaDatHang:
    ...
```

Mỗi nhánh phụ ghi mã nhánh:

```python
# UC07 A3, thông điệp 31–32: một SKU không đủ tồn khả dụng -> hoàn tác toàn bộ
raise ThieuTonError(sku, so_luong_kha_dung)
```

Mọi chỗ kiểm tra quy tắc nghiệp vụ ghi mã BR: `# BR07: tồn khả dụng không bao giờ âm`.

Khi thêm hoặc đổi một đường dẫn, cập nhật `docs/03-doi-chieu-usecase.md`.

## Tách lớp: bắt buộc

Django dễ khiến nghiệp vụ rơi vào view hoặc model. Dự án này cấm điều đó:

- **View `Form*`** chỉ nhận yêu cầu, kiểm tra dữ liệu nhập cơ bản (Django Form), gọi `*Ctrl`, trả template.
  Không truy vấn ORM để ra quyết định nghiệp vụ, không đổi trạng thái, không mở giao dịch.
- **Lớp `*Ctrl`** chứa toàn bộ nghiệp vụ: giao dịch, khóa, kiểm tra BR, phối hợp nhiều model.
- **Model** chứa trường, ràng buộc, và phương thức thay đổi trạng thái **của chính nó** theo chương 4.
- **Không bật `django.contrib.admin`.** Mọi màn hình là màn hình UC theo chương 6 RPN3; admin có sẵn
  của Django dễ bị nhầm là chức năng hệ thống và cần thêm cột không có trong RPN3.
- Không dùng signal của Django để chạy nghiệp vụ ngầm; mọi bước nghiệp vụ phải nhìn thấy trong `*Ctrl`.

## Khi RPN3 thiếu thông tin

**Dừng lại và hỏi, không tự quyết.** Ghi câu hỏi vào `docs/07-sai-lech-va-bo-sung.md` mục
"Cần quyết định".

Được phép bổ sung **lớp kỹ thuật** cần để chạy được (Django Form, DTO, cấu hình, tiện ích),
và lớp biên/điều khiển cho UC mà RPN3 chưa đặt tên, nhưng phải:

- Đặt tên theo đúng quy ước mục 3.1 của RPN3.
- Ghi vào `docs/07` bảng "Lớp bổ sung".
- **Không** được bổ sung chức năng nghiệp vụ, bảng, cột, trạng thái mới khi chưa được chốt; ngoại lệ đã chốt: cột `NguoiDung.phai_doi_mat_khau` theo Q8(a), docs/07 mục 7.6.

## Tài liệu phải đọc

| File | Nội dung |
| --- | --- |
| `BRIEF.md` | Bối cảnh, thế nào là thành công, ràng buộc |
| `PLAN.md` | Thứ tự làm, bảng lát cắt, bằng chứng, TC tương ứng |
| `NOTES.md` | Quyết định đã chốt, bảo mật, Git cục bộ, danh sách Để sau |
| `docs/01-kien-truc.md` | Ánh xạ biểu đồ thành phần (Hình 4.3) sang cấu trúc dự án Django |
| `docs/02-co-so-du-lieu.md` | 31 bảng, enum, ràng buộc, thuộc tính dẫn xuất, migration |
| `docs/03-doi-chieu-usecase.md` | 29 UC → màn hình → đường dẫn → lớp biên → lớp điều khiển → phương thức |
| `docs/04-may-trang-thai.md` | Năm biểu đồ trạng thái: DonHang, GiuHang, GiaoDichThanhToan, KhoanPhaiThu, YeuCauHuyTra |
| `docs/05-quy-tac-va-giao-dich.md` | BR01–BR16, khóa, giao dịch, chống ghi trùng (Bảng 4.37, 5.13) |
| `docs/06-he-thong-ngoai-va-tac-vu-dinh-ky.md` | Cổng thanh toán, vận chuyển giả lập; tác vụ định kỳ |
| `docs/07-sai-lech-va-bo-sung.md` | Lớp bổ sung, câu hỏi chờ quyết định, nhật ký sai lệch |
| `docs/08-giao-dien.md` | Hệ thống giao diện chung: màu, bố cục, thành phần, nhãn trạng thái |
| `docs/09-yeu-cau-giao-dien-tu-ban-cu.md` | Những chỗ **bắt buộc phải sửa** khi chuyển hai bản giao diện cũ sang |
| `tai-lieu-goc/` | RPN3 đầy đủ kèm 46 hình. **Chỉ đọc** |
| `tham-khao/` | Hai bản giao diện mẫu cũ (HTML tĩnh, Flask). **Chỉ đọc**, không chạy, không chép logic |

Khi `docs/` và `tai-lieu-goc/` mâu thuẫn, **`tai-lieu-goc/` đúng**. Báo lại để sửa `docs/`.

## Công nghệ

| Thứ | Dùng |
| --- | --- |
| Ngôn ngữ | Python 3.12 |
| Framework | Django 5.2 |
| Cơ sở dữ liệu | PostgreSQL 16, trình kết nối psycopg 3 |
| Giao diện | Mẫu Django (Django Template Language), một file CSS chung `static/css/forme.css` theo `docs/08` |
| Đăng nhập, phân quyền | `django.contrib.auth`, model người dùng tự định nghĩa `NguoiDung` |
| Tác vụ định kỳ | Lệnh quản trị Django `tac_vu_dinh_ky` |
| Xuất Excel, PDF (UC23) | openpyxl, ReportLab |
| Kiểm thử | Bộ test của Django (`python manage.py test`); `TransactionTestCase` cho test đồng thời |
| Môi trường | `venv`, `requirements.txt` ghi phiên bản cụ thể |

Không thêm thư viện khác khi chưa hỏi. Không dùng Bootstrap, không dùng framework JavaScript.
Không dùng JavaScript để dựng bảng dữ liệu; dữ liệu do Django render từ context phía máy chủ.

## Những điều không được làm

- Không thêm chức năng ngoài 29 UC của RPN3.
- Không thêm bảng nghiệp vụ ngoài 31 bảng. Bảng do Django tự tạo cho chính nó (`django_migrations`,
  `django_session`, `django_content_type`, `auth_permission`...) không tính, nhưng **không dùng bảng
  `auth_group`, `auth_user`** để chứa dữ liệu nghiệp vụ. Vai trò nhân viên lấy từ `nhan_vien.vai_tro`.
- Nhật ký thao tác "không lưu trong 31 bảng nghiệp vụ" (RPN3 UC22 bước 5): ghi ra file log.
- Không lưu thuộc tính dẫn xuất thành cột (tồn khả dụng, dư nợ, cam kết, hạn mức còn khả dụng,
  doanh thu thuần...). Xem RPN3 Bảng 5.14.
- Không dùng SQLite, kể cả khi chạy test. SQLite không khóa được từng dòng nên không kiểm được TC06, TC07.
- Không gọi dịch vụ thanh toán, vận chuyển thật. Dùng giả lập sau `CongThanhToanAdapter`, `VanChuyenAdapter`.
- Không bỏ qua nhánh phụ với lý do "để sau". Nhánh phụ là phần thầy kiểm tra.
- Không xóa cứng dữ liệu nghiệp vụ. Phiếu đã xác nhận không sửa, không xóa (UC15 ghi chú). Ngoại lệ có căn cứ,
  ghi ở `docs/07` mục 7.6: UC25 A2 (sản phẩm, biến thể chưa phát sinh) và UC22 b5 (hủy khoản chi nhập tay = xóa dòng
  `chi_phi`, giá trị cũ ghi nhật ký thao tác).
- Không chép mã từ `tham-khao/`. Riêng logo và CSS được chuyển vào `static/` ở lát 0.1, 0.5.
- Không lưu dữ liệu nghiệp vụ trong `localStorage` hay bộ nhớ trình duyệt.
- Không ghi mật khẩu, khóa bí mật vào file trong thư mục dự án; đọc từ biến môi trường.
- Không commit lát khi người dùng chưa nói lát đạt; không tự bỏ thay đổi bằng `git restore` hoặc `git clean`.
