# 03. Bảng đối chiếu Use Case

File này là **sản phẩm nộp kèm báo cáo**. Giảng viên dùng nó để mở RPN3 và website cạnh nhau.
Mỗi lần thêm hoặc đổi đường dẫn phải cập nhật ở đây.

Căn cứ: RPN3 Bảng 2.1 (29 UC), Bảng 3.1 (lớp biên, điều khiển), Bảng 6.2 (10 màn hình),
Bảng 6.3 (UC → màn hình, tab, hộp thoại), biểu đồ tuần tự chương 3 (tên thông điệp).

Cột "Phương thức Ctrl": tên lấy **đúng thông điệp trên biểu đồ tuần tự** nếu UC có biểu đồ.
Đánh dấu `(bổ sung)` khi RPN3 không có biểu đồ tuần tự cho UC đó; tên bổ sung đặt theo động từ
trong bảng đặc tả và phải ghi vào `docs/07`.

Đường dẫn chia hai khu vực theo Hình 4.3: cổng khách hàng (`/...`) và trang quản trị nội bộ (`/noi-bo/...`).

## 3.1. Module M1 – Tài khoản và người dùng

| UC | Tên | Màn hình | Đường dẫn | Lớp biên | Lớp điều khiển | Phương thức Ctrl |
| --- | --- | --- | --- | --- | --- | --- |
| UC01 | Đăng ký tài khoản | Liên kết Đăng ký từ KH-01 | `GET POST /dang-ky` | `FormDangKy` | `TaiKhoanCtrl` | `dangKy(...)` (bổ sung) |
| UC02 | Đăng nhập | KH-01 | `GET POST /dang-nhap`, `POST /dang-xuat` | `FormDangNhap` | `XacThucCtrl` | `dangNhap(tenDangNhap, matKhau)` – Hình 3.1 thông điệp 4 |
| UC03 | Đổi mật khẩu | Hộp thoại trong menu tài khoản | `GET POST /doi-mat-khau` | `FormDoiMatKhau` | `XacThucCtrl` | `doiMatKhau(cu, moi)` – tên phương thức `NguoiDung.doiMatKhau` ở chương 4 |
| UC28 | Quản lý người dùng và phân quyền | Trang quản trị, tab Người dùng | `GET /noi-bo/quan-tri/nguoi-dung`, `GET POST /noi-bo/quan-tri/nguoi-dung/them`, `GET POST /noi-bo/quan-tri/nguoi-dung/{id}`, `POST /noi-bo/quan-tri/nguoi-dung/{id}/khoa` | `FormNguoiDung` | `TaiKhoanCtrl` | `luuNhanVien(...)`, `khoaTaiKhoan(...)` (bổ sung) |

Ghi chú UC02: "Người dùng có thể nhập tên đăng nhập, email hoặc số điện thoại" (bước 1).
`FormDangNhap` gọi trực tiếp `XacThucCtrl(request).dangNhap(ten_dang_nhap, mat_khau)`
(thông điệp 4). Ctrl gọi `NguoiDung.timTheoTen` (5), `kiemTraKhoa`, `soKhopMatKhau` (7),
`tangSoLanSai` (11) trong transaction có khóa dòng `nguoi_dung`. Nhánh bị khóa đứng trước
nhánh sai mật khẩu; lần sai thứ năm khóa 15 phút và đưa đếm về 0. Thành công đặt đếm về 0,
`taoPhien` và `ghiNhatKy` (14), trả kết quả để view chuyển trang (15–16). Backend
`m1_tai_khoan/xac_thuc.py` khôi phục người dùng từ phiên; nếu gọi authenticate của Django
thì backend cũng chuyển vào Ctrl, không lặp lại nghiệp vụ. `POST /dang-xuat` có CSRF, GET trả 405.
`phai_doi_mat_khau` chỉ xử lý ở lát 1.2.

Ghi chú UC03: nhân viên mới **bắt buộc** đổi mật khẩu ở lần đăng nhập đầu (UC03 mô tả,
UC28 bước 5). Đổi thành công thì **hủy các phiên khác** (UC03 bước 4): trong Django, đổi mật khẩu làm
mã băm phiên của các phiên khác không còn khớp nên chúng tự đăng xuất; gọi `update_session_auth_hash`
để giữ phiên hiện tại.

## 3.2. Module M2 – Hàng hóa và chính sách bán

| UC | Tên | Màn hình | Đường dẫn | Lớp biên | Lớp điều khiển | Phương thức Ctrl |
| --- | --- | --- | --- | --- | --- | --- |
| UC25 | Quản lý danh mục, sản phẩm, biến thể | Trang quản trị, tab Sản phẩm | `GET /noi-bo/quan-tri/san-pham`, `GET POST /noi-bo/quan-tri/san-pham/{id}`, `POST /noi-bo/quan-tri/danh-muc` | `FormSanPham` | `SanPhamGiaSiCtrl` | `luuSanPham(...)`, `luuBienThe(...)`, `ngungBan(...)` (bổ sung) |
| UC26 | Quản lý MOQ và bậc giá sỉ | Trang quản trị, tab Bảng giá | `GET POST /noi-bo/quan-tri/bang-gia/{sanPhamId}` | `FormBangGia` | `SanPhamGiaSiCtrl` | `taoPhienBanBangGia(...)` (bổ sung) |
| UC27 | Quản lý hạng và chính sách khách hàng | NB-04 | `GET POST /noi-bo/quan-tri/chinh-sach-hang`, `POST /noi-bo/quan-tri/chinh-sach-hang/dieu-chinh-hang`, `GET /noi-bo/quan-tri/chinh-sach-hang/lich-su` | `FormChinhSachHang` | `SanPhamGiaSiCtrl` | `taoPhienBanChinhSach(...)`, `dieuChinhHangThuCong(...)` (bổ sung) |

## 3.3. Module M3 – Bán hàng

| UC | Tên | Màn hình | Đường dẫn | Lớp biên | Lớp điều khiển | Phương thức Ctrl |
| --- | --- | --- | --- | --- | --- | --- |
| UC04 | Xem, tìm kiếm sản phẩm | KH-02 | `GET /san-pham` | `FormDanhSachSanPham` | `BanHangCtrl` | `timSanPham(...)` (bổ sung) |
| UC05 | Xem chi tiết sản phẩm | KH-03 | `GET /san-pham/{id}` | `FormChiTietSanPham` | `BanHangCtrl` | `xemChiTiet(...)` (bổ sung) |
| UC06 | Quản lý giỏ hàng | KH-04 | `GET /gio-hang`, `POST /gio-hang/them`, `POST /gio-hang/sua`, `POST /gio-hang/xoa` | `FormGioHang` | `BanHangCtrl` | gọi `GioHang.themDong`, `xoaDong`, `layDong` (tên phương thức thực thể ở chương 4) |
| UC07 | Đặt hàng sỉ | KH-04 | `GET /dat-hang`, `POST /dat-hang/nhap`, `POST /dat-hang/xac-nhan`, `POST /dat-hang/chuyen-tra-truoc` | `FormDatHang` | `DatHangCtrl` | `moFormDatHang(khachId)` (tt 2), `lapDonNhap(khachId, thongTinNhan, hinhThucTT)` (tt 8), `xacNhanDat(donNhap)` (tt 23), `xacNhanChuyenTraTruoc(donNhap)` (tt 43) – Hình 3.3 |
| UC09 | Theo dõi đơn hàng | KH-05 | `GET /don-hang`, `GET /don-hang/{maDon}` | `FormDonHang` | `BanHangCtrl` | `layDonCuaKhach(...)`, `xemChiTietDon(...)` (bổ sung) |
| UC12 | Xử lý đơn ngoại lệ | NB-01 | `GET /noi-bo/ban-hang/ngoai-le`, `GET /noi-bo/ban-hang/ngoai-le/{maDon}`, `POST .../{maDon}/giu-lai`, `POST .../{maDon}/huy` | `FormDonNgoaiLe` | `DatHangCtrl` | `giuLaiHang(...)`, `huyDonNgoaiLe(...)` (bổ sung); bước 1 do `TacVuDinhKy` |

Ghi chú UC07: bốn thông điệp trên ứng với bốn thao tác người dùng ở Hình 3.3. Bước 3–4
(gộp dòng, kiểm MOQ, lấy giá bậc, tính tổng) chạy trong `lapDonNhap`, **chưa** mở giao dịch,
chưa giữ hàng. Bước 6–10 chạy trong `xacNhanDat`, **một giao dịch** (khung critical
thông điệp 24–40). Chi tiết ở `docs/05` mục 5.3.

Ghi chú UC12: bước 2 hiển thị tồn khả dụng từng SKU, tức **bao hàm UC29** (Hình 2.2).
NV chỉ có **hai hành động**: Giữ lại hàng hoặc Hủy đơn (RPN3 mục NB-01). Không thêm nút sửa
số lượng hay đổi hình thức thanh toán (UC12 A1, A2 cấm rõ).

## 3.4. Module M4 – Kho và giao hàng

| UC | Tên | Màn hình | Đường dẫn | Lớp biên | Lớp điều khiển | Phương thức Ctrl |
| --- | --- | --- | --- | --- | --- | --- |
| UC15 | Nhập kho thành phẩm | Tab Nhập thành phẩm | `GET POST /noi-bo/kho/nhap-thanh-pham`, `POST .../{maPhieu}/xac-nhan` | `FormNhapKho` | `KhoCtrl` | `taoPhieuNhap(...)`, `xacNhanNhapKho(...)` (bổ sung) |
| UC16 | Xuất kho theo đơn | NB-02 | `GET /noi-bo/kho/xuat-kho`, `POST .../{donId}/bat-dau`, `POST .../{donId}/xac-nhan` | `FormXuatKho` | `KhoCtrl` | `batDauChuanBi(donId)` (tt 2), `xacNhanXuat(donId, dsQuet)` (tt 6) – Hình 3.9 |
| UC17 | Kiểm tra và nhập lại hàng trả, hàng hoàn | Tab Nhận hàng trả/hoàn | `GET /noi-bo/kho/nhan-hang`, `GET POST /noi-bo/kho/nhan-hang/{maPhieu}` | `FormNhanHangTra` | `KhoCtrl` | `xacNhanPhanLoai()` (tt 2) – Hình 3.18a |
| UC18 | Kiểm kê kho | Tab Kiểm kê | `GET POST /noi-bo/kho/kiem-ke`, `POST .../{id}/bat-dau-dem/{sku}`, `POST .../{id}/chot-dem/{sku}`, `POST .../{id}/gui-duyet`, `POST .../{id}/duyet`, `POST .../{id}/tu-choi` | `FormKiemKe` | `KhoCtrl` | `lapPhieuKiemKe`, `batDauDem`, `chotDem`, `guiDuyet`, `duyetKiemKe`, `tuChoiKiemKe` (bổ sung) |
| UC29 | Tra cứu tồn kho | Tab Tra cứu tồn | `GET /noi-bo/ton-kho`, `GET /noi-bo/ton-kho/{sku}` | `FormTraCuuTon` | `KhoCtrl` | `traCuuTon(...)` (bổ sung) |
| UC13 | Quản lý giao hàng | NB-01 tab Giao hàng | `GET /noi-bo/ban-hang/giao-hang`, `POST .../{donId}/tao-van-don`, `POST .../{donId}/ban-giao`, `POST .../{donId}/cap-nhat-thu-cong`, `POST /tich-hop/van-chuyen/webhook` | `FormGiaoHang`, `VanChuyenAdapter` | `GiaoHangCtrl` | `taoVanDon(donId)` (tt 2), `banGiao(donId)` (tt 10), `capNhatTrangThai(maVanDon, trangThai)` (tt 14) – Hình 3.10 |

Ghi chú phân quyền: `/noi-bo/kho/**` cho vai trò `KHO`; riêng `POST .../kiem-ke/{id}/duyet`
và `.../tu-choi` cho `KE_TOAN` (UC18 tác nhân phụ). `/noi-bo/ton-kho/**` cho cả `KHO` và
`BAN_HANG` (UC29). Giá vốn bình quân chỉ hiện cho `KHO` (UC29 bước 2).

Ghi chú UC16: nút "Xác nhận xuất kho" chỉ mở khi đã quét đủ toàn bộ; nếu không phải chọn
"Báo thiếu hàng" (RPN3 mục NB-02).

Ghi chú UC13: thông điệp 16–19 nằm trong một giao dịch (khung critical Hình 3.10).
Webhook vận chuyển là tác vụ nền (Bảng 6.3), không phải màn hình.

## 3.5. Module M5 – Tài chính và công nợ

| UC | Tên | Màn hình | Đường dẫn | Lớp biên | Lớp điều khiển | Phương thức Ctrl |
| --- | --- | --- | --- | --- | --- | --- |
| UC08 | Thanh toán trực tuyến | KH-05 nút Thanh toán ngay; trang Công nợ nút Trả nợ | `POST /thanh-toan/don/{maDon}`, `POST /thanh-toan/khoan-phai-thu/{id}`, `POST /tich-hop/cong-thanh-toan/ket-qua`, `GET /thanh-toan/quay-ve` | `FormThanhToan`, `CongThanhToanAdapter` | `ThanhToanCtrl` | `taoThanhToan(doiTuong, soTien)` (tt 2), `xuLyKetQua(maThamChieu, soTien, chuKy)` (tt 16) – Hình 3.12 |
| UC11 | Xem công nợ cá nhân | Trang Công nợ của khách | `GET /cong-no` | `FormCongNoCaNhan` | `TaiChinhCongNoCtrl` | `xemCongNoCaNhan(...)` (bổ sung) |
| UC19 | Ghi nhận thanh toán thủ công | NB-03 | `GET /noi-bo/tai-chinh/ghi-thu`, `POST /noi-bo/tai-chinh/ghi-thu` | `FormGhiThu` | `ThanhToanCtrl` | `ghiThu(doiTuong, soTien, maThamChieu)` (tt 2) – Hình 3.14a |
| UC20 | Theo dõi công nợ khách hàng | NB-03 | `GET /noi-bo/tai-chinh/cong-no`, `GET /noi-bo/tai-chinh/cong-no/{khachId}` | `FormCongNo` | `TaiChinhCongNoCtrl` | `theoDoiCongNo(...)` (bổ sung) |
| UC21 | Duyệt và thực hiện hoàn tiền | NB-03 tab Tiền chờ hoàn – Đề nghị hoàn | `GET /noi-bo/tai-chinh/hoan-tien`, `POST .../{id}/duyet`, `POST .../{id}/tu-choi`, `POST .../{id}/thuc-hien` | `FormHoanTien`, `CongThanhToanAdapter` | `ThanhToanCtrl` | `duyetHoanTien`, `tuChoiHoanTien`, `thucHienHoan` (bổ sung) |
| UC22 | Quản lý chi phí | NB-03 tab Chi phí | `GET POST /noi-bo/tai-chinh/chi-phi`, `POST .../{id}/sua`, `POST .../{id}/huy` | `FormChiPhi` | `TaiChinhCongNoCtrl` | `ghiChiPhi(...)`, `suaChiPhi(...)`, `huyChiPhi(...)` (bổ sung) |

Ghi chú UC08: đường dẫn `/tich-hop/cong-thanh-toan/ket-qua` là nơi cổng gửi kết quả có chữ ký
(thông điệp 15 → `CongThanhToanAdapter` → thông điệp 16 `xuLyKetQua`). Không yêu cầu đăng nhập
nhưng bắt buộc xác minh chữ ký.

Ghi chú UC21: người duyệt phải có vai trò `KE_TOAN` **và khác người lập** (A1).
Kiểm tra cả ở `ThanhToanCtrl` lẫn `CHECK` trong CSDL.

## 3.6. Module M6 – Hậu bán hàng

| UC | Tên | Màn hình | Đường dẫn | Lớp biên | Lớp điều khiển | Phương thức Ctrl |
| --- | --- | --- | --- | --- | --- | --- |
| UC10 | Gửi yêu cầu hủy, trả, đổi | KH-05 hộp thoại | `GET POST /don-hang/{maDon}/yeu-cau` | `FormYeuCauHuyTra` | `HauBanHangCtrl` | `guiYeuCau(...)` (bổ sung) |
| UC14 | Xét duyệt yêu cầu hủy, trả, đổi | NB-01 tab Yêu cầu hủy, trả, đổi | `GET /noi-bo/ban-hang/yeu-cau`, `GET .../{maYeuCau}`, `POST .../{maYeuCau}/duyet`, `POST .../{maYeuCau}/tu-choi`, `POST .../{maYeuCau}/dong-phan-thieu`, `POST .../{maYeuCau}/lap-de-nghi-hoan` | `FormXetDuyetYeuCau` | `HauBanHangCtrl` | `duyetYeuCau`, `tuChoiYeuCau`, `dongPhanThieu`, `chotYeuCau`, `lapDeNghiHoanTien` (bổ sung) |

Ghi chú UC14: phần chốt tài chính (Hình 3.18b) được kích hoạt bởi kết quả kiểm nhận từ
`KhoCtrl` (UC17 bước 6) **hoặc** NV chọn "Đóng phần thiếu" (A5). Chốt một lần, thao tác lặp
trả kết quả đã lưu.

## 3.7. Module M7 – Báo cáo quản trị

| UC | Tên | Màn hình | Đường dẫn | Lớp biên | Lớp điều khiển | Phương thức Ctrl |
| --- | --- | --- | --- | --- | --- | --- |
| UC23.1 | Báo cáo doanh thu | Trang Báo cáo | `GET /noi-bo/bao-cao/doanh-thu` | `FormBaoCao` | `BaoCaoCtrl` | `lapBaoCao(...)` |
| UC23.2 | Báo cáo công nợ | Trang Báo cáo | `GET /noi-bo/bao-cao/cong-no` | `FormBaoCao` | `BaoCaoCtrl` | `lapBaoCao(...)` |
| UC23.3 | Báo cáo tồn kho | Trang Báo cáo | `GET /noi-bo/bao-cao/ton-kho` | `FormBaoCao` | `BaoCaoCtrl` | `lapBaoCao(...)` |
| UC23.4 | Báo cáo kết quả kinh doanh | Trang Báo cáo | `GET /noi-bo/bao-cao/ket-qua-kinh-doanh`, `GET .../xuat?dinhDang=xlsx|pdf` | `FormBaoCao` | `BaoCaoCtrl` | `lapBaoCao(tuNgay, denNgay)` (tt 2), xuất file (tt 16) – Hình 3.21 |
| UC24 | Xem Dashboard | NB-05 | `GET /noi-bo/dashboard` | `FormBaoCao` | `BaoCaoCtrl` | `layChiSoDashboard(...)` (bổ sung) |

Phân quyền M7: `KE_TOAN` và `QUAN_TRI` (UC23 "Quản trị viên được xem").

Hình 3.21 vẽ các đối tượng Report UI, Backend API, Reporting Management, Data Access.
RPN3 Bảng 3.1 ánh xạ chúng sang `FormBaoCao` và `BaoCaoCtrl`. Hiện thực theo Bảng 3.1.

## 3.8. Trang chủ theo vai trò (UC02 bước 5)

| Vai trò | Trang chủ sau đăng nhập |
| --- | --- |
| Khách hàng | `/san-pham` (KH-02) |
| `BAN_HANG` | `/noi-bo/ban-hang/ngoai-le` (NB-01) |
| `KHO` | `/noi-bo/kho/xuat-kho` (NB-02) |
| `KE_TOAN` | `/noi-bo/tai-chinh/cong-no` (NB-03) |
| `QUAN_TRI` | `/noi-bo/dashboard` (NB-05) |

Ở lát 0.4, cả năm đường dẫn trên dùng `apigateway.views.FormTrangTam` và
`templates/trang_tam.html`, chỉ tên màn hình, mã lát sẽ làm và nút đăng xuất.
KH-02 thay ở 2.1; NB-01 ở 4.4; NB-02 ở 3.3; NB-03 ở 4.3; NB-05 ở 7.3.
Mixin `VaiTroYeuCau` chặn từng trang; middleware `BaoVeNoiBo` chặn tiền tố `/noi-bo/`:
chưa đăng nhập về `/dang-nhap`, khách hoặc nhân viên sai khu vực nhận 403.

Menu trái khu vực nội bộ chỉ hiện module của vai trò (RPN3 Bảng 6.1). Tầng nghiệp vụ vẫn
kiểm tra quyền, không dựa vào việc ẩn nút (Bảng 4.37 dòng cuối, Bảng 6.4).

## 3.9. Kịch bản demo theo ví dụ xuyên suốt

Chạy theo thứ tự này để tái hiện RPN3 mục 1.1.5 trên web:

1. Quản trị viên kiểm tra Áo thun A có MOQ 50 và ba bậc giá (UC26).
2. NV kho nhập thành phẩm Áo A với giá vốn 70.000 đ (UC15).
3. Cửa hàng B (hạng Bạc) đăng nhập, thêm 50 áo A đen + 50 áo A trắng vào giỏ (UC05, UC06).
   Giỏ báo đạt MOQ 100/50, bậc 110.000 đ.
4. B đặt hàng mua chịu (UC07). Bảng tổng hợp: tiền hàng 11.000.000, chiết khấu Bạc 3% là
   330.000, phí vận chuyển 150.000, tổng 10.820.000. Kiểm hạn mức: 6.000.000 + 2.500.000 +
   10.820.000 = 19.320.000 ≤ 20.000.000, đơn được chấp nhận, đơn `SAN_SANG_XUAT`.
5. Mở UC29 tra cứu tồn: tồn đã giữ của hai SKU tăng 50 mỗi SKU.
6. NV kho xuất kho (UC16). Tồn thực tế và tồn đã giữ cùng giảm. Đơn `DA_XUAT`.
7. NV bán hàng tạo vận đơn, bàn giao (UC13). Đơn `DANG_GIAO`.
8. Ở trang giả lập vận chuyển bấm "Giao thành công". Đơn `HOAN_THANH`; bút toán `BAN_HANG`:
   doanh thu 11.000.000, chiết khấu 330.000, giá vốn 7.000.000; khoản phải thu 10.820.000
   đến hạn sau 15 ngày.
9. Mở UC23.4: doanh thu thuần 10.670.000, lợi nhuận gộp 3.670.000.
10. B trả 10 áo (UC10 → UC14 → UC17). TC22: giảm tiền hàng 1.067.000, đảo giá vốn 700.000,
    không hoàn phí vận chuyển.

Mỗi con số trên phải khớp RPN3 tới từng đồng. Lệch một đồng là lỗi.

## 3.10. Đường dẫn khung kỹ thuật 0.1

`GET /` → `apigateway.views.FormTrangChu` → `templates/trang_chu.html`: trang chủ trống, chỉ logo, không có UC nghiệp vụ, không dùng session/đăng nhập hay CSDL.


## 3.11. Layout lát 0.5

Năm URL trang chủ ở 3.8 giữ nguyên, `trang_tam.html` extends `trangquantri/layout.html`. Khách hàng không nhận menu nội bộ; chờ layout cổng khách hàng 0.6. Menu từ `apigateway/menu.py`, mục chưa có màn hình thật không tạo liên kết; xem docs/08 8.7. Không thêm URL nghiệp vụ. Quyền `/noi-bo/dashboard` gồm `KE_TOAN` và `QUAN_TRI` đúng RPN3 Bảng 6.2/Hình 6.10; trang chủ mặc định của Kế toán vẫn là Công nợ. Q3 không có mục menu hay đường dẫn riêng: danh sách Cần đối soát nằm trong NB-03, trang Ghi nhận thu; bố trí ở 4.2, nối xử lý ở 4.8.


## 3.12. Lát 0.6 – KH-01 và cổng khách hàng

Giữ nguyên URL GET/POST /dang-nhap và POST /dang-xuat. GET /san-pham vẫn là FormTrangTam có kiểm quyền KHACH_HANG, nay dùng `congkhachhang/trang_tam.html` extends `congkhachhang/layout.html`. Các trang tạm nội bộ giữ layout nội bộ. Không thêm URL đăng ký, giỏ hàng, đơn hàng hay công nợ trong lát này; chỉ chuẩn bị menu mờ không link. Thông báo A1 theo Hình 6.1 và ghi chú khóa lần thứ năm của Hình 3.1; mọi câu/số lượt do Ctrl trả. Chi tiết và sai khác đã chốt ở docs/08 8.9, docs/07 7.6.


## 3.13. Lát 1.3 – UC25

`FormSanPham` nhận form/formset, gọi `SanPhamGiaSiCtrl`; quyền QUAN_TRI kiểm cả mixin và Ctrl. Tab Sản phẩm thật được bật; menu Danh mục, sản phẩm là link thật. Từ 1.4, Bảng giá đã bật theo mục 3.14; Người dùng vẫn mờ, không link. Không có form MOQ hoặc chỉnh tồn.

| Phương thức / URL | Thao tác Ctrl | Bước |
| --- | --- | --- |
| GET /noi-bo/quan-tri/san-pham | layTrangSanPham | b1: danh sách sản phẩm và danh mục |
| GET POST /noi-bo/quan-tri/san-pham/them | layFormSanPham, goiYSku, luuSanPham | b1–5: thêm sản phẩm/biến thể |
| GET POST /noi-bo/quan-tri/san-pham/{id} | layFormSanPham, goiYSku, luuSanPham | b1–5: sửa; gợi ý SKU POST chỉ hiển thị, không ghi |
| POST /noi-bo/quan-tri/danh-muc | luuDanhMuc | thêm danh mục |
| POST /noi-bo/quan-tri/danh-muc/{id} | luuDanhMuc | sửa danh mục |
| POST /noi-bo/quan-tri/danh-muc/{id}/xoa | xoaDanhMuc | không cho xóa khi còn sản phẩm |
| POST /noi-bo/quan-tri/san-pham/{id}/xoa | xoaSanPham | A2: chỉ khi chưa phát sinh |
| POST /noi-bo/quan-tri/san-pham/{id}/ngung-ban | ngungBan | A2 |
| POST /noi-bo/quan-tri/san-pham/{id}/bien-the/{bt}/xoa | xoaBienThe | A2: chỉ khi chưa phát sinh |
| POST /noi-bo/quan-tri/san-pham/{id}/bien-the/{bt}/ngung-ban | ngungBan | A2 |

Các URL thao tác đều chỉ POST có CSRF; GET trả 405. Django phục vụ /media/ trong DEBUG cho ảnh đã được Ctrl kiểm định; không phải màn hình nghiệp vụ mới.


## 3.14. Lát 1.4 – UC26 MOQ và bậc giá

Đọc trước khi code: RPN3 Bảng 2.7, đầy đủ b1–4 và A1/A2/A3; Bảng 6.3; BR01–BR03; Bảng 4.11. Các bước đã báo người dùng trước khi triển khai:

| Bước | Hiện thực |
| --- | --- |
| Tiên quyết | QUAN_TRI tại mixin và Ctrl; sản phẩm tồn tại |
| b1 | Hiện phiên bản đang hiệu lực, MOQ từ bậc đầu, phiên bản đã lên lịch và lịch sử chỉ đọc |
| b2 | Nhập MOQ, ngày hiệu lực chung, từng bậc Từ/Đến/Đơn giá |
| b3 / A1 | Bậc đầu = MOQ, các bậc liên tục không chồng lấn, giá > 0, ngày không trước hôm nay; báo đúng dòng, không lưu |
| A2 | Giá bậc sau lớn hơn trước: cảnh báo đúng dòng, không ghi đến khi QTV xác nhận; không cấm giá tăng |
| b4 / A3 | Một transaction có khóa sản phẩm; thay toàn bộ phiên bản đã lên lịch cùng ngày tương lai. Không sửa phiên bản đã hiệu lực. IntegrityError ra lỗi dòng, rollback cả việc thay lịch và cache MOQ |

| URL | Lớp biên / Ctrl |
| --- | --- |
| GET /noi-bo/quan-tri/bang-gia | FormBangGia → SanPhamGiaSiCtrl.layDanhSachBangGia: chọn Giá sỉ của sản phẩm |
| GET /noi-bo/quan-tri/bang-gia/{san_pham_id} | FormBangGia → layBangGia: xem hiện hành, lịch sử và form phiên bản mới |
| POST /noi-bo/quan-tri/bang-gia/{san_pham_id} | FormBangGia → taoPhienBanBangGia: kiểm A1, cảnh báo/xác nhận A2, lưu/thay lịch A3 |

Tên phương thức thực thể dùng lại ở 2.x: `SanPham.datMOQ(tongSoLuong, ngay=None)` và `SanPham.layDonGia(tongSoLuong, ngay)` giữ đúng tên Bảng 4.11. Helper `SanPham.layBacGiaHieuLuc(ngay=None)` chọn một phiên bản có ngày lớn nhất <= ngày tra và trả các bậc cùng ngày, sắp theo Từ; mặc định ngày hôm nay theo TIME_ZONE. MOQ lấy bậc đầu của phiên bản này, không dùng `san_pham.moq` để kiểm. `layDonGia` trả Decimal của khoảng chứa tổng lượng một sản phẩm, không cộng chéo sản phẩm; không có bậc phù hợp thì ValidationError, không tự đặt giá. Chưa tính chiết khấu BR03 hay viết luồng đặt hàng.

`san_pham.moq` lưu bản sao MOQ vừa nhập khi lưu phiên bản (kể cả lên lịch); màn hình hiện hành luôn hiển thị MOQ từ phiên bản đang hiệu lực. Không cần tác vụ cập nhật MOQ theo ngày. Không áp thêm điều kiện giá phải giảm, nhập bậc theo thứ tự hoặc bậc cuối bắt buộc vô hạn. Đơn cũ giữ nguyên bản chụp. Tab Bảng giá/menu MOQ và bậc giá là link thật; các tab khác chưa làm giữ mờ.


## 3.15. Lát 1.1 – UC01/UC03 theo GIAO-VIEC

| URL | Lớp biên → Ctrl | Hiện thực |
| --- | --- | --- |
| GET POST /dang-ky | FormDangKy → TaiKhoanCtrl.dangKy | Đúng tám trường UC01, tạo hồ sơ hạng Đồng và mã KH tự cấp trong transaction; lỗi trường, gợi ý đăng nhập nếu trùng email/SĐT; thành công về /dang-nhap |
| GET POST /doi-mat-khau | FormDoiMatKhau → XacThucCtrl.layFormDoiMatKhau / doiMatKhau(cu,moi,nhap_lai) | Chỉ người đã đăng nhập; hộp thoại trong menu tài khoản cả layout khách và nội bộ. Kiểm cũ, mới đủ mạnh/khác cũ/khớp nhập lại; cập nhật hash và phai_doi_mat_khau=False; giữ phiên hiện tại, phiên khác mất hiệu lực |

Menu tài khoản dùng details/summary của HTML, nút Đổi mật khẩu mở dialog; GET /doi-mat-khau và lỗi POST tự mở dialog bằng JS chỉ thao tác giao diện, không gọi nghiệp vụ ngầm. Các POST có CSRF. Link Đăng ký khách sỉ KH-01 đã bật thật. Hai câu hỏi UC27 đã được chốt trong GIAO-VIEC lượt tiếp theo; hiện thực tại 3.16. Không làm tác vụ định kỳ trong phần này.


## 3.16. Lát 1.5 – UC27 chính sách hạng

- b1 FormChinhSachHang gọi layChinhSachHang: bảng Đồng/Bạc/Vàng đúng sáu cột Hình 6.9, phiên bản hôm nay; Đồng ghi Trả trước.
- b2 form Ngưỡng từ, Chiết khấu (%), Hạn mức, Thời hạn nợ (ngày), Hiệu lực từ; b3/A1 Ctrl kiểm ngưỡng liên tục/không chồng lấn, Đồng 0, tỷ lệ 0–100%, hạn mức không âm, ngày >= hôm nay; b4 taoPhienBanChinhSach tạo dòng mới và hạng kèm theo docs/07 7.6, một transaction, không sửa đơn cũ.
- b5 nút Xem lịch sử xét hạng → GET /noi-bo/quan-tri/chinh-sach-hang/lich-su, layLichSuXetHang; chưa làm tác vụ 4.7.
- A2 POST /noi-bo/quan-tri/chinh-sach-hang/dieu-chinh-hang → dieuChinhHangThuCong(khach_hang_id, hang_moi_id, ly_do), lý do bắt buộc và một lịch sử. GET/POST chính sách theo bảng UC27; chỉ QUAN_TRI, CSRF mọi POST, menu bật thật.
- HangKhachHang.chinhSachHieuLuc(ngay) giữ tên Bảng 4.7, phiên bản max ngày <= ngày tra; cùng ngày dòng pk lớn hơn thắng, append-only.

## 3.17. Lát 1.2 – UC28 người dùng và Q8(a)

FormNguoiDung: GET danh sách có đúng hai bộ lọc Vai trò/Trạng thái và cả nhân viên/khách; GET POST /noi-bo/quan-tri/nguoi-dung/them tạo nhân viên; GET POST /noi-bo/quan-tri/nguoi-dung/{id} sửa thông tin, vai trò nhân viên hoặc trạng thái; POST .../{id}/khoa khóa/mở khóa. Không có xóa. Chỉ QUAN_TRI cả mixin và Ctrl. Tab Người dùng/menu Người dùng, phân quyền bật link thật.

b2–5 TaiKhoanCtrl.luuNhanVien(du_lieu, nguoi_dung_id=None), khoaTaiKhoan(nguoi_dung_id, khoa=True); helper layDanhSachNguoiDung/layFormNguoiDung chỉ đọc dữ liệu biểu diễn. Tách nhiệm A1 theo docs/07 7.5/7.6; A2 chặn tự khóa/gỡ QTV hoạt động cuối cùng. Nhân viên mới tự cấp mã NV-xxxxx, mật khẩu tạm ngẫu nhiên xuất hiện đúng response tạo thành công no-store, không vào session/messages/log; CSDL lưu hash, bật phai_doi_mat_khau.

UC02 đăng nhập thành công có cờ Q8(a) chuyển thẳng /doi-mat-khau. Middleware BatBuocDoiMatKhau trước BaoVeNoiBo đưa mọi trang ứng dụng về UC03 cho tới khi đổi; cho UC03/đăng xuất và static/media đi qua. UC03 sẵn có kiểm mật khẩu/đặt False/giữ phiên hiện tại/hủy hiệu lực phiên khác. Nhật ký UC28 logs/forme.log sau commit có actor/subject id, vai trò/trạng thái cũ→mới, không mật khẩu/hash.


## 3.18. Người 2 – lát 2.1–2.6, 4.4, 5.1–5.4 (phần UC14) – chờ nghiệm thu

| UC | Đường dẫn | Lớp biên | Ctrl.phương thức | Bước |
| --- | --- | --- | --- | --- |
| UC04 | `GET /san-pham` | `FormDanhSachSanPham` | `BanHangCtrl.timSanPham` | b1–4, A1; lọc từ khóa/danh mục/màu/size/khoảng giá (giá bậc thấp nhất), sắp xếp, 12 thẻ/trang |
| UC05 | `GET /san-pham/{id}`, `POST /san-pham/{id}` (chỉ tính tổng, không ghi) | `FormChiTietSanPham` | `BanHangCtrl.xemChiTiet` | b1–4, A1; lưới màu × size Còn hàng/Sắp hết/Hết hàng (Q7) |
| UC06 | `GET /gio-hang`, `POST /gio-hang/them|sua|xoa` | `FormGioHang` | `BanHangCtrl.layGioHang/themVaoGio/suaGio/xoaKhoiGio` → `GioHang.themDong/xoaDong/layDong` | b1–5, A1–A3 |
| UC07 | `GET /dat-hang` | `FormDatHang` | `DatHangCtrl.moFormDatHang` | tt 2–5 |
| UC07 | `POST /dat-hang/nhap` | `FormDatHang` | `DatHangCtrl.lapDonNhap` | tt 8–21, A1 (tt 15) |
| UC07 | `POST /dat-hang/xac-nhan` | `FormDatHang` | `DatHangCtrl.xacNhanDat` | tt 23–40, A2, A3, A4 |
| UC07 | `POST /dat-hang/chuyen-tra-truoc` | `FormDatHang` | `DatHangCtrl.xacNhanChuyenTraTruoc` | tt 41–43 |
| UC09 | `GET /don-hang`, `GET /don-hang/{maDon}` (`?tab=lich_su`) | `FormDonHang` | `BanHangCtrl.layDonCuaKhach/xemChiTietDon` | b1–4, A1 (403 + nhật ký) |
| UC12 | `GET /noi-bo/ban-hang/ngoai-le`, `GET .../{maDon}` | `FormDonNgoaiLe` | `DatHangCtrl.layDonNgoaiLe/xemDonNgoaiLe` | b2; danh sách Tiền chờ hoàn chỉ đọc (Q2) |
| UC12 | `POST .../{maDon}/giu-lai` | `FormDonNgoaiLe` | `DatHangCtrl.giuLaiHang` | b4, A2, A3 |
| UC12 | `POST .../{maDon}/huy` | `FormDonNgoaiLe` | `DatHangCtrl.huyDonNgoaiLe` | b5 |
| UC12 | `POST .../{maDon}/hen-kiem-tra` | `FormDonNgoaiLe` | `DatHangCtrl.henKiemTraLai` | A1, Q6 |
| UC12 | `POST .../{maDon}/lap-de-nghi-hoan` | `FormDonNgoaiLe` | `DatHangCtrl.lapDeNghiHoanTien` | b5, Q2 (đơn đã hủy) |
| UC12 b1, A5 | lệnh `tac_vu_dinh_ky --viec het_han_giu_hang` | – | `TacVuDinhKy.hetHanGiuHang/tuHuyQuaHanNgoaiLe` | BR08 |
| UC12 A4 | điểm nối cho UC08/UC19 | – | `DatHangCtrl.xuLyThuDu(don)` | TC12 |
| UC10 | `GET POST /don-hang/{maDon}/yeu-cau` | `FormYeuCauHuyTra` | `HauBanHangCtrl.layFormYeuCau/guiYeuCau` | b1–5, A1, A2 |
| UC14 | `GET /noi-bo/ban-hang/yeu-cau`, `GET .../{maYeuCau}` | `FormXetDuyetYeuCau` | `HauBanHangCtrl.layDanhSachYeuCau/xemYeuCau` | b1 |
| UC14 | `POST .../{maYeuCau}/duyet` | `FormXetDuyetYeuCau` | `HauBanHangCtrl.duyetYeuCau` | b2–6, A3 (duyệt một phần) |
| UC14 | `POST .../{maYeuCau}/tu-choi` | `FormXetDuyetYeuCau` | `HauBanHangCtrl.tuChoiYeuCau` | A1 |
| UC14 | `POST .../{maYeuCau}/chuyen-sang-tra` | `FormXetDuyetYeuCau` | `HauBanHangCtrl.chuyenSangTra` | A3 |
| UC14 | `POST .../{maYeuCau}/dong-phan-thieu` | `FormXetDuyetYeuCau` | `HauBanHangCtrl.dongPhanThieu` | A5 |
| UC14 | `POST .../{maYeuCau}/chot` | `FormXetDuyetYeuCau` | `HauBanHangCtrl.chotYeuCau` | Hình 3.18b (lặp trả kết quả đã lưu) |
| UC14 | `POST .../{maYeuCau}/lap-de-nghi-hoan` | `FormXetDuyetYeuCau` | `HauBanHangCtrl.lapDeNghiHoanTien` | b7 (đề nghị bị từ chối → lập lại) |
| UC14 ← UC17 | điểm nối cho KhoCtrl | – | `HauBanHangCtrl.ketQuaKiemNhan(phieu_nhap_id)` | UC17 b6, Hình 3.18a ref → 3.18b |
| UC14 ← UC13 | điểm nối cho GiaoHangCtrl | – | `HauBanHangCtrl.ketQuaGiaoDoi(yeu_cau_id, thanh_cong)` | b6, A4 |
| UC14 ← UC21 | điểm nối cho ThanhToanCtrl | – | `HauBanHangCtrl.kiemTraHoanTat(yeu_cau_id)` | b7 (c) |

Phương thức thực thể dùng tên chương 4: `KhachHang.tinhDuNo/tinhCamKet/coNoQuaHan/hanMucConLai/layThongTinNhanHang/layHangVaChinhSach` (Bảng 4.5), `TonKho.tonKhaDung/giu/giaiPhong/xuat` (Bảng 4.14), `GioHang.themDong/xoaDong/layDong/xoaHet` (Bảng 4.15), `DonHang.chuyenTrangThai/layTongThanhToan/capNhatTT/capNhatLyDo/huy` (Bảng 4.17), `GiuHang.kiemTraConHieuLuc/xacNhanXuat/giaiPhong/boHanGiu` (Bảng 4.19), `YeuCauHuyTra.kiemTraThoiHan/duyet/tuChoi/tinhGiaTriTra/hoanTat` (Bảng 4.32), `ChiTietYeuCau.giaTriGiaVonDao/giaTriHangHong` (Bảng 4.33), `DeNghiHoanTien.tao` (Bảng 4.34).

Menu: Sản phẩm, Giỏ hàng (kèm số dòng), Đơn hàng của tôi; NB-01 Đơn ngoại lệ, Yêu cầu hủy/trả/đổi là link thật. Tab Giao hàng (3.4) và Công nợ khách (4.3) vẫn mờ.
