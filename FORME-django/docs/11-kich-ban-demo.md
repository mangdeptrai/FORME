# 11. Kịch bản demo theo ví dụ xuyên suốt

Đi theo 10 bước của `docs/03` mục 3.9 (RPN3 mục 1.1.5). Mỗi bước ghi tài khoản, đường dẫn, thao tác và
**con số phải thấy**. Lệch một đồng là lỗi.

Nguồn kiểm chứng tự động cho các con số này:
- bước 1–9: `tinh_huong/test_vi_du_xuyen_suot_35.py`;
- bước 10 và TC22: `tinh_huong/test_53_tra_hang.py::test_tc22_…`;
- phần ngoại lệ TC07, TC20 chạy trên dữ liệu mẫu: `tinh_huong/test_83_kich_ban_demo.py`;
- TC18: `tinh_huong/test_uc13_giao_hang.py::test_luong_chinh_mua_chiu_va_tc18_gui_hai_lan`.

Tài khoản mẫu (mật khẩu chung là giá trị `MAT_KHAU_DEMO` lúc nạp):

| Tài khoản | Vai trò | Trang đích sau đăng nhập (`/` cũng về đây) |
| --- | --- | --- |
| `qtv` | Quản trị viên | `/noi-bo/dashboard` |
| `kho` | NV kho | `/noi-bo/kho/xuat-kho` |
| `banhang` | NV bán hàng | `/noi-bo/ban-hang/ngoai-le` |
| `ketoan_mai` (hoặc `ketoan_ha`) | Kế toán | `/noi-bo/tai-chinh/cong-no` |
| `cuahangb` | Khách hàng "Cửa hàng B", hạng Bạc | `/san-pham` |

## Chuẩn bị trước khi quay

### 1. Nạp lại dữ liệu mẫu (người dùng tự chạy)

> **Cảnh báo: `flush` XÓA TOÀN BỘ DỮ LIỆU ĐANG CÓ trong CSDL đang cấu hình (`DB_NAME`), gồm tài khoản, đơn
> DH-2612-0001 đang dùng thử xuất kho và mọi chứng từ. Lược đồ bảng được giữ.**
> Chỉ chạy khi chắc chắn không cần dữ liệu hiện tại. Người viết code không chạy lệnh này.

PowerShell, tại thư mục chứa `manage.py`:

```powershell
$env:MAT_KHAU_DEMO = "<mật khẩu demo>"     # bắt buộc; thiếu thì lệnh nạp dừng, không ghi gì
.\.venv\Scripts\python.exe manage.py flush --no-input
.\.venv\Scripts\python.exe manage.py nap_du_lieu_mau
```

Phải thấy dòng `Đã nạp dữ liệu mẫu trong một giao dịch.`

Hạn dùng của bộ mẫu:
- Bộ mẫu đúng điều kiện TC04 trong khoảng **9 ngày** sau lần nạp. Quá hạn thì lệnh nạp tự dừng và in lại hai lệnh trên.
- Quay demo **trong cùng tháng** với lần nạp để báo cáo ở bước 9 khớp phần "số nền" bên dưới.

Dữ liệu sau khi nạp, đối chiếu Hình 6.4 và 6.8:
- Cửa hàng B: hạn mức 20.000.000, dư nợ 6.000.000, cam kết mua chịu 2.500.000, còn khả dụng 11.500.000.
- Áo thun A: MOQ 50, ba bậc giá 120.000 (50–99), 110.000 (100–299), 100.000 (từ 300).
- `AO-A-DEN-M` và `AO-A-TRANG-M`: mỗi SKU tồn thực tế 380, đã giữ 0, giá vốn bình quân 70.000.

### 2. Biến môi trường và tắt DEBUG (W018)

Các biến bắt buộc (mẫu ở `.env.mau`, dự án không tự đọc file `.env`):
- `DB_NAME=Webbansiquanao`, `DB_USER`, `DB_PASSWORD`;
- `DJANGO_SECRET_KEY`;
- `KHOA_KY_CONG_THANH_TOAN`, `KHOA_KY_VAN_CHUYEN`.

Tắt DEBUG cho buổi quay:

```powershell
$env:DJANGO_DEBUG = "0"
```

Hệ quả khi tắt DEBUG:
- **Không còn trang lỗi chi tiết**. Đây là cảnh báo W018 của `check --deploy`.
- **`runserver` không tự phục vụ CSS, logo nữa.** Khi demo trên máy này, chạy kèm `--insecure` (lệnh ở mục 3). Cách này
  chỉ dùng cho demo; triển khai thật dùng máy chủ web, xem NOTES "Để sau".
- **Hai trang giả lập đổi điều kiện mở:**
  - `/gia-lap/van-chuyen` chỉ mở khi đăng nhập bằng nhân viên (bán hàng, kho, kế toán, quản trị). Mở bằng tài khoản
    `banhang`.
  - `/gia-lap/cong-thanh-toan` mở cho người đã đăng nhập, kể cả khách.

`ALLOWED_HOSTS` đang ghi cứng `["localhost", "127.0.0.1"]` ở `forme/settings.py:19`, đủ cho demo trên chính máy này.
Muốn mở từ máy khác trong mạng LAN thì phải thêm IP máy chủ vào danh sách đó, ví dụ `"192.168.1.10"`, rồi chạy
`runserver 0.0.0.0:8000`. Việc này là sửa code, phải được giao qua GIAO-VIEC; hiện chưa làm.

### 3. Bật server

```powershell
.\.venv\Scripts\python.exe manage.py check --deploy     # còn W004, W008, W012, W016 (HTTPS – Để sau); W018 hết khi DEBUG=0
.\.venv\Scripts\python.exe manage.py runserver --insecure 127.0.0.1:8000
```

Mở `http://127.0.0.1:8000/`. Chưa đăng nhập thì trang tự về `/dang-nhap`.

### 4. Tác vụ định kỳ và trang giả lập

| Ở đâu | Cần gì |
| --- | --- |
| Bước 1–10 | **Không cần** chạy tác vụ định kỳ: đơn mua chịu không giữ hàng 48 giờ, không qua cổng thanh toán |
| Bước 7–8, TC18 | Trang giả lập vận chuyển `/gia-lap/van-chuyen`, đăng nhập `banhang` |
| Nếu demo thêm "Trả nợ" (UC08) | Trang giả lập cổng `/gia-lap/cong-thanh-toan`, khách tự được chuyển tới. Nút "Không gửi kết quả" rồi chạy `tac_vu_dinh_ky --viec doi_soat_cong` (đặt `$env:BANSI_CHO_KET_QUA_PHUT = "1"` trước khi bật server để không phải chờ 30 phút) |
| Nếu demo thêm nợ quá hạn | `tac_vu_dinh_ky --viec chuyen_no_qua_han --ngay YYYY-MM-DD` với ngày sau hạn |
| Nếu demo thêm đơn trả trước hết hạn giữ | `$env:BANSI_GIU_HANG_GIO = "0.05"` (3 phút) trước khi bật server, rồi `tac_vu_dinh_ky --viec het_han_giu_hang` |

Lệnh tác vụ chạy ở cửa sổ PowerShell thứ hai, cùng biến môi trường:
`.\.venv\Scripts\python.exe manage.py tac_vu_dinh_ky --viec <tên việc>`.

## Mười bước

### Bước 1. Quản trị viên kiểm tra Áo thun A (UC26)

- **Tài khoản:** `qtv`.
- **Đường dẫn:** `/noi-bo/quan-tri/bang-gia`, chọn "Áo thun A" (`/noi-bo/quan-tri/bang-gia/{id}`).
- **Phải thấy:**
  - MOQ **50**;
  - ba bậc giá: **50–99: 120.000 đ**, **100–299: 110.000 đ**, **từ 300: 100.000 đ**.

### Bước 2. NV kho nhập thành phẩm Áo A, giá vốn 70.000 (UC15)

- **Tài khoản:** `kho`.
- **Đường dẫn:** `/noi-bo/kho/nhap-thanh-pham`.
- **Thao tác:**
  1. Bấm "Lập phiếu nhập thành phẩm".
  2. Dòng 1: SKU `AO-A-DEN-M`, số lượng **20**, giá vốn đơn vị **70000**.
  3. Bấm "Thêm dòng". Dòng 2: `AO-A-TRANG-M`, **20**, **70000**.
  4. Bấm "Xác nhận nhập kho".
- **Phải thấy:**
  - phiếu chuyển "Đã xác nhận";
  - tra `/noi-bo/ton-kho/AO-A-DEN-M`: tồn thực tế **400**, đã giữ **0**, giá vốn bình quân **70.000** (giá cũ cũng là
    70.000 nên bình quân không đổi). `AO-A-TRANG-M` cũng vậy.

### Bước 3. Cửa hàng B chọn 50 áo đen + 50 áo trắng (UC05, UC06)

- **Tài khoản:** `cuahangb`. Đăng xuất `kho` trước, hoặc dùng cửa sổ ẩn danh.
- **Đường dẫn:** `/san-pham`, chọn "Áo thun A".
- **Thao tác:**
  1. Nhập **50** cho dòng Đen/M và **50** cho dòng Trắng/M.
  2. Bấm "Thêm vào giỏ".
  3. Mở `/gio-hang`.
- **Phải thấy:**
  - tổng **100** chiếc, đạt MOQ (100/50);
  - đơn giá bậc **110.000 đ**;
  - thành tiền 50 × 110.000 = **5.500.000 đ** mỗi dòng.

### Bước 4. B đặt hàng mua chịu (UC07, TC04)

- **Tài khoản:** `cuahangb`.
- **Đường dẫn:** từ giỏ bấm đặt hàng (`/dat-hang`).
- **Thao tác:**
  1. Giữ thông tin nhận hàng mặc định.
  2. Chọn **Mua chịu**.
  3. Bấm "Xem bảng tổng hợp", rồi "Xác nhận đặt hàng".
- **Phải thấy trước khi xác nhận:**
  - khung hạn mức: Hạn mức **20.000.000 đ** · Dư nợ **6.000.000 đ** · Cam kết **2.500.000 đ** · Còn khả dụng
    **11.500.000 đ**;
  - bảng tổng hợp: tiền hàng **11.000.000**, chiết khấu Bạc 3% **330.000**, phí vận chuyển **150.000**, tổng
    **10.820.000**.
- **Kiểm hạn mức (nói khi quay):** 6.000.000 + 2.500.000 + 10.820.000 = **19.320.000 ≤ 20.000.000**, đơn được chấp nhận.
- **Phải thấy sau khi xác nhận:**
  - trang đặt hàng thành công, đơn mới mã `DH-…`, trạng thái **Sẵn sàng xuất kho**;
  - B mở `/cong-no` (Công nợ của khách): cam kết **13.320.000 đ**, còn khả dụng **680.000 đ**. `ketoan_mai` mở
    `/noi-bo/tai-chinh/cong-no`, chọn Cửa hàng B: cùng hai con số.

### Bước 5. Tra cứu tồn (UC29)

- **Tài khoản:** `kho`.
- **Đường dẫn:** `/noi-bo/ton-kho/AO-A-DEN-M`, rồi `/noi-bo/ton-kho/AO-A-TRANG-M`.
- **Phải thấy:**
  - tồn thực tế **400**, đã giữ **50** (tăng 50 mỗi SKU), khả dụng **350**;
  - danh sách giữ hàng có mã đơn vừa đặt.

### Bước 6. NV kho xuất kho (UC16)

- **Tài khoản:** `kho`.
- **Đường dẫn:** `/noi-bo/kho/xuat-kho`, chọn đơn vừa đặt.
- **Thao tác:**
  1. Bấm "Bắt đầu chuẩn bị".
  2. Quét `AO-A-DEN-M` số lượng **50**, bấm "Quét".
  3. Quét `AO-A-TRANG-M` số lượng **50**, bấm "Quét".
  4. Bấm "Xác nhận xuất kho".
- **Phải thấy:**
  - đơn **Đã xuất kho**;
  - tồn mỗi SKU: thực tế **350**, đã giữ **0**;
  - phiếu xuất tổng giá vốn **7.000.000** (100 × 70.000).

### Bước 7. NV bán hàng tạo vận đơn, bàn giao (UC13)

- **Tài khoản:** `banhang`.
- **Đường dẫn:** `/noi-bo/ban-hang/giao-hang`.
- **Thao tác:** ở dòng đơn vừa xuất, bấm "Tạo vận đơn", rồi "Bàn giao vận chuyển".
- **Phải thấy:**
  - vận đơn `VD-…` của "Vận chuyển giả lập";
  - đơn **Đang giao**.

### Bước 8. Giao thành công trên trang giả lập vận chuyển (UC13 b5–8)

- **Tài khoản:** `banhang` (DEBUG tắt thì phải đăng nhập nhân viên).
- **Đường dẫn:** `/gia-lap/van-chuyen`.
- **Thao tác:** ở dòng vận đơn vừa tạo, bấm "Giao thành công".
- **Phải thấy trên trang:** "Vận đơn VD-…: Giao thành công; đơn DH-…: Hoàn thành."
- **Kiểm ghi nhận:** đăng nhập `ketoan_mai`, mở `/noi-bo/tai-chinh/cong-no`, chọn Cửa hàng B.
  - Khoản mới: số gốc **10.820.000**, số dư **10.820.000**, ngày đến hạn = hôm nay + **15** ngày, trạng thái "Chưa đến
    hạn".
  - Dư nợ **16.820.000** (6.000.000 + 10.820.000), cam kết **2.500.000**, còn khả dụng **680.000**.
  - Bút toán BAN_HANG (RPN3 1.1.5): doanh thu **11.000.000**, chiết khấu **330.000**, giá vốn **7.000.000**. Bút toán
    không có màn hình riêng; số hiện ở bước 9.

### Bước 9. Báo cáo doanh thu theo ngày (UC23.1) và kết quả kinh doanh (UC23.4)

Dữ liệu mẫu không bị đổi ở bước này. Nếu dời ba đơn mẫu sang tháng trước thì khoản phải thu mẫu sẽ quá hạn và BR05/TC05
chặn mua chịu ở bước 4 (docs/07, dòng "8-sua"). Ba đơn mẫu (DH-2609-0051, DH-2610-0087, DH-2610-0110) có bút toán ghi
nhận 2, 4, 6 ngày trước lần nạp. Vì vậy chỉ số của ví dụ theo một trong hai cách dưới đây.

**Cách 1 (chính): báo cáo doanh thu theo ngày, chỉ có số của ví dụ.**
- **Tài khoản:** `ketoan_mai`.
- **Đường dẫn:** `/noi-bo/bao-cao/doanh-thu`.
- **Thao tác:**
  1. Đặt Từ ngày = 7 ngày trước, Đến ngày = hôm nay.
  2. Chọn "Xem theo: **Ngày**".
  3. Bấm "Lập báo cáo".
- **Phải thấy ở dòng ngày hôm nay** (chỉ có đơn của ví dụ):

  | Ngày | Doanh thu | Chiết khấu | Hàng bán bị trả lại | Doanh thu thuần | Giá vốn |
  | --- | --- | --- | --- | --- | --- |
  | hôm nay | **11.000.000** | **330.000** | 0 | **10.670.000** | **7.000.000** |

  Ba dòng còn lại là ba ngày của đơn mẫu.
- **Lợi nhuận gộp:** báo cáo theo ngày **không có** cột này (UC23.1 có các cột Ngày, Doanh thu, Chiết khấu, Hàng bán bị
  trả lại, Doanh thu thuần, Giá vốn). Khi quay, đọc hai cột trên cùng dòng: 10.670.000 − 7.000.000 = **3.670.000**.

**Cách 2: kết quả kinh doanh tháng, so trước và sau.**
- **Đường dẫn:** `/noi-bo/bao-cao/ket-qua-kinh-doanh`, kỳ **Tháng**, tháng và năm hiện tại.
- **Thao tác:** mở báo cáo **trước bước 3** để ghi lại số nền, mở lại **sau bước 8**.
- **Phải thấy:** phần tăng đúng doanh thu thuần **10.670.000** và lợi nhuận gộp **3.670.000**. Trong đó doanh thu bán
  hàng tăng 11.000.000, chiết khấu tăng 330.000, giá vốn tăng 7.000.000.
- **Số nền:**
  - Mỗi đơn mẫu: 160 áo × 110.000 = 17.600.000, chiết khấu 528.000, giá vốn 11.200.000.
  - Ba đơn cộng lại: doanh thu thuần **51.216.000**, lợi nhuận gộp **17.616.000**. Đã kiểm bằng SQL trong test bước 9.
  - Nếu cả ba ngày ghi nhận cùng tháng với buổi quay (nạp từ ngày 07 trở đi trong tháng), báo cáo tháng sau bước 8 hiện
    **61.886.000** và **21.286.000**.

Dashboard `/noi-bo/dashboard` cùng tháng có hai thẻ doanh thu thuần và lợi nhuận gộp khớp báo cáo UC23.4 từng đồng
(TC29).

### Bước 10. B trả 10 áo (UC10 → UC14 → UC17, TC22)

1. **Gửi yêu cầu trả (`cuahangb`).**
   - Mở `/don-hang`, chọn đơn của ví dụ, bấm "Yêu cầu trả hàng" (`/don-hang/{mã đơn}/yeu-cau`).
   - Chọn loại trả, nhập **10** ở dòng `AO-A-DEN-M`, nhập lý do (ví dụ "Áo lỗi đường may").
   - Đính kèm ảnh bằng chứng: JPEG, PNG hoặc WebP, mỗi ảnh ≤ 5 MiB. Bấm "Gửi yêu cầu trả".
   - Phải thấy: "Đã gửi yêu cầu trả YC-…, chờ nhân viên bán hàng duyệt."
2. **Duyệt (`banhang`).**
   - Mở `/noi-bo/ban-hang/yeu-cau`, chọn YC-…. Trang ghi "yêu cầu gửi trong hạn" và xem được ảnh.
   - Bấm "Duyệt". Hệ thống lập lệnh nhận hàng trả.
3. **Nhận hàng trả (`kho`).**
   - Mở `/noi-bo/kho/nhan-hang`, chọn phiếu nhận hàng trả.
   - Nhập Đạt **10**, Lỗi **0**, Không nhận **0**. Bấm "Xác nhận phân loại".
   - Phải thấy: "Đã nhận đủ hàng trả; yêu cầu YC-… chuyển Hoàn tất."
4. **Số phải thấy:**
   - khoản phải thu của đơn ví dụ: số dư **10.820.000 → 9.753.000**, tức giảm tiền hàng **1.067.000** = 10 × 110.000 × 97%;
   - **không** hoàn phí vận chuyển 150.000;
   - giá vốn đảo **700.000** = 10 × 70.000. Báo cáo bước 9 mở lại: hàng trả lại **1.067.000**, giá vốn giảm **700.000**,
     doanh thu thuần giảm **1.067.000**, lợi nhuận gộp giảm **367.000**. Phần của ví dụ còn 9.603.000 và 3.303.000
     (tính tay từ hai bút toán đã kiểm ở TC22);
   - tồn `AO-A-DEN-M`: thực tế **350 → 360**;
   - công nợ Cửa hàng B: dư nợ **15.753.000** (2.000.000 + 4.000.000 + 9.753.000).

## Các tình huống ngoại lệ nên demo thêm

Làm **sau** 10 bước trên, theo thứ tự dưới đây, vì TC07 dựa vào hạn mức còn 680.000 sau bước 4.

### TC07. Hai đơn mua chịu vượt hạn mức (tranh chấp hạn mức tín dụng)

- **Tài khoản:** `cuahangb`.
- **Trên trình duyệt:**
  1. Thêm lại 50 Đen/M + 50 Trắng/M vào giỏ, vào `/dat-hang`, chọn Mua chịu.
  2. Khung hạn mức phải ghi Còn khả dụng **680.000 đ**. Đơn mới tổng 10.820.000.
  3. Bấm "Xác nhận đặt hàng". Hệ thống từ chối (UC07 A2), khung "Đề nghị chuyển sang trả trước" ghi "Tổng nghĩa vụ vượt
     hạn mức mua chịu. Còn khả dụng: **680.000 đ**".
  4. Không có đơn mới.
- **Phần "đồng thời"** thật (hai yêu cầu cùng lúc, khóa hồ sơ tín dụng) không tái hiện được bằng tay trên trình duyệt.
  Chiếu kết quả lệnh:
  `.\.venv\Scripts\python.exe manage.py test tinh_huong.test_uc07_dong_thoi --noinput`.
  - Năm vòng, mỗi vòng hai đơn 5.970.000 với hạn mức 10.000.000: đúng một đơn được nhận.
  - Cam kết 5.970.000, còn 4.030.000.

### TC18. Hãng vận chuyển báo giao thành công hai lần

- **Tài khoản:** `banhang`.
- **Đường dẫn:** `/gia-lap/van-chuyen`, dòng vận đơn của bước 8, bấm "Gửi lại sự kiện giao thành công".
- **Phải thấy:** "Vận đơn VD-…: Giao thành công; đơn DH-…: Hoàn thành **(sự kiện lặp, không ghi lần hai)**."
- **Kiểm (`ketoan_mai`):** `/noi-bo/tai-chinh/cong-no` của Cửa hàng B vẫn **một** khoản cho đơn ví dụ, dư nợ không đổi.
  Báo cáo bước 9 không đổi: không có bút toán BAN_HANG thứ hai.

### TC20. Kiểm kê: chốt đếm, SKU xuất thêm trước khi duyệt

Dùng `QUAN-K-BE-30` của dữ liệu mẫu:
- tồn thực tế **200**, đã giữ **39** cho đơn DH-2611-0142 (Sẵn sàng xuất kho);
- giá vốn bình quân **45.000**.

1. **NV kho (`kho`) lập phiếu và chốt đếm.**
   - Mở `/noi-bo/kho/kiem-ke`, tích `QUAN-K-BE-30`, bấm "Bắt đầu đếm".
   - Nhập số đếm **195**, bấm "Chốt số đếm và gửi duyệt". Phiếu "Chờ duyệt", chênh lệch **−5**.
2. **SKU hoạt động lại, xuất thêm (`kho`).**
   - Mở `/noi-bo/kho/xuat-kho`, chọn DH-2611-0142, bấm "Bắt đầu chuẩn bị".
   - Quét `QUAN-K-BE-30` **39**, bấm "Xác nhận xuất kho".
   - Tồn thực tế **161**, đã giữ **0**.
3. **Kế toán duyệt (`ketoan_mai`).**
   - Mở `/noi-bo/kho/kiem-ke/{mã phiếu}`. Giá trị chênh lệch **−225.000** (5 × 45.000). Bấm "Duyệt".
   - Tồn mới **156** = 161 − 5. Tồn được cộng chênh lệch vào tồn hiện tại, không ghi đè bằng số đếm 195.
   - Chi phí hao hụt **225.000** gắn phiếu. Ở `/noi-bo/tai-chinh/chi-phi` dòng này không sửa, hủy được.
4. **Duyệt lần hai bị chặn.** Phiếu đã duyệt không còn nút Duyệt; gọi lại bị báo "không điều chỉnh lần hai".
5. **Vế "không cho di chuyển SKU trong lượt đếm" (TC34).**
   - Lập phiếu mới cho một SKU có đơn chờ xuất, chưa chốt đếm, rồi thử "Xác nhận xuất kho" đơn đó.
   - Phải thấy báo "SKU đang trong lượt đếm kiểm kê", tồn không đổi.

Các số ở mục TC20 này đã kiểm trên dữ liệu mẫu bằng `tinh_huong/test_83_kich_ban_demo.py`.

### TC22. Trả 10 áo của đơn ví dụ

Đây chính là bước 10:
- giảm tiền hàng **1.067.000**;
- đảo giá vốn **700.000**;
- không hoàn phí vận chuyển 150.000;
- khoản phải thu **9.753.000**.

Nếu đã làm bước 10 thì chỉ cần mở lại các trang kiểm ở bước 10 mục 4.
