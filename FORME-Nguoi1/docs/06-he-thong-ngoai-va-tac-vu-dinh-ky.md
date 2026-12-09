# 06. Hệ thống ngoài và tác vụ định kỳ

## 6.1. Nguyên tắc

RPN3 có hai tác nhân hệ thống ngoài (Bảng 1.3): **Cổng thanh toán** và **Đơn vị vận chuyển**,
giao tiếp qua `CongThanhToanAdapter` và `VanChuyenAdapter` (Bảng 3.1, Hình 4.3).

Phần Kết luận RPN3 ghi tích hợp thật là bước tiếp theo. Vì vậy:

- `CongThanhToanAdapter`, `VanChuyenAdapter` là **lớp trừu tượng** (`abc.ABC`) đúng tên RPN3.
- Bản cài đặt hiện tại là giả lập, đặt trong `tich_hop/`. Chọn bản cài đặt qua `settings.py`.
- Phía bên kia (chính "cổng" và "hãng vận chuyển") là trang giả lập trong ứng dụng `gia_lap/`,
  đường dẫn `/gia-lap/...`. **Trang giả lập không phải chức năng của hệ thống**, không thuộc
  29 UC, không có trong bảng đối chiếu. Nó chỉ đóng vai tác nhân bên ngoài để luồng chạy được.

Giả lập **không được rút gọn luồng**. Vẫn phải có đủ các thông điệp trên biểu đồ tuần tự:
chuyển khách sang trang cổng, cổng gửi kết quả có chữ ký, hệ thống xác minh chữ ký,
chống ghi trùng theo mã tham chiếu.

## 6.2. Cổng thanh toán (UC08, UC21)

Bám Hình 3.11–3.13:

| Thông điệp | Hiện thực |
| --- | --- |
| 2 `taoThanhToan(doiTuong, soTien)` | `FormThanhToan` gọi `ThanhToanCtrl`; tạo `GiaoDichThanhToan` `KHOI_TAO` với `ma_tham_chieu` duy nhất |
| 8–9 `taoYeuCau`, `yeuCauThanhToan(maGD, soTien)` | `CongThanhToanAdapter` trả về URL `/gia-lap/cong-thanh-toan?maGD=...&soTien=...` |
| 14 `thanhToan()` | Khách thao tác trên trang giả lập |
| 15 `ketQuaCoChuKy(maThamChieu, soTien, chuKy)` | Trang giả lập gửi `POST /tich-hop/cong-thanh-toan/ket-qua` |
| 16 `xuLyKetQua(maThamChieu, soTien, chuKy)` | Adapter gọi `ThanhToanCtrl` |
| 17 `xacMinh(chuKy)` | HMAC-SHA256 trên `maThamChieu|soTien|ketQua`, khóa bí mật lấy từ biến môi trường |
| 39–40 `layKetQua(maGiaoDich)`, `layTrangThai()` | `TacVuDinhKy` đối soát giao dịch `CHO_XAC_MINH` |

Trang giả lập cổng có các nút ứng với **đúng bốn nhánh kết quả** trên Hình 3.12 và nhánh phụ UC08:

| Nút trên trang giả lập | Nhánh trong RPN3 |
| --- | --- |
| Thanh toán thành công | luồng chính b6 |
| Khách hủy / cổng từ chối | A1 → `THAT_BAI` |
| Không gửi kết quả | A2 → `CHO_XAC_MINH`, tác vụ đối soát hỏi lại |
| Gửi kết quả sai chữ ký hoặc sai số tiền | A4 → `CAN_DOI_SOAT` |
| Gửi lại kết quả lần nữa | A3, TC09 → bỏ qua, trả kết quả cũ |

Hoàn tiền (UC21 b3): `CongThanhToanAdapter.yeuCauHoanTien(...)`. Trang giả lập có ba kết quả:
thành công, từ chối (A2 → HOAN `THAT_BAI`, đề nghị giữ `DA_DUYET`), không phản hồi
(A3 → HOAN `CHO_XAC_MINH`, TC15).

## 6.3. Đơn vị vận chuyển (UC13)

Bám Hình 3.10:

| Thông điệp | Hiện thực |
| --- | --- |
| 3 `guiYeuCau(diaChi, soKien)` | `GiaoHangCtrl` gọi `VanChuyenAdapter` |
| 4–6 yêu cầu vận chuyển, mã vận đơn | Bản giả lập sinh mã vận đơn duy nhất, trả về |
| 7 `«create» luu(maVanDon)` | Lưu `VanDon` |
| 13 cập nhật giao thành công | Trang giả lập gửi `POST /tich-hop/van-chuyen/webhook` có chữ ký |
| 14 `capNhatTrangThai(maVanDon, THANH_CONG)` | `VanChuyenAdapter` gọi `GiaoHangCtrl` |

Trang `/gia-lap/van-chuyen` liệt kê vận đơn, mỗi dòng có các nút ứng với nhánh trong UC13:

| Nút | Nhánh |
| --- | --- |
| Giao thành công | b6–7, ghi nhận BR14 |
| Giao không thành công, giao lại | A2, đơn vẫn `DANG_GIAO` |
| Hoàn hàng | A3 → `GIAO_THAT_BAI`, tạo phiếu nhập nháp `HOAN_NHAP` |
| Gửi lại sự kiện giao thành công | TC18, chỉ một bút toán |
| Lỗi kết nối khi tạo vận đơn | A1, NV nhập mã vận đơn thủ công |

Vận đơn giao hàng đổi (UC14 b6) cũng đi qua cùng adapter, gắn `yeu_cau_huy_tra_id`
thay vì `don_hang_id` (BR12).

## 6.4. Tác vụ định kỳ `TacVuDinhKy`

RPN3 Bảng 3.1 và mục 4.8 liệt kê đúng bốn nhóm việc. Không thêm việc khác.

| Việc | Chu kỳ | Nội dung | Căn cứ |
| --- | --- | --- | --- |
| Hết hạn giữ hàng và tự hủy sau 72 giờ | 15 phút | Quá hạn giữ mà chưa thu đủ: giải phóng GiuHang, chuyển đơn sang ngoại lệ QUA_HAN_GIU và ghi ngay_vao_ngoai_le. Đơn ngoại lệ quá 72 giờ chưa thu đồng nào: tự hủy, không hoàn tiền; đơn đã thu không tự hủy | BR08, UC12 b1, A5 |
| Đối soát cổng | định kỳ | Giao dịch `CHO_XAC_MINH` (THU và HOAN): hỏi lại cổng qua `layKetQua`, tiếp tục từ UC08 b5 | UC08 A2, UC21 A3 |
| Chuyển nợ quá hạn | hằng ngày | `KhoanPhaiThu` `CHUA_DEN_HAN` qua ngày đến hạn còn số dư → `QUA_HAN` | Hình 3.16 |
| Xét hạng | ngày 1 hằng tháng | Áp chính sách hiệu lực cho mọi khách, ghi `LichSuHang`; nâng hạng cần đạt ngưỡng, không nợ quá hạn, không trả trễ 3 tháng | BR04, UC27 b5 |

**Khóa khi tác vụ và NV cùng tác động một đơn** (Bảng 4.37 dòng "Đơn quá hạn giữ hàng"):
tác vụ và thao tác của NV cùng khóa bản ghi đơn; chỉ thao tác đến trước được đổi trạng thái,
thao tác sau kiểm tra lại trạng thái và dừng. Hiện thực bằng
`DonHang.objects.filter(pk=..., trang_thai=...).update(...)` hoặc `select_for_update()`
và kiểm tra số dòng cập nhật.

Mỗi lần tác vụ xử lý một đơn là **một giao dịch riêng**, không gộp cả lô vào một giao dịch.

### Hiện thực trong Django

Django không có bộ hẹn giờ sẵn. `TacVuDinhKy` là lớp điều khiển trong `tac_vu_dinh_ky/dieu_khien.py`,
mỗi việc là một phương thức. Lệnh quản trị gọi lớp này:

| Lệnh | Dùng khi |
| --- | --- |
| `python manage.py tac_vu_dinh_ky` | Chạy **một lượt** mọi việc đến hạn rồi thoát. Dùng trong test và khi đặt lịch bằng Task Scheduler của Windows mỗi 15 phút |
| `python manage.py tac_vu_dinh_ky --lap 60` | Chạy lặp mỗi 60 giây trong một cửa sổ terminal riêng khi demo |
| `python manage.py tac_vu_dinh_ky --viec het_han_giu_hang` | Chỉ chạy một việc, để demo và test từng nhánh |

Việc xét hạng chỉ chạy khi ngày hiện tại là ngày 1 và tháng đó chưa xét (kiểm qua `lich_su_hang`), nên
chạy lặp nhiều lần không xét trùng. Test giả lập ngày bằng cách truyền tham số ngày vào phương thức,
không đổi đồng hồ máy.

