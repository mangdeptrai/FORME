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
| UC07 | Đặt hàng sỉ | KH-04 | `GET /dat-hang`, `POST /dat-hang/nhap`, `GET POST /dat-hang/xac-nhan`, `POST /dat-hang/chuyen-tra-truoc`, `GET /dat-hang/thanh-cong/{id}` | `FormDatHang` | `DatHangCtrl` | `moFormDatHang(khachId)` (tt 2), `lapDonNhap(khachId, thongTinNhan, hinhThucTT)` (tt 8), `xacNhanDat(donNhap)` (tt 23), `xacNhanChuyenTraTruoc(donNhap)` (tt 43) – Hình 3.3 |
| UC09 | Theo dõi đơn hàng | KH-05 | `GET /don-hang`, `GET /don-hang/{maDon}` | `FormDonHang` | `BanHangCtrl` | `layDonCuaKhach(...)`, `xemChiTietDon(...)` (bổ sung) |
| UC12 | Xử lý đơn ngoại lệ | NB-01 | `GET /noi-bo/ban-hang/ngoai-le`, `GET /noi-bo/ban-hang/ngoai-le/{maDon}`, `POST .../{maDon}/giu-lai`, `POST .../{maDon}/huy`, `POST .../{maDon}/lap-de-nghi-hoan` (Q2) | `FormDonNgoaiLe` | `DatHangCtrl` | `giuLaiHang(maDon, ngayHen)`, `huyDonNgoaiLe(maDon, lyDo)`, `lapDeNghiHoanTien(maDon, soTien, nguonPhatSinh)` (bổ sung); bước 1, A5 do `TacVuDinhKy` (`hetHanGiuHang`, `hetHanNgoaiLe`) |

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
| UC15 | Nhập kho thành phẩm | Tab Nhập thành phẩm | `GET /noi-bo/kho/nhap-thanh-pham`, `POST .../tao`, `GET .../{maPhieu}`, `POST .../{maPhieu}/xac-nhan` | `FormNhapKho` | `KhoCtrl` | `taoPhieuNhap(...)`, `xacNhanNhapKho(...)` (bổ sung) |
| UC16 | Xuất kho theo đơn | NB-02 | `GET /noi-bo/kho/xuat-kho`, `GET .../{donId}`, `POST .../{donId}/bat-dau`, `POST .../{donId}/quet`, `POST .../{donId}/xac-nhan` | `FormXuatKho` | `KhoCtrl` | `batDauChuanBi(donId)` (tt 2), `xacNhanXuat(donId, dsQuet)` (tt 6) – Hình 3.9 |
| UC17 | Kiểm tra và nhập lại hàng trả, hàng hoàn | Tab Nhận hàng trả/hoàn | `GET /noi-bo/kho/nhan-hang`, `GET POST /noi-bo/kho/nhan-hang/{maPhieu}` | `FormNhanHangTra` | `KhoCtrl` | `xacNhanPhanLoai()` (tt 2) – Hình 3.18a |
| UC18 | Kiểm kê kho | NB-02 tab Kiểm kê (NV kho; Kế toán duyệt trên cùng tab, menu Kế toán "Kiểm kê") | `GET POST /noi-bo/kho/kiem-ke` (lập phiếu + bắt đầu đếm), `GET /noi-bo/kho/kiem-ke/{ma}`, `POST .../{ma}/dem-lai`, `POST .../{ma}/chot-dem` (chốt + gửi duyệt), `POST .../{ma}/duyet`, `POST .../{ma}/tu-choi` (Kế toán); `/noi-bo/tai-chinh/kiem-ke[/{ma}]` 302 về tab | `FormKiemKe` | `KhoCtrl` | `layTrangKiemKe`, `lapPhieuKiemKe`, `demLai`, `chotDem`, `duyetKiemKe` (gọi `PhieuKiemKe.duyet`, `tinhChenhLech`, `TonKho.nhap`, `TonKho.dieuChinhGiam`, `_giaiPhongDoKiemKe` A3), `tuChoiKiemKe` (bổ sung, lát 6.1–6.2) |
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
| UC08 | Thanh toán trực tuyến | KH-05 nút Thanh toán ngay; trang Công nợ nút Trả nợ | `POST /thanh-toan/don/{maDon}`, `POST /thanh-toan/khoan-phai-thu/{id}`, `POST /tich-hop/cong-thanh-toan/ket-qua`, `GET /thanh-toan/quay-ve` | `FormThanhToan`, `CongThanhToanAdapter` | `ThanhToanCtrl` | `taoThanhToan(doiTuong, soTien)` (tt 2), `xuLyKetQua(maThamChieu, soTien, chuKy)` (tt 16), `layKetQua(maGiaoDich)` (tt 39) – Hình 3.12 |
| UC11 | Xem công nợ cá nhân | Trang Công nợ của khách | `GET /cong-no` | `FormCongNoCaNhan` | `TaiChinhCongNoCtrl` | `xemCongNoCaNhan()` (bổ sung); nút Trả nợ -> UC08 |
| UC19 | Ghi nhận thanh toán thủ công | NB-03 | `GET /noi-bo/tai-chinh/ghi-thu`, `POST /noi-bo/tai-chinh/ghi-thu` | `FormGhiThu` | `ThanhToanCtrl` | `ghiThu(doiTuong, soTien, maThamChieu)` (tt 2) – Hình 3.14a |
| UC20 | Theo dõi công nợ khách hàng | NB-03 | `GET /noi-bo/tai-chinh/cong-no`, `GET /noi-bo/tai-chinh/cong-no/{khachId}?loc=&thang=&nam=`, `GET /noi-bo/tai-chinh/cong-no/{khachId}/nhac-no?loc=&thang=&nam=` | `FormCongNo` | `TaiChinhCongNoCtrl` | `theoDoiCongNo(khachId, boLoc, thang, nam)`, `kyCongNo(thang, nam)`, `xuatNhacNo(khachId, boLoc, thang, nam)` (bổ sung) |
| UC21 | Duyệt và thực hiện hoàn tiền | NB-03 tab Tiền chờ hoàn – Đề nghị hoàn | `GET /noi-bo/tai-chinh/hoan-tien`, `GET .../{id}`, `POST .../{id}/duyet`, `POST .../{id}/tu-choi`, `POST .../{id}/thuc-hien` | `FormHoanTien`, `CongThanhToanAdapter` | `ThanhToanCtrl` | `duyetHoanTien`, `tuChoiHoanTien`, `thucHienHoan` (bổ sung) |
| UC22 | Quản lý chi phí | NB-03 tab Chi phí | `GET POST /noi-bo/tai-chinh/chi-phi`, `GET POST .../{id}/sua`, `GET POST .../{id}/huy` | `FormChiPhi` | `TaiChinhCongNoCtrl` | `ghiChiPhi(...)`, `suaChiPhi(...)`, `huyChiPhi(...)` (bổ sung) |

Ghi chú UC08: đường dẫn `/tich-hop/cong-thanh-toan/ket-qua` là nơi cổng gửi kết quả có chữ ký
(thông điệp 15 → `CongThanhToanAdapter` → thông điệp 16 `xuLyKetQua`). Không yêu cầu đăng nhập
nhưng bắt buộc xác minh chữ ký.

Ghi chú UC21: người duyệt phải có vai trò `KE_TOAN` **và khác người lập** (A1).
Kiểm tra cả ở `ThanhToanCtrl` lẫn `CHECK` trong CSDL.

## 3.6. Module M6 – Hậu bán hàng

| UC | Tên | Màn hình | Đường dẫn | Lớp biên | Lớp điều khiển | Phương thức Ctrl |
| --- | --- | --- | --- | --- | --- | --- |
| UC10 | Gửi yêu cầu hủy, trả, đổi | KH-05 hộp thoại | `GET POST /don-hang/{maDon}/yeu-cau` | `FormYeuCauHuyTra` | `HauBanHangCtrl` | `guiYeuCau(...)` (bổ sung) |
| UC14 | Xét duyệt yêu cầu hủy, trả, đổi | NB-01 tab Yêu cầu hủy, trả, đổi | `GET /noi-bo/ban-hang/yeu-cau`, `GET .../{maYeuCau}`, `POST .../{maYeuCau}/duyet`, `POST .../{maYeuCau}/tu-choi`, `POST .../{maYeuCau}/dong-phan-thieu`, `POST .../{maYeuCau}/lap-de-nghi-hoan` | `FormXetDuyetYeuCau` | `HauBanHangCtrl` | `duyetYeuCau`, `tuChoiYeuCau`, `dongPhanThieu`, `chotTraHang`, `chotDoiHang`, `chotThuHoiDoi` (Hình 3.18b chốt tài chính), `lapDeNghiHoanTien` (bổ sung) |

Ghi chú UC14: phần chốt tài chính (Hình 3.18b) được kích hoạt bởi kết quả kiểm nhận từ
`KhoCtrl` (UC17 bước 6) **hoặc** NV chọn "Đóng phần thiếu" (A5). Chốt một lần, thao tác lặp
trả kết quả đã lưu.

## 3.7. Module M7 – Báo cáo quản trị

| UC | Tên | Màn hình | Đường dẫn | Lớp biên | Lớp điều khiển | Phương thức Ctrl |
| --- | --- | --- | --- | --- | --- | --- |
| UC23.1 | Báo cáo doanh thu | Trang Báo cáo | `GET /noi-bo/bao-cao/doanh-thu`, `GET .../xuat?dinhDang=xlsx\|pdf` | `FormBaoCao` | `BaoCaoCtrl` | `lapBaoCao(loai, thamSo)`, `xuatBaoCao(loai, thamSo, dinhDang)` (lát 7.1) |
| UC23.2 | Báo cáo công nợ | Trang Báo cáo | `GET /noi-bo/bao-cao/cong-no`, `GET .../xuat?dinhDang=xlsx\|pdf` | `FormBaoCao` | `BaoCaoCtrl` | `lapBaoCao(loai, thamSo)`, `xuatBaoCao(...)` (lát 7.1) |
| UC23.3 | Báo cáo tồn kho | Trang Báo cáo | `GET /noi-bo/bao-cao/ton-kho`, `GET .../xuat?dinhDang=xlsx\|pdf` | `FormBaoCao` | `BaoCaoCtrl` | `lapBaoCao(loai, thamSo)`, `xuatBaoCao(...)` (lát 7.1) |
| UC23.4 | Báo cáo kết quả kinh doanh | Trang Báo cáo | `GET /noi-bo/bao-cao/ket-qua-kinh-doanh`, `GET .../xuat?dinhDang=xlsx|pdf` | `FormBaoCao` | `BaoCaoCtrl` | `lapBaoCao(loai, thamSo)` (tt 2) → `xuLyLapBaoCao` → `layDuLieuBaoCao` → `kiemTraDuLieu` → `tinhDoanhThuVaLoiNhuan` (tt 3–9); `xuatBaoCao` → `taoFileBaoCao` (tt 17–18) – Hình 3.21 (lát 7.2) |
| UC24 | Xem Dashboard | NB-05 | `GET /noi-bo/dashboard?loai_ky=&so_ky=&nam=` | `FormBaoCao` | `BaoCaoCtrl` | `layChiSoDashboard(loaiKy, nam, soKy)` (bổ sung, lát 7.3): gọi lại `lapBaoCao` của UC23.1–23.4 |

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

`GET /` → `apigateway.views.FormTrangChu`. Từ lát 8 (09/12/2026): chưa đăng nhập → 302 `/dang-nhap` (KH-01); đã đăng nhập → 302 tới đúng trang đích `FormDangNhap` dùng cho vai trò (hàm chung `trang_dich_theo_vai_tro`, bảng `TRANG_CHU` mục 3.8; phải đổi mật khẩu → `/doi-mat-khau`). Logo FORME ở hai layout trỏ về `/`. `templates/trang_chu.html` không còn dùng (NOTES "Mã thừa có thể dọn").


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
- b5 nút Xem lịch sử xét hạng → GET /noi-bo/quan-tri/chinh-sach-hang/lich-su, layLichSuXetHang; tác vụ xét hạng ở lát 4.7.
- A2 POST /noi-bo/quan-tri/chinh-sach-hang/dieu-chinh-hang → dieuChinhHangThuCong(khach_hang_id, hang_moi_id, ly_do), lý do bắt buộc và một lịch sử. GET/POST chính sách theo bảng UC27; chỉ QUAN_TRI, CSRF mọi POST, menu bật thật.
- HangKhachHang.chinhSachHieuLuc(ngay) giữ tên Bảng 4.7, phiên bản max ngày <= ngày tra; cùng ngày dòng pk lớn hơn thắng, append-only.

## 3.17. Lát 1.2 – UC28 người dùng và Q8(a)

FormNguoiDung: GET danh sách có đúng hai bộ lọc Vai trò/Trạng thái và cả nhân viên/khách; GET POST /noi-bo/quan-tri/nguoi-dung/them tạo nhân viên; GET POST /noi-bo/quan-tri/nguoi-dung/{id} sửa thông tin, vai trò nhân viên hoặc trạng thái; POST .../{id}/khoa khóa/mở khóa. Không có xóa. Chỉ QUAN_TRI cả mixin và Ctrl. Tab Người dùng/menu Người dùng, phân quyền bật link thật.

b2–5 TaiKhoanCtrl.luuNhanVien(du_lieu, nguoi_dung_id=None), khoaTaiKhoan(nguoi_dung_id, khoa=True); helper layDanhSachNguoiDung/layFormNguoiDung chỉ đọc dữ liệu biểu diễn. Tách nhiệm A1 theo docs/07 7.5/7.6; A2 chặn tự khóa/gỡ QTV hoạt động cuối cùng. Nhân viên mới tự cấp mã NV-xxxxx, mật khẩu tạm ngẫu nhiên xuất hiện đúng response tạo thành công no-store, không vào session/messages/log; CSDL lưu hash, bật phai_doi_mat_khau.

UC02 đăng nhập thành công có cờ Q8(a) chuyển thẳng /doi-mat-khau. Middleware BatBuocDoiMatKhau trước BaoVeNoiBo đưa mọi trang ứng dụng về UC03 cho tới khi đổi; cho UC03/đăng xuất và static/media đi qua. UC03 sẵn có kiểm mật khẩu/đặt False/giữ phiên hiện tại/hủy hiệu lực phiên khác. Nhật ký UC28 logs/forme.log sau commit có actor/subject id, vai trò/trạng thái cũ→mới, không mật khẩu/hash.


## 3.18. Lát 2.1/2.2 – UC04–UC06 (chưa commit)

Giữ đúng các đường dẫn UC04–UC06 ở bảng 3.3, hiện thực bởi m3_ban_hang.urls/views. /san-pham thay KH-02 tạm bằng FormDanhSachSanPham; /san-pham/{id} là FormChiTietSanPham; FormGioHang phục vụ GET /gio-hang và chỉ POST /gio-hang/{them,sua,xoa}. Chỉ KHACH_HANG ở mixin và BanHangCtrl. Chưa có UC07: Đặt hàng chỉ là nút disabled ghi lát 2.3.

| Luồng | Phương thức / hành vi |
| --- | --- |
| UC04 b1–5/A1 | BanHangCtrl.timSanPham(du_lieu), helper layBoLoc: sản phẩm Đang bán có biến thể Đang bán khớp cùng màu/kích thước; từ khóa tên/mã, danh mục, khoảng giá hiển thị. layBacGiaHieuLuc chọn đúng một phiên bản hôm nay, thẻ lấy MOQ bậc đầu và giá nhỏ nhất; không dùng cache moq. Hình 6.2 chỉ có Mới nhất: id giảm (bảng không ngày tạo); 8 thẻ/trang như lưới hình, không thêm cách sắp xếp khác. Rỗng gợi ý bỏ bớt lọc. |
| UC05 b1–2/A1 | xemChiTiet(san_pham_id): mô tả/ảnh/MOQ/bậc giá, chiết khấu hạng qua chinhSachHieuLuc; ngừng bán hoặc chưa có giá thì thông báo về danh sách. Bảng giá sau CK tính Decimal ROUND_HALF_UP; chỉ là minh họa đơn vị, UC07 vẫn làm tròn CK tổng đơn theo docs/05 5.7. |
| UC05 b3–4 | Lưới màu × size chỉ nhận DTO nhãn, không nhận số tồn; biến thể Ngừng bán không có ô nhập. Q7 None = sắp hết khi 0 < khả dụng < MOQ hiện hành. Nhập các ô muốn chọn rồi Thêm vào giỏ; không dùng JS tính nghiệp vụ. Ô trống = không chọn, số 0/-1/1.5 = A1. |
| UC06 b1–2 | themGioHang(san_pham_id,cac_dong) khóa khách, sản phẩm/biến thể và kiểm lại đang bán; tạo giỏ khi cần; gọi GioHang.themDong(bienThe,soLuong) cộng dồn, cập nhật updated_at. |
| UC06 b3/A2/A3 | layGioHang(): GioHang.layDong(), nhóm theo sản phẩm, cộng biến thể để chọn bậc. Chưa MOQ để giá/thành tiền — đúng Hình 6.4, cảnh báo thiếu N; ngừng bán đánh dấu/yêu cầu xóa. Tổng chỉ gồm nhóm tính được giá và ghi rõ nhóm chưa tính. Không có thanh toán/hạn mức/phí/người nhận. |
| UC06 b4/A1 | suaDongGioHang(dong_id,so_luong), xoaDongGioHang(dong_id): Ctrl kiểm sở hữu và giao dịch, xóa qua GioHang.xoaDong(bienThe); số lượng lỗi giữ nguyên giỏ. POST có CSRF; id dòng của khách khác trả 403. |

GioHang.themDong/xoaDong/layDong đúng Bảng 4.15; chưa cần xoaHet của UC07. Mọi tính giá/MOQ và cập nhật ở Ctrl/model, view chỉ form và hiển thị. Không ghi/giữ hàng khi thêm/sửa/xóa giỏ. Thanh trên bật Sản phẩm/Giỏ hàng, đếm Giỏ hàng (N) theo số dòng đúng khách, không tạo giỏ khi chỉ GET.


## 3.19. Lát 2.3/2.4 – UC07 đặt hàng sỉ (chưa commit)

Giữ bốn tên DatHangCtrl.moFormDatHang(khachId), lapDonNhap(khachId,thongTinNhan,hinhThucTT), xacNhanDat(donNhap), xacNhanChuyenTraTruoc(donNhap) theo Hình 3.3 tt2/8/23/43. FormDatHang chỉ form/session JSON/hiển thị, không ORM/giao dịch/tính tiền. Các thông điệp ghi chú tại code; bảng dòng cụ thể ghi BAO-CAO.md.

- GET /dat-hang: tt1–6, mặc định hồ sơ và hạn mức dẫn xuất, ẩn Mua chịu khi hạn mức0, xem trước bảng tiền từ giỏ. POST /dat-hang/nhap: tt7–21 lập DTO JSON trong session, gộp từng sản phẩm/kiểm MOQ/giá/hạng/CK tổng ROUND_HALF_UP/phí Q1, chưa tạo bảng don_hang. A1 báo tất cả tên sản phẩm và số thiếu về giỏ.
- GET /dat-hang/xac-nhan: hiển thị đúng bản nháp (nhóm dòng/giá/tiền/người nhận/hình thức) để xác nhận; POST cùng URL: tt22–40, giao dịch recheck các dòng nháp theo hiện hành, khác bản đã hiện thì rollback/ghi nháp mới/đề nghị xác nhận lại. Không nhận giá/tiền/khách từ POST xác nhận.
- MUA_CHIU tt24–26: khóa hồ sơ, không nợ quá hạn, dư nợ+cam kết+tổng <= hạn mức. A2 rollback giữ giỏ/nháp, đề nghị chuyển trả trước. Chỉ POST /dat-hang/chuyen-tra-truoc khi khách đồng ý mới gọi tt43 chạy lại b6 bằng TRA_TRUOC; Không đồng ý về giỏ, không ghi đơn.
- tt29–35 khóa tồn từng bien_the_id tăng dần, đủ toàn bộ mới tạo đơn/chi tiết/lịch sử đầu NULL/GiuHang và tăng giữ. A3 báo SKU/khả dụng về giỏ, rollback toàn bộ; A4 lỗi lưu cũng rollback/giỏ giữ nguyên. Số tồn chỉ được phép hiện ở lỗi A3 UC07 theo đặc tả, KH-03 vẫn không có số tồn.
- tt36–37: trả trước CHO_THANH_TOAN/hạn 48h từ BANSI, mua chịu SAN_SANG_XUAT/không hạn, CHUA_THU. Cam kết tăng bằng truy vấn dẫn xuất, không cột mới. tt38 commit, tt39 GioHang.xoaHet qua on_commit; tt40/45 kết quả /dat-hang/thanh-cong/{id} chỉ chủ đơn. UC08 chưa làm: Thanh toán ngay mờ ghi lát4.1; UC09 vẫn thuộc2.6.

KhachHang.khoaHoSoTinDung và SanPham.kiemTraLai là tên thông điệp Hình3.3 bổ sung so với bảng lớp. TonKho.khoa dùng bien_the_id làm định danh nội bộ thay chuỗi SKU để giữ thứ tự khóa chuẩn docs/05. Các getter/cập nhật thực thể còn lại giữ Bảng4.5/4.11/4.14/4.15/4.17. DonHang.taoDon và các INSERT có trạng thái đích ban đầu ngay vì cột NOT NULL, tt36–37 xác nhận cùng đích; chỉ một lịch sử đầu, không thêm trạng thái trung gian ngoài Hình3.5.


## 3.20. Lát2.5/2.6 – đồng thời và UC09 (chưa commit)

TC06/TC07: TransactionTestCase, mỗi test5 vòng, ThreadPoolExecutor2 thread; mỗi thread dùng kết nối PostgreSQL riêng/đóng khi xong, Barrier ở cửa vào xacNhanDat. TC06 khả dụng60, hai khách đặt50; TC07 cùng khách hạn mức10tr, mỗi đơn5.97tr nên chỉ chấp nhận một. Có assert pg_backend_pid khác nhau, count đơn/giữ/tồn và nhánh A3/A2.

Lỗi phát hiện TC07: b6 đọc lại giỏ sau chờ khóa KH, giao dịch thắng đã xóa giỏ nên nhánh thua thành A1 “Giỏ hàng trống”, không phải A2. Sửa đúng nguồn dữ liệu Hình3.3: b2 chụp dòng giỏ vào DTO server; b6 dùng id/số lượng trong DTO, đọc lại BienThe/SanPham/giá/chính sách từ CSDL rồi so lại bảng đã hiện. Không tin giá/tiền nháp. Giữ thứ tự khóa KH trước TonKho tăng bien_the_id. moFormDatHang có tham số donNhap=None kỹ thuật để trang xác nhận/A2 vẫn hiện được khi giỏ đã được giao dịch khác xóa; GET không ghi đơn/giữ.

UC09: GET /don-hang → FormDonHang → BanHangCtrl.layDonCuaKhach(trang_thai=''), chỉ lọc trạng thái, order_by(-created_at,-pk). GET /don-hang/{maDon} → xemChiTietDon(maDon): kiểm vai trò/chủ trước chi tiết; khác chủ trả403 và ghi đúng một dòng UC09 vào logs/forme.log (actor id/mã đơn), mã không tồn tại404. Chi tiết gồm dòng/tiền/hình thức/trạng thái thanh toán/vận đơn chính/lịch sử/yêu cầu/giao dịch liên quan, chỉ đọc. Menu Đơn hàng của tôi bật link; trang thành công UC07 có link chi tiết.

KH-05 theo Hình6.5, nút Thanh toán ngay/Yêu cầu hủy-trả-đổi disabled ghi4.1/5.1; điều kiện ở Ctrl theo UC08 tiên quyết/UC10 b1 (chi tiết docs/05 5.13). Không tạo thanh toán/yêu cầu hay sửa đơn. Lịch sử dùng get_trang_thai_moi_display ánh xạ cùng TextChoices của DonHang, không đổi choices field/migration.

### Lát3.1 – UC15

FormNhapKho gọi KhoCtrl.taoPhieuNhap/xacNhanNhapKho; quyền KHO kiểm cả mixin và Ctrl. Nháp có đầu phiếu; các dòng nhập được giữ ở form tới xác nhận, khi đủ dữ liệu mới ghi chi tiết có gia_von_binh_quan_sau NOT NULL. TonKho.nhap theo Bảng4.14, BR10; xử lý từng dòng, snapshot bình quân sau chính dòng đó; khóa SKU tăng bien_the_id. Mỗi dòng lưu NUMERIC(15,2), lượng không thay đổi giữ hàng.

### Lát3.2 – UC29

GET /noi-bo/ton-kho và /noi-bo/ton-kho/{sku} dùng FormTraCuuTon, KhoCtrl.traCuuTon; quyền KHO/BAN_HANG tại middleware/mixin/Ctrl. DTO tường minh không có trường giá vốn hay model chứa giá vốn cho BAN_HANG, gồm cả đơn giữ/5 phiếu nhập và 5 phiếu xuất xác nhận mới nhất. Không ghi dữ liệu khi tra cứu. Menu cả hai vai trò bật thật.

### Lát3.3 – UC16

FormXuatKho dùng các URL UC16 ở bảng3.4. POST quet nhận một SKU và số lượng (mặc định 1), gọi KhoCtrl.quetSKU kiểm SKU thuộc đơn rồi cộng dồn vào danh sách quét trong session phía máy chủ, không ghi tồn/trạng thái; đủ toàn bộ mới mở nút. POST xac-nhan nhận bao_thieu cho A1 hoặc xac_nhan, dùng danh sách quét trong session, vẫn gọi KhoCtrl.xacNhanXuat kiểm lại dưới khóa; không dùng JS nghiệp vụ. Quyền chỉ KHO. Trang chủ kho thay trang tạm0.4 bằng danh sách thật.

Tên theo Hình3.9/Bảng4.14/4.19/4.23: batDauChuanBi, xacNhanXuat, kiemTraConHieuLuc, TonKho.xuat, PhieuXuat.themDong, GiuHang.xacNhanXuat (thông điệp13 capNhat). Tên layDeNghiKiemKe là getter kỹ thuật cho Q5 đã chốt, chưa tạo tab kiểm kê6.1. Bảng truy vết thông điệp–dòng code trong BAO-CAO.md.

### Lát3.4 – UC13

FormGiaoHang (NB-01 tab Giao hàng) dùng các URL UC13 ở bảng trên: POST tao-van-don gọi GiaoHangCtrl.taoVanDon (tt2); khi kèm trường ma_van_don (A1, sau lỗi kết nối) gọi taoVanDonThuCong. POST ban-giao gọi banGiao (tt10). POST cap-nhat-thu-cong gọi capNhatTrangThai(maVanDon, trangThai, lyDo, bangChung) (A4). POST /tich-hop/van-chuyen/webhook: VanChuyenAdapter.nhanCapNhat xác minh HMAC rồi gọi capNhatTrangThai (tt13–14). Trang /gia-lap/van-chuyen là tác nhân ngoài, không thuộc bảng đối chiếu.

### Lát3.5 – kiểm chứng 3.9

tinh_huong/test_vi_du_xuyen_suot_35.py chạy bước 1–8 mục 3.9 qua HTTP, đọc lại bằng SQL viết tay. Bước 9–10 chưa làm (Mốc 7, Mốc 5).

### Lát 4.1–4.3 – UC08, UC19, UC11, UC20

UC08: KH-05 và trang đặt hàng thành công có nút "Thanh toán ngay" (POST /thanh-toan/don/{maDon}); trang Công nợ có "Trả nợ" (POST /thanh-toan/khoan-phai-thu/{id}, trường so_tien). FormThanhToan gọi ThanhToanCtrl.taoThanhToan (tt2), chuyển khách sang /gia-lap/cong-thanh-toan (tt13). Cổng gửi POST /tich-hop/cong-thanh-toan/ket-qua; CongThanhToanAdapter.nhanKetQua -> ThanhToanCtrl.xuLyKetQua (tt16). Khách về GET /thanh-toan/quay-ve?maGD= (tt38–43, layKetQua). Tác vụ `python manage.py tac_vu_dinh_ky --viec doi_soat_cong` đối soát giao dịch CHO_XAC_MINH (A2).

UC19: GET/POST /noi-bo/tai-chinh/ghi-thu (FormGhiThu, NB-03 tab Ghi nhận thu), `?doi_tuong=DON-{id}` hoặc `KHOAN_PHAI_THU-{id}` chọn sẵn đối tượng, `?q=` tìm theo mã đơn/tên cửa hàng. POST multipart gọi ThanhToanCtrl.ghiThu (Hình 3.14a tt2). Trang có danh sách giao dịch CAN_DOI_SOAT (Q3), nút Xác nhận/Từ chối nối ở lát 4.8.

UC11/UC20: GET /cong-no (FormCongNoCaNhan), GET /noi-bo/tai-chinh/cong-no[/{khachId}] (FormCongNo; `?khach=&loc=&thang=&nam=` chuyển tới đường dẫn của khách, giữ bộ lọc và kỳ; kỳ lọc khoản theo ngày đến hạn, lát 8), xuất nhắc nợ .xlsx. Mọi con số là dẫn xuất (Bảng 5.14). Bảng truy vết thông điệp -> dòng code Hình 3.12, 3.14a/b trong BAO-CAO.md.

### Lát 4.4 – UC12

NB-01 "Đơn ngoại lệ": GET /noi-bo/ban-hang/ngoai-le (FormDonNgoaiLe -> DatHangCtrl.layHangDoiNgoaiLe, Hình 6.6: thẻ đếm theo lý do, bảng đơn sắp theo thời hạn xử lý còn lại, tồn khả dụng, danh sách Tiền chờ hoàn chỉ đọc theo Q2). GET .../{maDon} (xemDonNgoaiLe: b2, tồn từng SKU – bao hàm UC29, lịch sử; đơn Đã hủy: Tiền chờ hoàn và hộp thoại "Lập đề nghị hoàn"). POST .../giu-lai (giuLaiHang; trường ngay_hen cho A1 "Hẹn kiểm tra"), POST .../huy (huyDonNgoaiLe, trường ly_do), POST .../lap-de-nghi-hoan (lapDeNghiHoanTien). Tab Giao hàng và Đơn ngoại lệ dùng chung `templates/ban_hang/tabs.html`. Tác vụ `python manage.py tac_vu_dinh_ky --viec het_han_giu_hang` chạy UC12 b1 và A5. UC08 A5 / UC19 b5 / UC12 A4 dùng chung `DatHangCtrl.thuGiuLai` qua `ThanhToanCtrl._moDieuKienXuat`. UC19 b1 liệt kê thêm đơn trả trước Đã hủy (A4, TC33).

### Lát 4.5 – UC21

NB-03 "Đề nghị hoàn tiền": GET /noi-bo/tai-chinh/hoan-tien (FormHoanTien -> ThanhToanCtrl.layDanhSachHoanTien: các đề nghị theo trạng thái, kèm Tiền chờ hoàn chỉ đọc theo Q2). GET .../{id} (xemDeNghiHoan, b1: đơn, nguồn, người lập, các THU gốc, số đã hoàn trước đó theo từng THU gốc, tổng nghĩa vụ). POST .../duyet (duyetHoanTien, b2, A1, A4), POST .../tu-choi (tuChoiHoanTien, A5, trường ly_do), POST .../thuc-hien (thucHienHoan, b3–5, A2–A4; thu gốc chuyển khoản/tiền mặt cần mã tham chiếu và chứng từ – b4; thu gốc online gọi `CongThanhToanAdapter.yeuCauHoanTien`). Kết quả hoàn qua `ThanhToanCtrl.xuLyKetQuaHoan`; HOAN Chờ xác minh được tác vụ `doi_soat_cong` hỏi lại cổng. Trang giả lập phía cổng: /gia-lap/cong-thanh-toan/hoan-tien (docs/06).

### Lát 4.6 – UC22

NB-03 "Chi phí": GET /noi-bo/tai-chinh/chi-phi (FormChiPhi -> TaiChinhCongNoCtrl.layDanhSachChiPhi, khung "Ghi chi phí"), POST cùng đường dẫn (ghiChiPhi, b1–4, A1). GET, POST .../{id}/sua (xemChiPhi, suaChiPhi, b5; ghi giá trị cũ ra logs/forme.log). GET .../{id}/huy (bước xác nhận), POST .../{id}/huy (huyChiPhi: xóa dòng nhập tay, ghi giá trị cũ ra logs/forme.log). Dòng gắn phiếu kiểm kê, phiếu nhập, yêu cầu (tự sinh): không có nút Sửa, Hủy và Ctrl chặn (`coTheSuaChiPhi`).

### Lát 4.7 – Tác vụ chuyển nợ quá hạn, xét hạng

Không có màn hình mới. `python manage.py tac_vu_dinh_ky --viec chuyen_no_qua_han [--ngay YYYY-MM-DD]` -> `TacVuDinhKy.chuyenNoQuaHan` -> `TaiChinhCongNoCtrl.chuyenNoQuaHan(khoanId, ngay)` (Hình 3.16). `--viec xet_hang` -> `TacVuDinhKy.xetHang` -> `SanPhamGiaSiCtrl.xetHangKhach(khachId, ngay)` dùng `KhachHang.tinhDoanhSo12Thang(ngay)` (Bảng 4.5), `coNoQuaHan(ngay)`, `coTraTre3Thang(ngay)`; kết quả xem ở NB-04 lịch sử xét hạng (UC27 b5, đã có).

### Lát 4.8 – Giao dịch Cần đối soát

NB-03 "Ghi nhận thu", bảng "Giao dịch cần đối soát" (Q3; THU và HOAN): `POST /noi-bo/tai-chinh/doi-soat/{gdId}/xac-nhan` (FormDoiSoat -> `ThanhToanCtrl.xacNhanDoiSoat`: Thành công rồi chạy nhánh thành công UC08 b6 `_ghiNhanThu` hoặc UC21 b5 `_sauHoanThanhCong`), `POST .../{gdId}/tu-choi` (trường ly_do; `tuChoiDoiSoat`: Thất bại, lý do ghi nhật ký).

### Lát 5.1 – UC10, UC14 yêu cầu hủy trước xuất (chưa commit)

KH-05: nút "Yêu cầu hủy đơn" -> `GET POST /don-hang/{maDon}/yeu-cau` (FormYeuCauHuyTra -> `HauBanHangCtrl.moFormYeuCau`, `guiYeuCau(maDon, 'HUY', lyDo)`: UC10 b1–5, A1, A2). NB-01 tab "Yêu cầu hủy/trả/đổi": `GET /noi-bo/ban-hang/yeu-cau` (`layDanhSachYeuCau`), `GET .../{maYeuCau}` (`xemYeuCau`, UC14 b1), `POST .../{maYeuCau}/duyet` (`duyetYeuCau`: b2–3, A1; đơn chưa xuất: giải phóng giữ, đơn Đã hủy, đề nghị HUY_DON hoặc Hoàn tất), `POST .../{maYeuCau}/tu-choi` (`tuChoiYeuCau`, A1), `POST .../{maYeuCau}/lap-de-nghi-hoan` (`lapDeNghiHoanTien`, Hình 3.19 Chờ hoàn tiền). UC21 b5 -> `HauBanHangCtrl.kiemTraHoanTat` (UC14 b7 c). Model `YeuCauHuyTra.duyet`, `tuChoi`, `hoanTat` (Bảng 4.32) theo cạnh Hình 3.19.

### Lát 5.2 – UC14 b4, UC13 A3, UC17 nhận hàng hoàn

NB-02 tab "Nhận hàng trả/hoàn": `GET /noi-bo/kho/nhan-hang` (FormNhanHangTra -> `KhoCtrl.layTrangNhanHang`), `GET POST /noi-bo/kho/nhan-hang/{maPhieu}` (UC17 b1 `dongLenhNhan`; Hình 3.18a tt2 `KhoCtrl.xacNhanPhanLoai(maPhieu, cac_dong, bienBan)`). Đủ lượng: `_traKetQuaNhanDu` -> `HauBanHangCtrl.sauNhanDuHuySauXuat` (UC14 b4) hoặc hủy đơn Giao thất bại (UC13 A3). Duyệt hủy đơn Đã xuất: `HauBanHangCtrl._taoLenhNhanHoanNhap`; `GiaoHangCtrl._chanChoHoanNhap` chặn tạo vận đơn, bàn giao.

### Lát 5.3 – UC10 trả, UC14 b5, A2, A5, UC17 hàng trả

KH-05: `GET POST /don-hang/{maDon}/yeu-cau` (FormYeuCauHuyTra; `loai=TRA` -> `HauBanHangCtrl.guiYeuCau(maDon, 'TRA', lyDo, cacDong, cacAnh)`; b1 `conHanTraDoi`, b4 `dongDuocTra`; ảnh lưu `anh_bang_chung/{maYeuCau}`). NB-01: `POST /noi-bo/ban-hang/yeu-cau/{maYeuCau}/duyet` (TRA: `YeuCauHuyTra.kiemTraThoiHan`, `_taoLenhNhanHangTra` -> PhieuNhap HANG_TRA), `POST .../dong-phan-thieu` (A5 `dongPhanThieu`), `GET .../anh/{tenTep}` (FormAnhBangChung, xem ảnh bằng chứng). NB-02 `POST /noi-bo/kho/nhan-hang/{maPhieu}` với HANG_TRA: cộng dồn vào ChiTietYeuCau; nhận đủ -> `HauBanHangCtrl.chotTraHang` (Hình 3.18b: `ButToanGhiNhan.tao('TRA_HANG', …)`, `KhoanPhaiThu.dieuChinhGiam`, `YeuCauHuyTra.tinhGiaTriTra`, `ChiTietYeuCau.giaTriGiaVonDao`).

### Lát 5.4 – UC10 đổi, UC14 b6, A2, A3, A4, A5, b7 (d)

KH-05: `GET /don-hang/{maDon}/yeu-cau?loai=DOI`, `POST` với `loai=DOI` -> `HauBanHangCtrl.guiYeuCau(maDon, 'DOI', lyDo, cacDong, cacAnh, cacDoi)` (`bienTheDoiDuoc`, `dongDuocTra` cờ `da_doi`). NB-01: `POST /noi-bo/ban-hang/yeu-cau/{maYeuCau}/duyet` với `duyet_{chiTietYeuCauId}` (DOI: `_duyetMotPhan`, `_giuHangThayThe` -> `TonKho.giu`, GiuHang gắn yêu cầu; `_taoLenhNhanHangTra`), `POST .../chuyen-sang-tra` (A3 `chuyenSangTra`), `POST .../dong-phan-thieu` (A5 cho cả DOI -> `chotDoiHang`), `POST .../van-don-doi` (`GiaoHangCtrl.taoVanDonDoi`, `ma_van_don` khi nhập thủ công), `POST .../ban-giao-doi` (`GiaoHangCtrl.banGiaoDoi`). NB-02 `POST /noi-bo/kho/nhan-hang/{maPhieu}`: HANG_TRA của yêu cầu DOI nhận đủ -> `HauBanHangCtrl.chotDoiHang` (PhieuXuat DOI_HANG `themDong`, `TonKho.xuat`, `GiuHang.xacNhanXuat`, `ButToanGhiNhan.tao('DOI_HANG', …)`); HOAN_NHAP theo phiếu xuất đổi nhận đủ -> `chotThuHoiDoi` (`_ghiTraHang`). Webhook `POST /tich-hop/van-chuyen/webhook` với vận đơn đổi -> `GiaoHangCtrl._capNhatVanDonDoi` (THANH_CONG -> `sauGiaoDoiThanhCong`; HOAN_HANG -> PhieuNhap HOAN_NHAP Nháp).

## Thông báo nghiệp vụ và số liệu Dashboard dự phòng

- UC12, UC13, UC14: `GET /thong-bao` → `FormThongBao` → `ThongBaoCtrl`. Khách xem cập nhật của đơn và yêu cầu của mình. Nhân viên bán hàng xem đơn quá hạn giữ đang chờ xử lý và yêu cầu đang chờ duyệt. Trang đọc lịch sử và trạng thái nghiệp vụ đã lưu.
- UC24 A1: `dashboardTheoKy` lấy kết quả thành công gần nhất của đúng kỳ khi một yêu cầu khác đang tính hoặc khi tạm thời không thể cập nhật. Dashboard hiển thị cảnh báo và giữ nguyên thời điểm dữ liệu đã lưu.
