# 04. Máy trạng thái

Căn cứ: RPN3 Hình 3.5, 3.6, 3.15, 3.16, 3.19. Bảng chuyển trạng thái dưới đây chép từ hình.
**Không có bước chuyển nào ngoài bảng.** Mọi lệnh đổi trạng thái phải đi qua một phương thức
kiểm tra tập trung trong thực thể (ví dụ `DonHang.chuyenTrangThai(moi, lyDo)`), ném lỗi nếu
cặp (trạng thái cũ, trạng thái mới) không có trong bảng.

Mỗi lần đổi trạng thái đơn ghi một dòng `lich_su_trang_thai_don` (chỉ thêm, không sửa).

## 4.1. DonHang (Hình 3.5)

Bốn trạng thái Chờ thanh toán, Sẵn sàng xuất kho, Đang chuẩn bị hàng, Chờ xử lý ngoại lệ
nằm trong trạng thái tổng hợp **"Chưa vận chuyển"**.

| Từ | Đến | Sự kiện [điều kiện] / hành động | Use Case |
| --- | --- | --- | --- |
| (bắt đầu) | `CHO_THANH_TOAN` | đặt đơn trả trước hợp lệ / giữ hàng 48 giờ | UC07 b9 |
| (bắt đầu) | `SAN_SANG_XUAT` | đặt đơn mua chịu hợp lệ / giữ hàng, tăng cam kết | UC07 b9 |
| `CHO_THANH_TOAN` | `SAN_SANG_XUAT` | thu đủ tổng thanh toán / bỏ hạn giữ hàng | UC08 b6, UC19 b5 |
| `CHO_THANH_TOAN` | `CHO_XU_LY_NGOAI_LE` | hết hạn giữ [chưa thu đủ] / giải phóng hàng giữ, bắt đầu đợt ngoại lệ 72 giờ; lý do `QUA_HAN_GIU` | UC12 b1 (tác vụ định kỳ) |
| `SAN_SANG_XUAT` | `DANG_CHUAN_BI` | kho nhận lệnh xuất | UC16 b1 |
| `DANG_CHUAN_BI` | `CHO_XU_LY_NGOAI_LE` | thiếu hoặc lệch SKU; lý do `THIEU_HANG_KHI_XUAT` | UC16 A1 |
| `CHO_THANH_TOAN`, `SAN_SANG_XUAT` | `CHO_XU_LY_NGOAI_LE` | Kế toán duyệt kiểm kê giảm làm thiếu hàng đang giữ / giải phóng phân bổ SKU bị ảnh hưởng; lý do `DA_TT_THIEU_HANG` (trả trước đã thu đủ) hoặc `THIEU_HANG_KHI_XUAT` (Hình 3.5 không vẽ; theo UC18 A3/TC19, Hình 3.6, docs/07 7.6) | UC18 A3 |
| `CHO_XU_LY_NGOAI_LE` | `SAN_SANG_XUAT` | NV giữ lại đủ hàng [đã thu đủ hoặc mua chịu] | UC12 b4 |
| `CHO_XU_LY_NGOAI_LE` | `SAN_SANG_XUAT` | khách thu đủ [giữ lại đủ hàng] | UC12 A4, UC08 A5 |
| `CHO_XU_LY_NGOAI_LE` | `CHO_THANH_TOAN` | NV giữ lại đủ hàng [chưa thu đủ, chưa từng giữ lại] / hạn giữ mới 48 giờ, dừng thời hạn 72 giờ | UC12 b4 |
| `DANG_CHUAN_BI` | `DA_XUAT` | xuất đủ toàn bộ SKU / giảm tồn thực tế, tồn đã giữ | UC16 b5 |
| `DA_XUAT` | `DANG_GIAO` | bàn giao vận chuyển | UC13 b4 |
| `DA_XUAT` | `DA_HUY` | hủy được duyệt [kho đã hoàn nhập] / đã thu tiền thì NV lập đề nghị hoàn | UC14 b4 |
| `DANG_GIAO` | `DANG_GIAO` | giao lại trên cùng vận đơn | UC13 A2 |
| `DANG_GIAO` | `HOAN_THANH` | giao thành công toàn bộ / ghi doanh thu, giá vốn; mua chịu: tạo khoản phải thu | UC13 b6–7 |
| `DANG_GIAO` | `GIAO_THAT_BAI` | vận chuyển xác nhận hoàn hàng / tạo lệnh nhận hàng hoàn | UC13 A3 |
| `GIAO_THAT_BAI` | `DA_HUY` | kho xác nhận hoàn nhập / giải phóng cam kết; đã thu tiền thì NV lập đề nghị hoàn | UC13 A3, UC17 |
| "Chưa vận chuyển" (mọi trạng thái con) | `DA_HUY` | hủy đơn (khách hủy hoặc NV hủy đơn ngoại lệ) / giải phóng hàng giữ và cam kết; đã thu tiền thì NV lập đề nghị hoàn | UC12 b5, UC14 b3 |
| `CHO_XU_LY_NGOAI_LE` | `DA_HUY` | hết 72 giờ [chưa thu đồng nào] / tự hủy, không phát sinh hoàn tiền | UC12 A5 (tác vụ định kỳ) |
| `HOAN_THANH`, `DA_HUY` | (kết thúc) | | |

Những điều **không có** (RPN3 mục 3.3.4): không có "xuất một phần", không có "giao một phần".
Từ `DANG_GIAO` trở đi đơn **không hủy trực tiếp** được (BR15). Trả hàng sau `HOAN_THANH`
được theo dõi trên `YeuCauHuyTra`, **không đổi trạng thái đơn**.

### Các cột đi kèm trạng thái ngoại lệ (RPN3 Bảng 5.6)

| Cột | Khi nào đổi |
| --- | --- |
| `ly_do_ngoai_le` | Đặt khi vào `CHO_XU_LY_NGOAI_LE`: `QUA_HAN_GIU`, `THIEU_HANG_KHI_XUAT` hoặc `DA_TT_THIEU_HANG` |
| `ngay_vao_ngoai_le` | Đặt khi vào đợt ngoại lệ; **đặt về NULL khi NV giữ lại** (dừng hẳn 72 giờ) |
| `so_lan_giu_lai` | Tăng từ 0 lên 1 khi NV giữ lại đơn chưa thu đủ; `CHECK 0–1` |
| `han_giu_hang` | Đơn trả trước: đặt +48 giờ khi tạo hoặc khi giữ lại; bỏ khi thu đủ |

Đơn đã giữ lại một lần (`so_lan_giu_lai = 1`) hết hạn giữ mới thì vào đợt ngoại lệ mới với
72 giờ mới và **không gia hạn nữa** (UC12 A3, A5). Đơn đã thu một phần hoặc thu đủ **không bị
tự hủy**, hệ thống nhắc NV cho đến khi NV giữ lại hoặc hủy.

### Trạng thái thanh toán `trangThaiTT` (chỉ đơn trả trước)

RPN3 không vẽ biểu đồ riêng, nhưng các bước đặc tả quy định:

| Từ | Đến | Khi nào |
| --- | --- | --- |
| `CHUA_THU` | `THU_MOT_PHAN` | khoản thu thành công nhưng chưa đủ (UC08 b6, UC19 A3) |
| `CHUA_THU`, `THU_MOT_PHAN` | `DA_THU_DU` | tổng thu thành công bằng tổng thanh toán |
| `THU_MOT_PHAN`, `DA_THU_DU` | `DA_HOAN_MOT_PHAN` | có HOAN thành công nhưng chưa hoàn toàn bộ (UC21) |
| `THU_MOT_PHAN`, `DA_THU_DU`, `DA_HOAN_MOT_PHAN` | `DA_HOAN` | hoàn toàn bộ (UC21 điều kiện kết thúc) |

## 4.2. GiuHang (Hình 3.6)

| Từ | Đến | Sự kiện [điều kiện] / hành động |
| --- | --- | --- |
| (bắt đầu) | `DANG_GIU` | `taoDon`, `giuLai` (bản ghi mới) hoặc duyệt yêu cầu đổi (giữ hàng thay thế) [đủ tồn khả dụng] / `tonDaGiu += soLuong`; trả trước: `hetHanLuc = +48 giờ`; mua chịu, hàng thay thế: `hetHanLuc = null` |
| `DANG_GIU` | `DANG_GIU` | đơn thu đủ tổng thanh toán (BR08) / `hetHanLuc = null`, giữ đến khi xuất kho hoặc hủy đơn |
| `DANG_GIU` | `DA_XUAT` | xác nhận phiếu xuất bán hoặc xuất đổi [đủ toàn bộ SKU] / `tonThucTe −= soLuong`, `tonDaGiu −= soLuong` |
| `DANG_GIU` | `DA_GIAI_PHONG` | hết hạn giữ [`hetHanLuc` đã qua, đơn chưa thu đủ] / `tonDaGiu −= soLuong` |
| `DANG_GIU` | `DA_GIAI_PHONG` | hủy đơn; từ chối đổi, chỉ chấp nhận một phần hoặc chuyển sang trả hàng (phần tương ứng); kiểm kê giảm làm thiếu hàng / `tonDaGiu −= soLuong` |
| `DA_XUAT`, `DA_GIAI_PHONG` | (kết thúc) | |

**Bản ghi lịch sử không bao giờ được kích hoạt lại.** Giữ lại sau khi giải phóng phải tạo bản ghi
`DANG_GIU` **mới** (UC12 b4, Hình 3.12 thông điệp `giuLai(hetHanLuc = null)`). Mỗi đơn và SKU
có tối đa một bản ghi `DANG_GIU` (chỉ mục duy nhất có điều kiện, `docs/02` mục 2.4).

## 4.3. GiaoDichThanhToan (Hình 3.15)

| Từ | Đến | Sự kiện [điều kiện] / hành động |
| --- | --- | --- |
| (bắt đầu) | `KHOI_TAO` | tạo giao dịch / chuyển khách sang cổng |
| `KHOI_TAO` | `THANH_CONG` | cổng xác nhận thành công [chữ ký, số tiền hợp lệ] / ghi nhận khoản thu |
| `KHOI_TAO` | `CAN_DOI_SOAT` | sai chữ ký hoặc số tiền |
| `KHOI_TAO` | `CHO_XAC_MINH` | không nhận được kết quả |
| `KHOI_TAO` | `THAT_BAI` | khách hủy hoặc cổng từ chối |
| `CAN_DOI_SOAT` | `THANH_CONG` | Kế toán xác nhận hợp lệ |
| `CAN_DOI_SOAT` | `THAT_BAI` | Kế toán từ chối |
| `CHO_XAC_MINH` | `THANH_CONG` | đối soát xác nhận đã trả |
| `CHO_XAC_MINH` | `THAT_BAI` | đối soát xác nhận chưa trả |
| `THANH_CONG`, `THAT_BAI` | (kết thúc) | |

**Chỉ `THANH_CONG` làm thay đổi đơn hoặc khoản phải thu** (RPN3 mục 3.5.5). Giao dịch ghi thủ
công ở UC19 tạo thẳng ở `THANH_CONG` (Hình 3.14b thông điệp 5 `tao(THU, THANH_CONG, chứng từ)`).

## 4.4. KhoanPhaiThu (Hình 3.16)

| Từ | Đến | Sự kiện [điều kiện] / hành động |
| --- | --- | --- |
| (bắt đầu) | `CHUA_DEN_HAN` | đơn mua chịu giao thành công / ngày đến hạn = ngày giao + thời hạn nợ |
| `CHUA_DEN_HAN` | `CHUA_DEN_HAN` | thu một phần / giảm số dư; trả hàng / giảm số dư tối đa bằng số dư, phần vượt lập đề nghị hoàn |
| `CHUA_DEN_HAN` | `TAT_TOAN` | [số dư = 0] |
| `CHUA_DEN_HAN` | `QUA_HAN` | qua ngày đến hạn [số dư > 0] (tác vụ định kỳ) |
| `QUA_HAN` | `QUA_HAN` | thu một phần hoặc trả hàng / giảm số dư |
| `QUA_HAN` | `TAT_TOAN` | [số dư = 0] |
| `TAT_TOAN` | (kết thúc) | |

Số dư **không bao giờ âm**. Phần trả hàng vượt số dư chuyển thành tiền phải hoàn (BR16).
Thời hạn nợ lấy từ `so_ngay_no` **chụp trên đơn**, không lấy chính sách hiện hành (BR03, TC08).

## 4.5. YeuCauHuyTra (Hình 3.19)

| Từ | Đến | Sự kiện [điều kiện] / hành động |
| --- | --- | --- |
| (bắt đầu) | `CHO_DUYET` | khách gửi yêu cầu [trong hạn quy định] |
| `CHO_DUYET` | `TU_CHOI` | không đủ điều kiện / ghi lý do từ chối |
| `CHO_DUYET` | `DA_DUYET` | NV bán hàng duyệt |
| `DA_DUYET` | `HOAN_TAT` | HUY trước xuất [chưa thu tiền] / giải phóng giữ hàng và cam kết; chuyển đơn sang Đã hủy |
| `DA_DUYET` | `CHO_HOAN_TIEN` | HUY trước xuất [đã thu tiền] / giải phóng giữ, hủy đơn; lập đề nghị hoàn phần còn lại |
| `DA_DUYET` | `CHO_NHAN_HANG` | TRA/DOI hoặc HUY sau xuất (HUY: chưa bàn giao) / tạo lệnh nhận hàng; [DOI] giữ hàng thay thế |
| `CHO_NHAN_HANG` | `CHO_NHAN_HANG` | nhận từng đợt / xác nhận phiếu một lần; cộng dồn phân loại, nhập phần Đạt; ghi HANG_HONG theo phiếu (UC17) |
| `CHO_NHAN_HANG` | `DA_KIEM_HANG` | [TRA/DOI: đủ hoặc đóng thiếu; HUY: đã nhận, xử lý đủ lượng xuất] |
| `DA_KIEM_HANG` | `TU_CHOI` | [TRA/DOI; chấp nhận = 0] / trả lại hàng không nhận; giải phóng hàng giữ đổi |
| `DA_KIEM_HANG` | `DANG_GIAO_DOI` | [DOI; chấp nhận > 0] / xuất đổi, ghi DOI_HANG; lập vận đơn đổi |
| `DA_KIEM_HANG` | (rẽ nhánh) | [HUY hoặc TRA có lượng chấp nhận] / chốt một lần theo UC14: HUY: hủy đơn, giải phóng cam kết; TRA: ghi TRA_HANG, giảm công nợ; xác định tiền phải hoàn |
| `DANG_GIAO_DOI` | `DANG_GIAO_DOI` | thất bại [hẹn lại] / giao lại cùng vận đơn |
| `DANG_GIAO_DOI` | `DANG_GIAO_DOI` | giao thất bại [khách không nhận] / tạo lệnh thu hồi; chờ UC17 |
| `DANG_GIAO_DOI` | `HOAN_TAT` | giao đổi thành công [các nghĩa vụ khác đã xong] |
| `DANG_GIAO_DOI` | (rẽ nhánh) | kho xác nhận thu hồi [giao đổi thất bại; khách không nhận; đã kiểm nhận, xử lý đủ hàng đổi] / TRA_HANG, giảm công nợ; tính tiền phải hoàn |
| (rẽ nhánh) | `CHO_HOAN_TIEN` | [còn tiền phải hoàn] / lập đề nghị |
| (rẽ nhánh) | `HOAN_TAT` | [không còn tiền phải hoàn] |
| `CHO_HOAN_TIEN` | `CHO_HOAN_TIEN` | đề nghị từ chối / lập đề nghị mới; chưa rõ kết quả / đối soát UC21 |
| `CHO_HOAN_TIEN` | `HOAN_TAT` | [đã hoàn đủ nghĩa vụ; mọi việc khác đã xong] |
| `HOAN_TAT`, `TU_CHOI` | (kết thúc) | |

Bốn điều kiện để `HOAN_TAT` (UC14 b7): (a) hàng liên quan đã kiểm nhận, xử lý đủ;
(b) bút toán và điều chỉnh công nợ đã ghi một lần; (c) tổng HOAN thành công của các đề nghị
thuộc yêu cầu bằng nghĩa vụ hoàn đã chốt; (d) đổi hàng: đã giao đổi thành công hoặc thu hồi xong.
Đề nghị bị từ chối **không** làm yêu cầu hoàn tất.

Nhận hàng nhiều đợt **chưa** làm chốt tài chính (RPN3 mục 3.6.3, TC31).
