# Bàn giao phần Người 2 – FORME (BE: vòng đời đơn hàng)

Phạm vi theo bảng phân công: **UC04, 05, 06, 07, 09, 12, 10, 14** · lát **2.1–2.6, 4.4, 5.1, 5.3, 5.4, 5.2 (phần UC14)** ·
TC **01–08, 11, 12, 13, 22–27, 31–33**. Làm tiếp trên mã nguồn `moc-1` của Người 1.

> **Trạng thái: đã viết mã, CHƯA chạy.** Máy dựng bản này không cài được Django/psycopg (không có mạng tải gói),
> nên chưa chạy `manage.py check` hay test. Mọi file Python đã qua `py_compile`. Việc đầu tiên trên máy nhóm:
> ```
> .\.venv\Scripts\python.exe manage.py check
> .\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run   # phải báo No changes detected
> .\.venv\Scripts\python.exe manage.py test tinh_huong
> ```
> Lỗi nào thì sửa theo quy tắc AGENTS.md (tái hiện → nguyên nhân gốc → sửa). PLAN đánh dấu các lát là `[~]`, chưa `[x]`.

## 1. Đã làm

| Lát | Nội dung | Test tự động (`tinh_huong/`) |
| --- | --- | --- |
| 2.1 | KH-02 tìm/lọc/sắp xếp/phân trang; KH-03 bảng giá kèm giá sau CK hạng, lưới màu × size Còn hàng/Sắp hết/Hết hàng, nút Tính tổng | `test_uc04_uc06_san_pham_gio_hang.py` |
| 2.2 | Giỏ theo từng SKU, nhóm theo sản phẩm, MOQ, bậc giá tạm tính, A1–A3; không giữ hàng; số dòng trên menu | như trên |
| 2.3–2.4 | UC07 đúng Hình 3.3: `moFormDatHang`, `lapDonNhap`, `xacNhanDat` (một giao dịch, khóa hồ sơ tín dụng, khóa tồn theo `bien_the_id` tăng dần), `xacNhanChuyenTraTruoc`; A1–A4; tổng đổi → hiển thị lại | `test_uc07_dat_hang.py` – TC01–05, TC08 |
| 2.5 | Hai luồng thật trên PostgreSQL | `test_uc07_dong_thoi.py` – TC06, TC07 |
| 2.6 | KH-05 danh sách lọc trạng thái, chi tiết (dòng, tiền, TT, vận đơn, lịch sử, yêu cầu, giao dịch, hạn giữ còn lại), nút theo trạng thái; đơn khách khác → 403 + nhật ký | `test_uc09_theo_doi_don.py` – TC27 |
| 4.4 | NB-01 Đơn ngoại lệ (thẻ đếm theo lý do, thời hạn còn lại, tồn khả dụng từng SKU), giữ lại (bản ghi GiuHang mới, A2, A3), hủy, hẹn kiểm tra (Q6), lập đề nghị hoàn + danh sách Tiền chờ hoàn (Q2); lệnh `tac_vu_dinh_ky` việc hết hạn giữ hàng và tự hủy 72 giờ | `test_uc12_ngoai_le.py` – TC12, TC13, TC33 |
| 5.1 | UC10 gửi Hủy/Trả/Đổi (ảnh bằng chứng, giới hạn số lượng, A1, A2); UC14 duyệt/từ chối; hủy trước xuất → Đã hủy, đã thu thì lập đề nghị, Chờ hoàn tiền | `test_uc10_uc14_hau_ban_hang.py` – TC11 |
| 5.2 (UC14) | Hủy sau xuất chưa bàn giao: lệnh HOAN_NHAP gắn phiếu xuất gốc; chỉ hủy đơn khi kho xử lý đủ lượng xuất | như trên |
| 5.3 | Trả hàng: lệnh HANG_TRA, nhận nhiều đợt, đóng phần thiếu (A5), chốt một lần TRA_HANG + giảm nợ + nghĩa vụ hoàn (Hình 3.18b) | TC22, TC23, TC26, TC31 |
| 5.4 | Đổi hàng: giữ hàng thay thế, A3 chuyển sang trả / duyệt một phần, chốt DOI_HANG + phiếu xuất đổi + vận đơn đổi, giao đổi thất bại → thu hồi → TRA_HANG | TC24, TC25, TC32 |

Đối chiếu UC → đường dẫn → lớp biên → Ctrl: `docs/03` mục 3.18. Quyết định tạm cần nhóm chốt: `docs/07` mục cuối.

## 2. File đã thêm / sửa

- Mới: `m3_ban_hang/{dieu_khien,views,urls,du_lieu,ma_chung_tu}.py`, `m6_hau_ban_hang/{dieu_khien,views,urls,du_lieu}.py`,
  `tac_vu_dinh_ky/dieu_khien.py`, `tac_vu_dinh_ky/management/commands/tac_vu_dinh_ky.py`,
  9 template (`congkhachhang/kh02…kh05*`, `trangquantri/nb01_*`), 7 file test.
- Sửa (chỉ thêm, không đổi cột/bảng): phương thức thực thể trong `m1/m3/m4/m6 models.py` (tên đúng chương 4),
  `forme/settings.py` thêm `BANSI` (Q1, Q7, BR08), `forme/urls.py` thay 2 trang tạm, `apigateway/menu.py` bật link,
  `apigateway/templatetags/forme.py` thêm `thoi_luong`, `nhan_don`, `static/css/forme.css` thêm lớp giao diện,
  2 test layout cũ (menu nay là link thật), `docs/03`, `docs/07`, `PLAN.md`.

## 3. Điểm nối cho các bạn khác (gọi, không viết lại)

| Ai | Gọi gì | Khi nào |
| --- | --- | --- |
| UC08/UC19 (4.1, 4.2) | `DatHangCtrl().xuLyThuDu(don)` | Trong giao dịch đã khóa đơn, ngay sau khi đặt `trang_thai_tt = DA_THU_DU`. Tự bỏ hạn giữ → Sẵn sàng xuất, hoặc thử giữ lại (UC12 A4, TC12); đơn Đã hủy thì không làm gì (TC13) |
| UC17 (kho) | `HauBanHangCtrl().ketQuaKiemNhan(phieu_nhap_id)` | Sau khi xác nhận một phiếu nhập HANG_TRA/HOAN_NHAP có `yeu_cau_huy_tra`. Kho phải cộng dồn Đạt/Lỗi/Không nhận vào `ChiTietYeuCau` với hàng trả; tự tạo lệnh nhận tiếp nếu còn thiếu |
| UC13 (giao hàng) | `HauBanHangCtrl().ketQuaGiaoDoi(yeu_cau_id, thanh_cong)` | Vận đơn đổi giao thành công / khách không nhận. Cần chặn bàn giao đơn có yêu cầu Hủy đang Chờ nhận hàng |
| UC21 (hoàn tiền) | `HauBanHangCtrl().kiemTraHoanTat(yeu_cau_id)` | Sau mỗi HOAN Thành công của đề nghị có `yeu_cau_huy_tra` |
| Tác vụ 4.1, 4.7 | thêm việc vào `TacVuDinhKy.CAC_VIEC` | Cùng lệnh `tac_vu_dinh_ky` |
| Dùng chung | `tongThuCuaDon`, `tongDeNghiConHieuLuc`, `khoaTon`, `giaiPhongGiuHangCuaDon`, `capMa` trong `m3_ban_hang` | Không viết lại công thức Bảng 5.14 |

Trong test, các bước của người khác được **giả lập** bằng `tinh_huong/ho_tro_nguoi2.py` (ghi đúng cột lát đó sẽ ghi).
Khi các lát 3.x, 4.1, 4.2, 4.5, 5.2 (kho) xong, thay giả lập bằng lời gọi thật và chạy lại.

## 4. Thử nhanh trên trình duyệt (sau `nap_du_lieu_mau`)

1. `cuahangb` → Sản phẩm → Áo thun A → nhập Đen M 50, Trắng M 50 → Tính tổng (100, bậc 110.000) → Thêm vào giỏ.
2. Giỏ hàng → Đặt hàng → Mua chịu → Lập đơn: 11.000.000 / −330.000 / 150.000 / **10.820.000** → Xác nhận → Sẵn sàng xuất kho.
3. Đặt thêm đơn mua chịu lớn hơn 680.000 → báo vượt hạn mức, hỏi chuyển sang trả trước (A2).
4. Đơn trả trước: đặt `BANSI_GIU_HANG_GIO=0.05` (3 phút), chờ rồi `manage.py tac_vu_dinh_ky` → `banhang` thấy ở Đơn ngoại lệ.
5. `cuahangb` → Đơn hàng DH-2610-0110 → Yêu cầu trả hàng 10 áo + ảnh → `banhang` duyệt → (kho UC17) → TRA_HANG 1.067.000 / −700.000 (TC22).
