# 05. Quy tắc nghiệp vụ và giao dịch

Căn cứ: RPN3 Bảng 1.5 (BR01–BR16), Bảng 1.6, Bảng 4.37 (kiểm soát đồng thời),
Bảng 5.13 (cơ chế toàn vẹn), các bảng đặc tả chương 2.

**Đọc nguyên văn BR01–BR16 ở RPN3 Bảng 1.5 trước khi code bất kỳ UC nào liên quan.**
File này tóm tắt nơi áp dụng và cách hiện thực; không thay cho nguyên văn.

## 5.1. Bảng tra BR → nơi hiện thực

| BR | Nội dung chính | Hiện thực ở |
| --- | --- | --- |
| BR01 | Biến thể là đơn vị tồn; SKU duy nhất; sản phẩm ngừng bán không đặt mới | UC25, UC04, UC05, UC07 b3, b6 |
| BR02 | MOQ và giá bậc theo **tổng số lượng một sản phẩm**, cộng gộp biến thể, **không cộng chéo** sản phẩm; MOQ và giá cùng phiên bản bảng giá | UC26, UC06 b3, UC07 b3 |
| BR03 | Tính giá bậc trước, rồi trừ chiết khấu hạng (Đồng 0%, Bạc 3%, Vàng 5%); không chiết khấu phí vận chuyển; đơn chụp đơn giá, hạng, tỷ lệ | UC07 b4, b8 |
| BR04 | Xét hạng ngày 1 hằng tháng theo doanh thu thuần 12 tháng của đơn hoàn thành | `TacVuDinhKy`, UC27 b5 |
| BR05 | Mua chịu: không nợ quá hạn và dư nợ + cam kết + tổng đơn mới ≤ hạn mức; Đồng hạn mức 0 | UC07 b1, b6 |
| BR06 | Hạ hạng khi đang nợ: khoản cũ giữ ngày đến hạn cũ | `TacVuDinhKy`, UC07 b6 |
| BR07 | Tồn khả dụng không âm; giữ toàn bộ trong cùng giao dịch | UC07 b7–8, mọi chỗ đổi `ton_da_giu` |
| BR08 | Giữ hàng 48 giờ; tác vụ 15 phút; ngoại lệ 72 giờ; giữ lại tối đa một lần | `TacVuDinhKy`, UC12, UC08, UC19 |
| BR09 | Xuất nguyên đơn; thiếu một SKU thì không xuất SKU nào | UC16 |
| BR10 | Giá vốn bình quân gia quyền; hàng trả, hàng hoàn nhập lại theo giá vốn đã xuất | UC15 b5, UC16 b5, UC17 b5 |
| BR11 | Kiểm kê tạm dừng di chuyển theo SKU; duyệt bằng cách cộng chênh lệch vào tồn hiện tại | UC18 |
| BR12 | Tối đa một vận đơn chính mỗi đơn; giao lại cùng vận đơn | UC13 |
| BR13 | Ghi thu không vượt số còn phải thu; mã tham chiếu duy nhất; tiền về sau khi hủy vào "Tiền chờ hoàn" | UC08, UC19, UC21 |
| BR14 | Ghi nhận doanh thu, chiết khấu, giá vốn **khi giao thành công**; mua chịu phát sinh khoản phải thu | UC13 b6–7 |
| BR15 | Hủy là hủy toàn bộ, chỉ trước bàn giao; đã thu tiền thì NV lập đề nghị, Kế toán duyệt | UC10, UC12 b5, UC14 b3–4 |
| BR16 | Trả, đổi trong 7 ngày, không xét MOQ; công thức giá trị trả; ba bước kế toán | UC10, UC14 b5–6, UC17 |

## 5.2. Công thức

**Tiền đơn hàng** (BR03, ví dụ RPN3 mục 1.1.5):

```
tienHang        = Σ theo sản phẩm (tổng số lượng sản phẩm × đơn giá bậc của tổng đó)
tienChietKhau   = tienHang × tyLeChietKhau
tongThanhToan   = tienHang − tienChietKhau + phiVanChuyen
```

**Giá vốn bình quân** (BR10, chép nguyên văn RPN3):

```
Giá vốn bình quân mới = (Tồn thực tế × Giá vốn cũ + Số lượng nhập × Giá vốn nhập)
                        / (Tồn thực tế + Số lượng nhập)
```

**Giá trị trả** (BR16):

```
Giá trị trả     = Σ số lượng chấp nhận × đơn giá sỉ × (1 − tỷ lệ chiết khấu)   theo đơn gốc
Số lượng chấp nhận = Đạt + Lỗi SX
Đơn mua chịu:   giam_cong_no = min(giá trị trả, số dư trước điều chỉnh)
                nghĩa vụ hoàn = giá trị trả − giam_cong_no
Đơn trả trước:  nghĩa vụ hoàn = giá trị trả
Phí vận chuyển không hoàn.
```

Ba bước kế toán khi trả hàng (BR16): (1) TRA_HANG đảo doanh thu và giá vốn cho cả Đạt và Lỗi SX;
(2) phần Đạt nhập lại tồn theo giá vốn gốc; (3) phần Lỗi SX ghi `chi_phi` HANG_HONG theo giá vốn gốc.
Bước (1) và (3) khác bản chất, **không phải hai khoản chi phí cộng dồn**.

## 5.3. Giao dịch và khóa bắt buộc (RPN3 Bảng 4.37, 5.13)

Mỗi mục dưới đây là một phương thức lớp điều khiển bọc trong `@transaction.atomic`.
**Không bắt ngoại lệ nghiệp vụ bên trong khối `atomic`**: để ngoại lệ thoát ra thì Django hoàn tác toàn bộ.
Bắt ở lớp biên (view). Không đặt `ATOMIC_REQUESTS = True`; ranh giới giao dịch phải nhìn thấy ở lớp điều khiển.

Khóa dòng bằng `select_for_update()`, **chỉ có tác dụng bên trong `transaction.atomic`** và trên PostgreSQL.

### UC07 `DatHangCtrl.xacNhanDat` – khung critical thông điệp 24–40, Hình 3.3

```
1. (23a) Kiểm tra lại sản phẩm Đang bán, đơn giá, chính sách hạng phiên bản hiện hành.
         Tổng khác bảng đã hiển thị -> hoàn tác, hiển thị lại để khách xác nhận.
2. (24)  Nếu MUA_CHIU: khóa hồ sơ tín dụng của khách
         -> KhachHang.objects.select_for_update().get(pk=khach_id)
   (25)  Kiểm tra không nợ quá hạn và dư nợ + cam kết + tổng ≤ hạn mức.
         Không đạt -> A2: hoàn tác, đề nghị chuyển trả trước (tt 27–28).
         TRA_TRUOC bỏ qua bước này.
3. (29)  Khóa ton_kho từng SKU theo thứ tự bien_the_id TĂNG DẦN
         -> list(TonKho.objects.select_for_update()
                    .filter(bien_the_id__in=ds_id).order_by("bien_the_id"))
         Kiểm tra tồn khả dụng đủ cho toàn bộ đơn.
         Thiếu một SKU -> A3: hoàn tác toàn bộ, báo SKU và số khả dụng (tt 31–32).
4. (33)  Tạo DonHang (chụp đơn giá, hạng, tỷ lệ chiết khấu, so_ngay_no),
   (33a) ChiTietDonHang, (33b) LichSuTrangThaiDon,
   (34)  GiuHang cho từng SKU, (35) tăng ton_da_giu.
5. (36–37) TRA_TRUOC -> CHO_THANH_TOAN, han_giu_hang = now + 48h
           MUA_CHIU  -> SAN_SANG_XUAT (cam kết tăng tự động vì là thuộc tính dẫn xuất)
6. (38)  commit. (39) xóa giỏ hàng.
```

Khóa theo thứ tự `bien_the_id` tăng dần là để tránh khóa chết (Bảng 5.13). Dùng khóa bi quan
`select_for_update()`, không dùng khóa lạc quan cho tồn kho. Phải ép truy vấn chạy (`list(...)`) để khóa
được lấy ngay tại bước 29, không để trì hoãn tới lúc lặp.

Cách thay thế RPN3 Bảng 5.13 cũng cho phép: cập nhật có điều kiện
`TonKho.objects.filter(bien_the_id=id, ton_thuc_te__gte=F("ton_da_giu") + sl).update(ton_da_giu=F("ton_da_giu") + sl)`,
trả về 0 dòng nghĩa là thiếu hàng → ném lỗi để hoàn tác toàn bộ.

### UC12 giữ lại hàng – Bảng 4.37 dòng 3

Khóa đơn, các bản ghi `giu_hang` hiện hành, `ton_kho` theo thứ tự SKU. Giữ nguyên phân bổ
`DANG_GIU` còn hợp lệ, đủ số lượng. SKU thiếu phân bổ: giải phóng bản ghi cũ (nếu có), kiểm tra
tồn, tạo `GiuHang` **mới**. Chỉ commit khi mọi SKU giữ đủ. Không tạo trùng `DANG_GIU`,
không kích hoạt lại bản ghi lịch sử.

### UC16 `KhoCtrl.xacNhanXuat` – Hình 3.9

Khóa và kiểm tra lại các `giu_hang` `DANG_GIU` của đơn. Tạo một `phieu_xuat` loại `BAN_HANG`,
lặp từng SKU: ghi giá vốn bình quân hiện tại, `ton_thuc_te −= sl`, `ton_da_giu −= sl`,
`GiuHang.xacNhanXuat()`. Đơn → `DA_XUAT`. Gửi xác nhận lặp (A3, TC17): `UNIQUE (don_hang_id)`
loại `BAN_HANG` chặn, trả phiếu đã có, không trừ tồn lần hai.

### UC13 ghi nhận giao thành công – khung critical thông điệp 16–19, Hình 3.10

```sql
UPDATE don_hang SET trang_thai = 'HOAN_THANH'
WHERE id = ? AND trang_thai = 'DANG_GIAO';
```

Trong Django: `DonHang.objects.filter(pk=don_id, trang_thai="DANG_GIAO").update(trang_thai="HOAN_THANH")`
trả về số dòng đã cập nhật. Chỉ khi cập nhật được đúng một dòng mới ghi `ButToanGhiNhan` BAN_HANG (doanh thu, chiết khấu,
giá vốn từ phiếu xuất) và, nếu mua chịu, `KhoanPhaiThu` (bằng tổng thanh toán, đến hạn =
ngày giao + `so_ngay_no` trên đơn). Webhook lặp (TC18): 0 dòng cập nhật → dừng; nếu vẫn chen được,
chỉ mục duy nhất làm giao dịch thứ hai thất bại.

### UC08 `ThanhToanCtrl.xuLyKetQua` và UC19 `ThanhToanCtrl.ghiThu`

1. Xác minh chữ ký, mã giao dịch, số tiền, đối tượng (UC08 b5).
2. Mã tham chiếu đã `THANH_CONG` → trả kết quả cũ, không ghi lần hai (A3, TC09).
   Mã đang `KHOI_TAO` hoặc `CHO_XAC_MINH` vẫn xử lý tiếp.
3. Trong một giao dịch: khóa đơn hoặc khoản phải thu (`select_for_update()`), kiểm tra lại mã và số tiền.
4. Rẽ nhánh theo tình trạng đối tượng:

| Tình trạng | Xử lý |
| --- | --- |
| Đơn `DA_HUY` | Ghi THU thành công một lần, **không khôi phục đơn**, đưa vào "Tiền chờ hoàn" (UC08 A6, UC19 A4, TC13, TC33) |
| Đơn trả trước còn hiệu lực, chưa đủ | Ghi `THU_MOT_PHAN`, giữ trạng thái xử lý (TC10) |
| Đơn trả trước, đủ, còn hạn giữ | Ghi `DA_THU_DU`, `hetHanLuc = null` cho các `DANG_GIU`, → `SAN_SANG_XUAT` |
| Đơn trả trước, đủ, đã quá hạn giữ | Thử giữ lại theo UC12 b4 (A5, TC12). Đủ → `SAN_SANG_XUAT`; thiếu → ở lại ngoại lệ, lý do `DA_TT_THIEU_HANG` |
| Khoản phải thu | Giảm `so_du`; bằng 0 → `TAT_TOAN`. Số tiền vượt số dư bị chặn (TC14) |

"Tiền chờ hoàn" **không phải bảng mới**. Là danh sách truy vấn: đơn `DA_HUY` có tổng THU thành công
lớn hơn tổng đề nghị hoàn còn hiệu lực hoặc đã hoàn.

### UC21 duyệt và thực hiện hoàn tiền

Khóa đơn. Người duyệt có vai trò `KE_TOAN` và khác `nguoi_lap_id` (A1, TC11).
Tổng `so_tien` của đề nghị `CHO_DUYET`, `DA_DUYET`, `DA_HOAN` của đơn (mỗi đề nghị tính **một lần**)
không vượt tổng THU thành công. **Không cộng thêm giao dịch HOAN** vì chúng thực hiện các đề nghị
đã tính (TC30).

Khi thực hiện: khóa đơn, đề nghị, THU gốc; phân bổ vào THU gốc mới nhất trước. Trước mỗi HOAN số
tiền x kiểm tra hai giới hạn (UC21 b3): (a) tổng HOAN của đề nghị + x ≤ số đề nghị; (b) tổng HOAN
trỏ tới THU gốc + x ≤ số THU gốc. Cả hai tổng gồm `THANH_CONG`, `KHOI_TAO`, `CHO_XAC_MINH`,
`CAN_DOI_SOAT`; không gồm `THAT_BAI`. Không nhận được kết quả từ cổng → HOAN `CHO_XAC_MINH`,
**không cho hoàn lại** đến khi đối soát xác nhận chưa hoàn (A3, TC15).

### UC14 chốt trả, đổi – Hình 3.18b

Khóa yêu cầu; kiểm tra đã nhận đủ hoặc đã đóng phần thiếu, và chưa có bút toán cùng loại
(`UNIQUE (yeu_cau_huy_tra_id, loai)`). Ghi TRA_HANG hoặc DOI_HANG, giảm nợ, xác định nghĩa vụ hoàn
**trong cùng giao dịch**. Thao tác chốt lặp trả kết quả đã lưu (TC31). Tồn phần Đạt và chi phí Lỗi
SX **đã ghi theo từng phiếu ở UC17**, không ghi lại khi chốt.

### UC18 duyệt kiểm kê

```sql
UPDATE phieu_kiem_ke SET trang_thai = 'DA_DUYET', nguoi_duyet_id = ?
WHERE id = ? AND trang_thai = 'CHO_DUYET';
```

0 dòng → dừng, không điều chỉnh lần hai (A4, TC20). Tồn mới = tồn **hiện tại** + chênh lệch,
không ghi đè. Chênh lệch giảm ảnh hưởng hàng đã giữ: giải phóng phân bổ của đơn bị ảnh hưởng,
đưa đơn về ngoại lệ trong cùng giao dịch (A3, TC19). Làm tồn thực tế âm → chặn, trả phiếu về.

Tạm dừng di chuyển SKU trong lượt đếm (BR11, TC34): yêu cầu nhập, xuất của SKU đang đếm
phải chờ đến khi chốt số đếm. **Không giữ khóa giao dịch CSDL xuyên suốt thao tác đếm thủ công**
(UC18 A2). Gợi ý hiện thực: kiểm tra phiếu kiểm kê đang có lượt đếm mở cho SKU đó trước khi cho
xác nhận phiếu nhập, xuất của SKU; nếu có thì từ chối kèm thông báo chờ.

## 5.4. Quyền truy cập theo chủ sở hữu

Khách chỉ xem dữ liệu của mình (Bảng 1.2). Mở mã đơn của khách khác → từ chối **và ghi nhật ký**
(UC09 A1, TC27). Kiểm tra ở lớp điều khiển dựa trên khách lấy từ phiên đăng nhập, không tin
`khachId` gửi lên từ trình duyệt.

## 5.5. Tham số cấu hình

RPN3 Bảng 1.2 ghi "ngưỡng hạng, chiết khấu, hạn mức, thời hạn giữ hàng, thời hạn đổi trả là
tham số cấu hình". Ngưỡng, chiết khấu, hạn mức, thời hạn nợ nằm ở bảng `chinh_sach_hang` (UC27).
Các tham số còn lại không có bảng trong 31 bảng, nên đặt trong `forme/settings.py`, đọc được từ biến
môi trường để đổi khi demo:

```python
from datetime import timedelta

BANSI = {
    "THOI_HAN_GIU_HANG": timedelta(hours=_env_so("BANSI_GIU_HANG_GIO", 48)),      # BR08
    "THOI_HAN_NGOAI_LE": timedelta(hours=_env_so("BANSI_NGOAI_LE_GIO", 72)),      # BR08
    "THOI_HAN_DOI_TRA": timedelta(days=7),                                        # BR16
    "CHU_KY_TAC_VU_HET_HAN": timedelta(minutes=15),                               # BR08
    "DANG_NHAP_SAI_TOI_DA": 5,                                                    # UC02 A1
    "THOI_GIAN_KHOA_TAM": timedelta(minutes=15),                                  # UC02 A1
    "PHI_VAN_CHUYEN": ...,         # chờ Q1
    "NGUONG_SAP_HET": ...,         # chờ Q7
}
```

Dùng `timedelta`, không dùng số nguyên trần, để không lẫn giờ với phút.

Khi demo có thể đặt `BANSI_GIU_HANG_GIO` và `BANSI_NGOAI_LE_GIO` nhỏ (cho phép số thập phân, ví dụ `0.05`
là 3 phút) để thấy luồng hết hạn. Đây vẫn là thay đổi tham số, đúng tinh thần Bảng 1.2, không phải
chức năng mới.

## 5.6. Quyết định liên bảng và BR11 chốt ở lát 0.2

Người dùng chốt ngày 06/12/2026: không dùng trigger, không bổ sung cột. Các lớp điều khiển phải dùng transaction.atomic và khóa bản ghi liên quan để kiểm tra:

| Quy tắc | Trách nhiệm ở các lát nghiệp vụ |
| --- | --- |
| HOAN phải trỏ tới giao dịch gốc THU | ThanhToanCtrl khóa khoản THU gốc và đối tượng hoàn, kiểm tra loai của giao dịch gốc trước khi ghi; CK của model chỉ kiểm tra FK cần có |
| Giá vốn phải có khi đã kiểm hàng | KhoCtrl/HauBanHangCtrl khóa yêu cầu và các dòng, kiểm tra gia_von_don_vi trước khi chốt kiểm hàng |
| Số lượng yêu cầu không vượt đã mua trừ đã trả | HauBanHangCtrl khóa đơn/dòng gốc và các yêu cầu liên quan, tính lại lượng còn được yêu cầu trong giao dịch |
| Mỗi người dùng đúng một hồ sơ con | TaiKhoanCtrl khóa tài khoản, tạo/cập nhật nguoi_dung và đúng một khach_hang hoặc nhan_vien trong cùng giao dịch; không để tài khoản mồ côi hoặc đồng thời có hai hồ sơ |

BR11: phiếu kiểm kê ở trạng thái NHAP được coi là lượt đếm đang mở, áp dụng cho các SKU trong chi_tiet_kiem_ke. Không thêm cột đánh dấu. KhoCtrl kiểm tra các phiếu NHAP trong giao dịch có khóa khi xác nhận di chuyển hoặc chốt kiểm đếm; phải đồng bộ khóa theo SKU với thao tác mở lượt đếm để tránh chen giữa kiểm tra và ghi tồn. Không giữ transaction mở suốt thao tác đếm thủ công. Chi tiết luồng thực hiện ở lát 6.1; chưa triển khai nghiệp vụ ở 0.2.

## 5.7. Làm tròn chiết khấu tổng đơn (BR03, UC07)

Người dùng chốt ngày 06/12/2026 vì RPN3 chưa quy định: dùng `Decimal`, tính chiết khấu trên
**tổng tiền hàng của đơn**, rồi làm tròn đến đồng bằng `ROUND_HALF_UP`:

```python
tien_chiet_khau = (tien_hang * ty_le_chiet_khau / Decimal("100")).quantize(
    Decimal("1"), rounding=ROUND_HALF_UP
)
tong_thanh_toan = tien_hang - tien_chiet_khau + phi_van_chuyen
```

Không dùng float, không làm tròn chiết khấu từng dòng rồi cộng. UC07 lát 2.3 phải tính và kiểm tra
theo cùng quy tắc này; không gọi hoặc tái sử dụng lệnh nạp dữ liệu mẫu. Ví dụ đã duyệt:
39 × 62.120 = 2.422.680; chiết khấu 3% là 72.680,40 → 72.680; cộng phí 150.000 → 2.500.000 đ.
Chưa suy rộng quy tắc này sang các phép làm tròn khác của trả/đổi hàng.


## 5.8. UC26 – giao dịch phiên bản bảng giá (lát 1.4)

SanPhamGiaSiCtrl.taoPhienBanBangGia giữ select_for_update trên sản phẩm trong transaction: kiểm A1, yêu cầu xác nhận cảnh báo A2, chỉ xóa/thay các bậc cùng ngày còn ở tương lai theo A3, ghi đủ các bậc rồi cập nhật cache SanPham.moq. Không sửa phiên bản đã hiệu lực, không sửa bản chụp giá/chiết khấu của đơn. IntegrityError được bắt sau khi thoát atomic để hoàn tác toàn bộ và trả lỗi tại dòng.

BR02: SanPham.layBacGiaHieuLuc(ngay) chọn ngày max <= ngày tra; datMOQ và layDonGia cùng lấy MOQ/giá từ phiên bản đó. Cache moq không được dùng để kiểm đặt hàng, đặc biệt khi vừa lưu phiên bản tương lai. BR03 chiết khấu sau giá bậc thuộc UC07, chưa thực hiện ở UC26.


## 5.9. UC27 – phiên bản chính sách hạng (lát 1.5)

Quyết định người dùng tại docs/07 7.6: với hạng X, Ngưỡng từ T, ngày D, kiểm T giữa hai Ngưỡng từ hạng kề hiệu lực tại D; Đồng luôn 0. Ngưỡng đến X = Ngưỡng từ hạng cao hơn tại D (Vàng NULL). Nếu cận trên hạng thấp hơn khác T thì tạo kèm một phiên bản cùng D cho hạng đó, chỉ thay cận trên, chép các giá trị còn lại. Các khoảng có cận trên loại trừ.

SanPhamGiaSiCtrl.taoPhienBanChinhSach khóa cả ba HangKhachHang theo pk trong một transaction trước khi đọc phiên bản hiệu lực và ghi X/hạng kèm. Không sửa phiên bản cũ hoặc đơn cũ. Ngày không trước hôm nay, chiết khấu 0–100%, hạn mức/thời hạn nợ không âm; A1 báo trường, lỗi CSDL thoát atomic rồi báo hoàn tác. Màn hình báo rõ tên hạng kèm. chinhSachHieuLuc chọn ngày lớn nhất <= ngày tra, cùng ngày lấy pk lớn nhất để phiên bản kèm có hiệu lực mà không ghi đè lịch sử.

A2 dieuChinhHangThuCong khóa KhachHang, bắt buộc lý do, ghi đúng một LichSuHang có hạng cũ/mới/người thực hiện rồi cập nhật hạng/ngày xét trong cùng transaction. Tác vụ hằng tháng để 4.7; không thay bản chụp chính sách đơn cũ.

## 5.10. UC28 – tài khoản và quyền (lát 1.2)

TaiKhoanCtrl dùng advisory transaction lock 120001 để tuần tự hóa cấp mã NV-xxxxx và kiểm Quản trị viên cuối cùng; khóa dòng NguoiDung đích, kiểm lại quyền người thực hiện trong khóa. Không tự khóa; không gỡ/khóa QTV hoạt động cuối cùng. Ghi cả hồ sơ cha/con trong transaction; trùng tên/email/SĐT báo trường, IntegrityError hoàn tác. Nhật ký ai/sửa ai/vai trò/trạng thái cũ→mới chỉ ghi logs/forme.log sau commit, không chứa mật khẩu/hash.

UC28 A1 đối chiếu UC18/UC21 tại docs/07 7.5–7.6: enum một vai trò không tạo tổ hợp lập/duyệt đồng thời. Ctrl vẫn kiểm đầu vào vai trò kép sai; kiểm khác người lập/duyệt thuộc từng giao dịch UC18/UC21 về sau. Không thêm bảng/cột/quyền kép. Mật khẩu tạm chỉ trả đúng response tạo, chỉ lưu hash và phai_doi_mat_khau=True. Middleware Q8(a) chặn trang ứng dụng tới UC03 cho tới khi đổi thành công, không chặn đăng xuất/tài nguyên static/media.
