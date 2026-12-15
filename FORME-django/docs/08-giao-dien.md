# 08. Hệ thống giao diện

Căn cứ: RPN3 chương 6 (Bảng 6.1 quy ước, Bảng 6.2 danh mục màn hình, Bảng 6.3 ánh xạ, Hình 6.1–6.10)
và bản mẫu của Người 5 ở `tham-khao/frontend-nguoi-5/`.

Nguyên tắc: **lấy bộ màu, logo, thành phần của bản Người 5**, nhưng **bố cục và nội dung màn hình theo RPN3**.
Chỗ nào bản Người 5 khác RPN3 thì theo RPN3, đã ghi rõ ở dưới.

## 8.1. Thương hiệu

- Tên: **FORME**. Logo: `tham-khao/frontend-nguoi-5/assets/img/logo-shirt.svg` chép sang
  `static/img/logo-shirt.svg`.
- Không dùng tên "ALTAVAL" hay "SỈ QUẦN ÁO B2B". Phác thảo chương 6 RPN3 chỉ là hình minh họa.

## 8.2. Bộ màu

Khai báo một lần trong `:root` của `static/css/forme.css`:

```css
:root {
  --sky:    #63A7EA;   /* xanh dương – nút chính, liên kết, điểm nhấn */
  --sky-dam:#367DCB;   /* xanh dương đậm – chữ trên nền trắng, nút khi rê chuột */
  --navy:   #0C1B48;   /* xanh đậm – thanh điều hướng */
  --yellow: #F2EA1E;   /* vàng – mục menu đang chọn, nhấn mạnh */
  --ink:    #152448;   /* chữ chính */
  --muted:  #6B7C99;   /* chữ phụ */
  --line:   #E4EBF4;   /* đường kẻ */
  --white:  #F9FBFF;   /* nền thẻ, bảng */
  --ok:     #1E8E5A;   --ok-nen:   #E3F5EC;   /* xanh lá – đạt */
  --warn:   #8A6D00;   --warn-nen: #FFF6CC;   /* vàng – cảnh báo, đang chờ */
  --bad:    #C0392B;   --bad-nen:  #FDE7E5;   /* đỏ – lỗi, quá hạn */
  --off:    #5B6B85;   --off-nen:  #ECEFF4;   /* xám – đã hủy, đã đóng */
}
```

**Chỗ sửa so với bản Người 5:** RPN3 Bảng 6.1 quy định *"xanh dương cho nút chính"*. Bản Người 5 đang để
nút chính màu vàng. Từ giờ: **nút chính nền `--sky`, chữ trắng**; vàng chỉ dùng cho mục menu đang
chọn và nhấn mạnh. Bản Người 5 chỉ có một kiểu nhãn màu xanh; RPN3 yêu cầu ba màu xanh lá, vàng, đỏ.

## 8.3. Bố cục

**Khu vực nội bộ** (`templates/trangquantri/layout.html`) – theo bản Người 5:

- Thanh bên trái nền `--navy`, rộng khoảng 244px; logo FORME chỉ ở thanh trên, thanh bên không lặp (chốt nghiệm thu 0.5), menu theo bảng 8.8.
  Mục đang chọn nền `--yellow`, chữ `--navy`.
- Menu **chỉ hiện module của vai trò đăng nhập** (Bảng 6.1). Danh sách mục menu do context processor
  trong `apigateway/` dựng theo `nhan_vien.vai_tro` của người đăng nhập; **bỏ ô chọn vai trò** của bản Người 5.
- Thanh trên: đường dẫn vị trí, tên người dùng, vai trò, nút Đăng xuất. Thanh trên **cố định**
  khi cuộn (Bảng 6.1 "thanh trên cùng cố định").
- Vùng nội dung: tiêu đề, dòng mô tả ngắn, rồi thẻ chỉ số, bảng, thanh tab nếu có.

**Cổng khách hàng** (`templates/congkhachhang/layout.html`) – theo Hình 6.4:

- Thanh trên cố định nền `--navy`: logo FORME, liên kết Sản phẩm, Giỏ hàng (số dòng), Đơn hàng của tôi,
  Công nợ; bên phải tên cửa hàng · hạng, nút Đăng xuất. **Không có thanh bên.**
- Menu tài khoản có mục Đổi mật khẩu mở hộp thoại (Bảng 6.3).

## 8.4. Thành phần

| Thành phần | Quy tắc | Lớp CSS |
| --- | --- | --- |
| Nút chính | Nền `--sky`, chữ trắng, bo 8px | `.btn` |
| Nút phụ | Viền `--sky`, nền trắng | `.btn.outline` |
| Nút nguy hiểm (Hủy đơn, Từ chối) | **Viền đỏ**, chữ đỏ, **luôn hỏi xác nhận** (Bảng 6.1) | `.btn.danger` |
| Nhãn trạng thái | Chữ đậm, nền nhạt theo nhóm màu mục 8.6 | `.nhan .ok / .warn / .bad / .off / .info` |
| Thẻ chỉ số | Tiêu đề nhỏ, số lớn; số âm hoặc quá hạn tô `--bad` | `.cards .card` |
| Bảng | Tiêu đề nền nhạt, số tiền căn phải, định dạng `10.820.000` | `table` |
| Hộp thông báo lỗi | Đặt **ngay tại trường hoặc dòng lỗi**, nêu lý do và cách sửa (Bảng 6.1) | `.loi-truong`, `.notice.bad` |
| Hộp thoại | Dùng thẻ `<dialog>`, form POST thật có CSRF | `.modal` |
| Thanh tab | Mỗi tab là một liên kết tới đường dẫn riêng ở `docs/03`, tab đang mở tô đậm | `.tabs` |
| Thời điểm dữ liệu | Màn hình tiền, tồn, báo cáo ghi "Dữ liệu tại HH:mm dd/MM/yyyy" (Bảng 6.1, UC24) | `.muted` |

Định dạng: tiền `#.###` kèm " đ"; ngày `dd/MM/yyyy`; giờ `HH:mm`. Viết bộ lọc mẫu dùng chung trong
`apigateway/templatetags/forme.py` (ví dụ `{{ don.tong_thanh_toan|tien }}`), không dựa vào cài đặt địa phương của máy.

Không dùng JavaScript để dựng dữ liệu. JavaScript chỉ để mở, đóng hộp thoại, chuyển tab trên điện thoại.
Biểu đồ báo cáo UC23 và Dashboard NB-05 vẽ bằng CSS (thanh ngang, cột dọc), tỉ lệ do máy chủ tính và render trong
template; không dùng JavaScript, không thêm thư viện (lát 7.1–7.3, người soát chốt 7.3-dong câu 6).

## 8.5. Màn hình và tab

Theo Bảng 6.2 và 6.3. Một màn hình có tab thì **mỗi tab là một đường dẫn** như `docs/03`, cùng chung
tiêu đề màn hình và thanh tab, để vừa đúng hình dạng Hình 6.6, 6.7, 6.8 vừa đúng bảng đối chiếu.

| Mã | Màn hình | Tab |
| --- | --- | --- |
| KH-01 | Đăng nhập | liên kết Đăng ký |
| KH-02 | Danh sách sản phẩm | |
| KH-03 | Chi tiết sản phẩm | |
| KH-04 | Giỏ hàng và đặt hàng | |
| KH-05 | Đơn hàng và thanh toán | Chi tiết đơn, Lịch sử trạng thái; hộp thoại Gửi yêu cầu hủy, trả, đổi |
| – | Trang Công nợ của khách (UC11) | |
| – | Trang quản trị | Người dùng, Sản phẩm, Bảng giá |
| NB-04 | Chính sách hạng | |
| NB-01 | Hàng đợi bán hàng | **Đơn ngoại lệ**, Giao hàng, Yêu cầu hủy, trả, đổi |
| NB-02 | Xuất kho theo đơn | **Xuất kho**, Nhập thành phẩm, Nhận hàng trả/hoàn, Kiểm kê, Tra cứu tồn |
| NB-03 | Công nợ và ghi nhận thu | **Công nợ**, Ghi nhận thu, Tiền chờ hoàn – Đề nghị hoàn, Chi phí |
| NB-05 | Dashboard | |
| – | Trang Báo cáo | Doanh thu, Công nợ, Tồn kho, Kết quả kinh doanh |
| – | Giả lập cổng thanh toán (`/gia-lap/...`) | |
| – | Giả lập vận chuyển (`/gia-lap/...`) | |

Hai trang giả lập dùng layout riêng, có dải chữ **"Trang giả lập hệ thống bên ngoài – không thuộc website"**
ở đầu trang để thầy không nhầm là chức năng.

## 8.6. Nhãn trạng thái

Nhãn hiện trên màn hình **phải là đúng tên trong RPN3** (lấy từ Hình 3.5, 3.6, 3.15, 3.16, 3.19 và
bảng đặc tả). Không tự đặt nhãn khác như "Chờ tạo vận đơn", "Trong hạn", "Đã chốt", "Hiệu lực".

Nhãn là `label` của `TextChoices` (`docs/02` mục 2.3), mẫu hiện bằng `{{ don.get_trang_thai_display }}`.
Nhóm màu khai báo một lần trong `apigateway/templatetags/forme.py`, dùng bằng bộ lọc
`{{ don.trang_thai|mau_trang_thai }}` trả `ok`, `warn`, `bad`, `off` hoặc `info`. Làm ở lát 0.2 và 0.5;
giao diện không tự viết nhãn.

| Enum | Mã → Nhãn (màu) |
| --- | --- |
| `DonHang.trangThai` | CHO_THANH_TOAN → Chờ thanh toán (warn); SAN_SANG_XUAT → Sẵn sàng xuất kho (info); DANG_CHUAN_BI → Đang chuẩn bị hàng (info); DA_XUAT → Đã xuất kho (info); DANG_GIAO → Đang giao (info); HOAN_THANH → Hoàn thành (ok); GIAO_THAT_BAI → Giao thất bại (bad); CHO_XU_LY_NGOAI_LE → Chờ xử lý ngoại lệ (bad); DA_HUY → Đã hủy (off) |
| `DonHang.trangThaiTT` | CHUA_THU → Chưa thu (warn); THU_MOT_PHAN → Thu một phần (warn); DA_THU_DU → Đã thu đủ (ok); DA_HOAN_MOT_PHAN → Đã hoàn một phần (info); DA_HOAN → Đã hoàn tiền (off) |
| `DonHang.hinhThucTT` | TRA_TRUOC → Trả trước; MUA_CHIU → Mua chịu |
| `DonHang.lyDoNgoaiLe` | QUA_HAN_GIU → Quá hạn giữ hàng; THIEU_HANG_KHI_XUAT → Thiếu hàng khi xuất; DA_TT_THIEU_HANG → Đã thanh toán nhưng thiếu hàng |
| `GiuHang.trangThai` | DANG_GIU → Đang giữ (info); DA_XUAT → Đã xuất (ok); DA_GIAI_PHONG → Đã giải phóng (off) |
| `PhieuNhap/PhieuXuat.trangThai` | NHAP → Nháp (warn); DA_XAC_NHAN → Đã xác nhận (ok) |
| `PhieuNhap.loai` | THANH_PHAM → Thành phẩm; HOAN_NHAP → Hoàn nhập; HANG_TRA → Hàng trả; DIEU_CHINH_TANG → Điều chỉnh tăng |
| `PhieuXuat.loai` | BAN_HANG → Bán hàng; DOI_HANG → Đổi hàng; DIEU_CHINH_GIAM → Điều chỉnh giảm |
| `PhieuKiemKe.trangThai` | NHAP → Nháp (warn); CHO_DUYET → Chờ duyệt (warn); DA_DUYET → Đã duyệt (ok); TU_CHOI → Từ chối (bad) |
| `GiaoDichThanhToan.trangThai` | KHOI_TAO → Khởi tạo (info); CHO_XAC_MINH → Chờ xác minh (warn); CAN_DOI_SOAT → Cần đối soát (bad); THANH_CONG → Thành công (ok); THAT_BAI → Thất bại (off) |
| `GiaoDichThanhToan.loai`, `.phuongThuc` | THU → Thu; HOAN → Hoàn · ONLINE → Trực tuyến; CHUYEN_KHOAN → Chuyển khoản; TIEN_MAT → Tiền mặt |
| `KhoanPhaiThu.trangThai` | CHUA_DEN_HAN → Chưa đến hạn (info); QUA_HAN → Quá hạn (bad); TAT_TOAN → Tất toán (ok) |
| `ButToanGhiNhan.loai` | BAN_HANG → Bán hàng; TRA_HANG → Trả hàng; DOI_HANG → Đổi hàng |
| `ChiPhi.loaiChiPhi` | VAN_HANH → Vận hành; BAN_HANG → Bán hàng; VAN_CHUYEN → Vận chuyển; HAO_HUT → Hao hụt; HANG_HONG → Hàng hỏng; KHAC → Khác |
| `YeuCauHuyTra.loai` | HUY → Hủy; TRA → Trả; DOI → Đổi |
| `YeuCauHuyTra.trangThai` | CHO_DUYET → Chờ duyệt (warn); DA_DUYET → Đã duyệt (info); CHO_NHAN_HANG → Chờ nhận hàng (warn); DA_KIEM_HANG → Đã kiểm hàng (info); DANG_GIAO_DOI → Đang giao hàng đổi (info); CHO_HOAN_TIEN → Chờ hoàn tiền (warn); HOAN_TAT → Hoàn tất (ok); TU_CHOI → Từ chối (bad) |
| `DeNghiHoanTien.trangThai` | CHO_DUYET → Chờ duyệt (warn); DA_DUYET → Đã duyệt (info); DA_HOAN → Đã hoàn (ok); TU_CHOI → Từ chối (bad) |
| `DeNghiHoanTien.nguonPhatSinh` | NGOAI_LE → Đơn ngoại lệ; GIAO_THAT_BAI → Giao thất bại; HUY_DON → Hủy đơn; TRA_HANG → Trả hàng; DOI_HANG → Đổi hàng; THU_SAU_HUY → Thu sau hủy |
| `NguoiDung.trangThai` (Bảng 5.4) | HOAT_DONG → Hoạt động (ok); BI_KHOA → Bị khóa (bad) |
| `NhanVien.vaiTro` | BAN_HANG → NV bán hàng; KHO → NV kho; KE_TOAN → Kế toán; QUAN_TRI → Quản trị viên |
| `DanhMuc.trangThai` | DANG_DUNG → Đang dùng (ok); NGUNG → Ngừng (off) |
| `VanDon.trangThai` | DA_TAO → Đã tạo (info); DANG_GIAO → Đang giao (info); GIAO_LAI → Giao không thành công, giao lại (warn); HOAN_HANG → Hoàn hàng (warn); THANH_CONG → Giao thành công (ok) |
| `SanPham/BienThe.trangThai` | DANG_BAN → Đang bán (ok); NGUNG_BAN → Ngừng bán (off) |

Ngoài ra UC05 bước 3 dùng ba nhãn tình trạng hàng **tính từ tồn khả dụng, không phải enum**:
"Còn hàng", "Sắp hết", "Hết hàng". Ngưỡng "sắp hết" RPN3 không nêu; dùng tham số
`BANSI["NGUONG_SAP_HET"]` trong `settings.py` theo câu Q7 ở `docs/07`.


## 8.7. Sử dụng bộ thành phần chung (lát 0.5)

- Menu chỉ khai báo tại `apigateway/menu.py` (`MENU`); context processor `giao_dien` dựng menu cho người đăng nhập. Template chỉ lặp nhóm/mục, không rẽ nhánh theo mã vai trò. `url=None` nghĩa là chưa có màn hình thật: render span `aria-disabled=true`, opacity 0.5, không href, ghi mã lát. Các trang chủ tạm không tính là màn hình nghiệp vụ đã xong. Bảng 6.1 nêu nguyên tắc phân quyền; danh mục lấy từ Hình 6.6–6.10, Bảng 6.3, docs/03 và Q3 đã chốt. Không thêm route nghiệp vụ trong 0.5.
- `trangquantri/layout.html`: thanh trên cố định có logo, tên/nhãn vai trò thật và form đăng xuất POST có CSRF; thanh bên 244px, cuộn riêng khi menu dài. Từ 0.6, bốn trang chủ nội bộ dùng layout này; KH-02 dùng `congkhachhang/layout.html`, không có thanh bên nội bộ. Chỉ tên màn hình nằm trong khối nội dung trang tạm.
- Mẫu nghiệp vụ sẽ extends layout và điền block `noi_dung`, `vi_tri`, `hop_thoai`; không tự sao chép thanh trên/menu.
- Bảng: đặt table trong `.bang-cuon`, dùng caption/th và `.so-tien` cho cột tiền; bộ lọc `tien` định dạng `10.820.000 đ`, số âm thêm `.so-am`. Không tính tổng nghiệp vụ trong bộ lọc.
- Thẻ chỉ số: include `thanh_phan/the_chi_so.html` với `tieu_de`, `gia_tri` đã định dạng, `ghi_chu` tùy chọn, `canh_bao=True` khi cần tô đỏ; đặt các thẻ trong `.cards`. Không dựng số giả trong trang tạm.
- Nhãn: include `thanh_phan/nhan_trang_thai.html` với `ma=don.trang_thai`, `nhan=don.get_trang_thai_display`, `nhom="don_hang"`. `mau_trang_thai` chỉ chọn màu, không tạo nhãn. Mặc định nhóm đơn hàng; bắt buộc truyền nhóm khi mã có màu khác: `giu_hang` (DA_XUAT ok), `phieu_kiem_ke` (DA_DUYET ok), `de_nghi_hoan_tien` (DA_HOAN ok). Các nhóm khác theo màu chung ở 8.6. Cách này xử lý mã trùng giữa enum mà không thay mã/nhãn.
- Thông báo: `thanh_phan/thong_bao.html` dùng messages của Django, hoặc `loi`/`thanh_cong` do view trả; render HTML đã escape, dùng role alert/status. Lỗi trường dùng `.loi-truong` hoặc errorlist của Django Form.
- Xác nhận: include `thanh_phan/xac_nhan.html` trong block `hop_thoai`, truyền `ma_hop_thoai` duy nhất, `duong_dan` POST thật của UC, `tieu_de`, `noi_dung`, `nhan_xac_nhan`. Nút mở là type button với `data-mo-hop-thoai="id"`; JS chỉ gọi showModal/close, không gửi nghiệp vụ. Nút Quay lại không submit; xác nhận dùng `.btn.danger`, form POST có CSRF. Chưa gắn hành động nguy hiểm giả vào trang tạm.
- Tabs dùng liên kết thật của UC và `aria-current="page"`; CSS hỗ trợ cuộn ngang trên điện thoại. Chưa tạo tab/routing nghiệp vụ trong 0.5.


## 8.8. Chữ và thứ tự menu đối chiếu Hình 6.6–6.10 (chốt sửa lát 0.5)

| Vai trò | Chữ hiển thị theo đúng thứ tự | Hình đối chiếu |
| --- | --- | --- |
| NV bán hàng | Tiêu đề nhóm **Hàng đợi bán hàng** (không bấm được, tên NB-01); dưới là **Đơn ngoại lệ → Giao hàng → Yêu cầu hủy/trả/đổi → Tra cứu tồn kho** | Hình 6.6 |
| NV kho | **Chờ xuất kho → Nhập thành phẩm → Nhận hàng trả → Kiểm kê → Tra cứu tồn kho** | Hình 6.7 |
| Kế toán | **Ghi nhận thu → Công nợ khách hàng → Đề nghị hoàn tiền → Chi phí → Kiểm kê → Dashboard → Báo cáo doanh thu → Báo cáo công nợ → Báo cáo tồn kho → Kết quả kinh doanh** | Hình 6.8 và 6.10; "Kiểm kê" (NB-02 tab Kiểm kê, Bảng 6.3) thêm theo người soát chốt 6.2-dong câu 4, docs/07 7.6 |
| Quản trị viên | **Danh mục, sản phẩm → MOQ và bậc giá → Chính sách hạng → Người dùng, phân quyền → Dashboard → Báo cáo doanh thu → Báo cáo công nợ → Báo cáo tồn kho → Kết quả kinh doanh** | Hình 6.9, 6.10; quyền xem UC23 của Quản trị viên |

Không thêm tiêu đề module M1–M7 vào thanh bên. Chỉ NV bán hàng có tiêu đề nhóm Hàng đợi bán hàng như trên hình. Tất cả mục chưa có màn hình thật vẫn mờ, không href, kèm mã lát. Cần đối soát không phải mục menu: đó là danh sách trong NB-03, nằm tại trang Ghi nhận thu theo Q3; xem docs/09 9.3.


## 8.9. KH-01 và cổng khách hàng (lát 0.6)

KH-01 theo Hình 6.1: thẻ giữa nền xanh đậm, Đăng nhập hệ thống / Website quản lý bán sỉ quần áo, nhãn Tên đăng nhập và Mật khẩu. Placeholder gợi ý tên/email/SĐT; trường viết riêng, không as_p; mỗi thông báo chỉ render một lần. Đăng ký khách sỉ là span mờ, không href, ghi lát 1.1. Không thêm quên mật khẩu hay ghi nhớ đăng nhập.

UC02: lần sai 1–4, Ctrl trả câu “Thông tin đăng nhập không đúng. Bạn còn N lần thử trước khi tài khoản bị khóa tạm 15 phút.”; lần sai thứ 5 vẫn A1, báo “Thông tin đăng nhập không đúng. Tài khoản bị khóa tạm 15 phút.”, không báo còn 0 lần. Lượt tiếp theo đang khóa sang A2, liên hệ quản trị viên. Tên không tồn tại chỉ báo “Thông tin đăng nhập không đúng.”. Sai khác khả năng phân biệt tài khoản được chốt tại docs/07 7.6.

Cổng khách hàng theo Hình 6.4: `congkhachhang/layout.html` có thanh trên cố định, chỉ một logo FORME, menu Sản phẩm → Giỏ hàng → Đơn hàng của tôi → Công nợ; tên cửa hàng/hạng lấy từ dữ liệu người đăng nhập và nút đăng xuất POST có CSRF. Menu khách tập trung trong MENU_KHACH ở apigateway/menu.py; mục chưa có màn hình thật mờ opacity 0.5, không href, ghi lát 2.1/2.2/2.6/4.3. Từ 2.1/2.2, /san-pham đã là KH-02 thật, menu Giỏ hàng hiển thị số dòng (xem 8.13); đã có menu tài khoản Đổi mật khẩu (1.1).


## 8.10. Trang quản trị UC25 (lát 1.3)

Menu Danh mục, sản phẩm đã bật link thật tới /noi-bo/quan-tri/san-pham; các mục khác chưa có màn hình giữ mờ. Ở lát 1.3, tab Sản phẩm là liên kết thật; từ 1.4, Bảng giá cũng bật link (xem 8.11); Từ lát 1.2, Người dùng đã bật link thật (xem 8.12). Layout chung theo Hình 6.9. Danh mục có form mã/tên/trạng thái; sản phẩm có mã/tên/danh mục/mô tả/trạng thái/ảnh, không MOQ hoặc chỉnh tồn. Bảng biến thể có màu/kích thước/SKU/trạng thái; bấm Gợi ý SKU, kiểm/sửa rồi lưu. Bốn dòng trống mỗi lượt cho khai báo biến thể; lưu xong có thể thêm tiếp. Ảnh tối đa 5 MiB; định dạng JPEG/PNG/WebP. Sản phẩm chưa có bảng giá hiệu lực chỉ hiện ghi chú chưa được bán.

Lỗi ngay dưới trường; nhãn trạng thái từ get_*_display. Nút xóa chỉ hiện khi Ctrl xác nhận chưa phát sinh; dùng dialog xác nhận chung, POST có CSRF; GET thao tác không làm gì và trả 405. Mọi quyền vẫn kiểm tại Ctrl, không chỉ dựa menu/nút.


## 8.11. Bảng giá UC26 (lát 1.4)

Tab Bảng giá và menu MOQ và bậc giá đã bật liên kết thật; từ tab Sản phẩm chọn Giá sỉ của một sản phẩm. Màn hình Bảng giá có Phiên bản đang hiệu lực (ngày, MOQ, các bậc), Tạo phiên bản bảng giá mới, Lịch sử phiên bản; phiên bản tương lai ghi Đã lên lịch. Tất cả phiên bản đã lưu chỉ đọc; thay lịch cùng ngày qua form tạo phiên bản mới. Các dòng hiển thị Từ/Đến (không giới hạn)/Đơn giá, dùng bộ lọc tiền chung.

Form mới: MOQ, Ngày hiệu lực, các dòng số lượng từ/đến/đơn giá. Nút Thêm dòng bậc giá dùng POST chỉ thêm ô nhập, không ghi dữ liệu hoặc giới hạn ngầm ở bốn dòng mặc định. Lỗi A1 và lỗi CSDL hiện tại dòng. A2 hiện cảnh báo ở dòng giá tăng và ô Tôi xác nhận ... có chủ đích; chưa xác nhận không ghi. Không thêm khuyến mãi hay chiết khấu. Nút lưu POST có CSRF, chỉ QUAN_TRI.


## 8.12. UC01/UC03 (lát 1.1)

KH-01 có link Đăng ký khách sỉ thật. Form đăng ký đúng tám trường UC01, mã số thuế không bắt buộc; lỗi tại trường, giữ dữ liệu ngoài mật khẩu; email/SĐT trùng hiện gợi ý và link Đăng nhập. Đăng ký thành công hiện thông báo ở KH-01.

Ở cả layout khách và nội bộ, bấm tên tài khoản trên thanh trên mở menu Đổi mật khẩu, nút này mở dialog. Ba ô: Mật khẩu cũ, Mật khẩu mới, Nhập lại mật khẩu mới. Nút Lưu POST /doi-mat-khau có CSRF. Lỗi không ghi và tự mở lại dialog; thành công về trang chủ đúng vai trò với thông báo. Không thêm màn hình nghiệp vụ hay chức năng ngoài UC01/UC03.


## 8.12. UC27/UC28 – lát 1.5 và 1.2 (đã nghiệm thu, mốc 1)

Menu Chính sách hạng và Người dùng, phân quyền đã bật thật; tab Người dùng nối cùng màn hình UC28. Giữ menu/thứ tự Hình 6.9, Bảng 6.3, không thêm module. NB-04 có bảng sáu cột Hạng, Doanh số 12 tháng, Chiết khấu, Hạn mức, Thời hạn nợ, Hiệu lực từ; Đồng ghi Trả trước. Form phiên bản có Ngưỡng từ, Chiết khấu (%), Hạn mức, Thời hạn nợ (ngày), Hiệu lực từ; thông báo rõ hạng kèm. Nút Xem lịch sử xét hạng và form điều chỉnh thủ công có lý do. Dùng luoi-form/bảng/nút chính xanh của forme.css.

UC28 danh sách nhân viên và khách, chỉ lọc Vai trò/Trạng thái; thêm nhân viên, sửa, khóa/mở khóa, không có xóa. Mật khẩu tạm hiện đúng một lần trong phản hồi tạo thành công, không hiện khi mở lại trang sửa. Q8(a) buộc nhân viên có cờ tới hộp thoại UC03 trước các trang khác; vẫn có đăng xuất POST.


## 8.13. KH-02/KH-03/KH-04 – UC04–UC06 (lát 2.1/2.2)

Đã mở Hình 6.2–6.4: KH-02 lưới thẻ ảnh/tên/MOQ/giá thấp nhất/nhãn tình trạng, vùng trái danh mục và bộ lọc từ khóa/màu/kích thước/khoảng giá, sắp xếp Mới nhất, phân trang 8 thẻ; giảm cột trên màn hình nhỏ. Ảnh lấy từ thư mục đã lưu bởi UC25, chưa có ảnh thì khung “Ảnh sản phẩm” theo phác thảo; không tự sinh ảnh mới.

KH-03 ảnh/mô tả/MOQ, bảng số lượng/đơn giá/Sau CK hạng hiện tại, lưới màu × size. Chỉ nhãn Còn hàng/Sắp hết/Hết hàng, không con số tồn hay data/JSON chứa tồn; ngừng bán không cho nhập. Không tính nghiệp vụ bằng JS; nhập và gửi UC06 để server cộng tổng/kiểm MOQ/tính giá tại giỏ. Ô trống là không chọn, không ép ô nhập theo MOQ.

KH-04 phần giỏ giữ sáu cột Sản phẩm/Biến thể/SL/MOQ/Đơn giá bậc/Thành tiền; nhóm sản phẩm, tổng/MOQ dạng 100/50, sửa/xóa dòng, cảnh báo thiếu N hoặc ngừng bán. Chỉ Tạm tính tiền hàng, các nhóm chưa tính giá có — và ghi rõ; không hiển thị phần thanh toán/phí/chiết khấu/hạn mức/người nhận của UC07 trước lát 2.3. Từ lát2.3, nút Đặt hàng bật thật tới /dat-hang. Menu Sản phẩm/Giỏ hàng là link thật, Giỏ hàng (N) là số dòng đúng khách; Từ2.6, Đơn hàng của tôi bật thật; Công nợ vẫn mờ không link.

Nhãn tổng hợp trên thẻ KH-02 lấy tình trạng tốt nhất trong các biến thể Đang bán theo người dùng chốt 06/12/2026 (docs/07 7.6); lưới KH-03 vẫn là nhãn riêng từng biến thể, không hiển thị số tồn.


## 8.14. KH-04 – UC07 đặt hàng (lát2.3/2.4, chưa commit)

Bố cục Hình6.4: trái bảng giỏ cùng sáu cột và thông tin Người nhận/Điện thoại/Địa chỉ nhận hàng mặc định hồ sơ; phải Hình thức thanh toán, hộp Hạn mức/Dư nợ/Cam kết/Còn khả dụng, Tiền hàng/Chiết khấu hạngX%/Phí vận chuyển/Tổng thanh toán. Mua chịu chỉ hiện khi hạn mức>0; trả trước ghi giữ48giờ, mua chịu thời hạnNngày. Không JS nghiệp vụ.

Nhập hồ sơ/hình thức rồi Xem bảng tổng hợp để lập nháp; trang xác nhận hiển thị đúng nháp, nút Xác nhận đặt hàng. Khác tổng/giá/chính sách thì hiện cảnh báo và yêu cầu xác nhận lại. A2 hiện lý do/còn khả dụng cùng Đồng ý chuyển trả trước hoặc Không đồng ý về giỏ. A1/A3/A4 đưa lỗi về giỏ; A3 có SKU và số khả dụng theo đặc tả. Kết quả ghi mã đơn/trạng thái/tổng, trả trước có Thanh toán ngay mờ ghi lát4.1. Không dựng màn hình UC08/UC09 sớm.


## 8.15. KH-05 – UC09 (lát2.6, chưa commit)

Theo Hình6.5: tiêu đề Mã đơn/đặt lúc/hình thức/hạn giữ + số giờ còn lại, nhãn trạng thái; trái bảng Sản phẩm/Biến thể/SL/Đơn giá/Thành tiền và lịch sử trạng thái, yêu cầu liên quan; phải bảng tiền/trạng thái thanh toán/vận đơn/giao dịch. Nhãn từ get_*_display và mau_trang_thai đúng8.6. Không có con số tồn kho. Danh sách chỉ một lọc trạng thái, mới nhất trước; không thêm tìm kiếm/phân trang/bộ lọc khác.

Đơn hàng của tôi bật link /don-hang, thành công đặt hàng có Xem chi tiết đơn. Thanh toán ngay và Yêu cầu hủy / trả / đổi theo điều kiện docs/05 5.13, vẫn mờ/không thực hiện, ghi lát4.1/5.1. Toàn bộ UC09 chỉ đọc; không dựng màn hình thanh toán/yêu cầu sớm.

### Kho – lát3.1

Nhập thành phẩm dùng layout nội bộ, thanh tab NB-02; mục chưa có màn hình giữ mờ không href. Form chọn/quét bằng ô SKU, số lượng, giá vốn; thêm dòng/tính/xác nhận ở server, không JS nghiệp vụ. Phiếu xác nhận hiện snapshot bình quân sau dòng và tồn/bình quân hiện tại, không nút sửa/xóa.

### Kho – lát3.2

Tra cứu tồn: một ô SKU hoặc tên sản phẩm, ba số tồn, giá vốn bình quân chỉ KHO. Chọn SKU thấy mã đơn/số lượng/hạn giữ, năm dòng nhập và năm dòng xuất xác nhận mới nhất; ghi thời điểm dữ liệu. Menu Tra cứu tồn kho bật thật cho KHO/BAN_HANG. Không kết quả gợi ý tìm theo tên sản phẩm. Không thêm bộ lọc khác.

### Kho – lát3.3

NB-02 theo Hình6.7: Chờ xuất kho, chuẩn bị, phiếu lấy hàng có SKU/biến thể/theo đơn/đã quét/giá vốn BQ/tình trạng. Một ô "Quét mã vạch SKU…" kèm ô Số lượng mặc định 1; Enter gửi POST cộng dồn (session phía máy chủ) rồi bảng tính lại Đủ / Thiếu N / Lệch N, không JS nghiệp vụ; đủ mới mở Xác nhận xuất kho, chưa đủ có Báo thiếu hàng. Phiếu đã xuất hiện mã/ngày/tổng và giá vốn snapshot, không sửa/xóa. Nhập thành phẩm/Tra cứu tồn đã bật; Nhận hàng trả/hoàn và Kiểm kê còn mờ lát5.2/6.1.

### Bán hàng – lát3.4

NB-01 tab Giao hàng theo bố cục Hình 6.6 (hình chỉ vẽ tab Đơn ngoại lệ): tiêu đề "Hàng đợi bán hàng – Giao hàng" ghép từ tiêu đề Hình 6.6 và mục menu; mô tả lấy UC13 mô tả. Bảng Đã xuất kho (Mã đơn, Khách hàng, Thanh toán, Tổng, Vận đơn, nút Tạo vận đơn / Xác nhận bàn giao / Nhập mã vận đơn thủ công) và bảng Đang giao (vận đơn, trạng thái giao, ngày bàn giao, Cập nhật thủ công trong details). Nhãn trạng thái vận đơn theo 8.6. Tab Đơn ngoại lệ, Yêu cầu hủy/trả/đổi mờ, ghi lát 4.4/5.1.

### Tài chính – lát 4.1–4.3 (chưa commit)

KH-05 và trang đặt hàng thành công: nút "Thanh toán ngay" là form POST thật (UC07 b10, UC09 b4). Trang "Kết quả thanh toán" (cổng khách hàng) ghi mã giao dịch, số tiền, nhãn trạng thái giao dịch theo 8.6 và một câu theo nhánh UC08 (thành công / thất bại / chờ xác minh / cần Kế toán kiểm tra), nút thử lại khi thất bại. Trang Công nợ của khách (UC11): bốn thẻ cùng chữ Hình 6.8 (Hạn mức, Dư nợ phải thu, Cam kết mua chịu, Hạn mức còn khả dụng) dùng `.cards`, bảng khoản phải thu theo ngày đến hạn có ô số tiền và nút "Trả nợ", bảng "Lịch sử thanh toán"; không có khoản thì ghi "Không có khoản phải trả" (UC11 A1). NB-03 "Công nợ khách hàng" theo Hình 6.8: tiêu đề "Công nợ khách hàng – {cửa hàng} (Hạng {hạng})", "Số liệu tại", ô chọn khách và bộ lọc, bốn thẻ, bảng Đơn / Ngày ghi nhận / Ngày đến hạn / Số gốc / Đã thu / Số dư / Trạng thái ("Quá hạn N ngày") / Số ngày quá hạn, liên kết "Ghi thu", nút "Xuất danh sách nhắc nợ". Hình 6.8 đặt form ghi thu cạnh bảng; ở đây form nằm ở tab "Ghi nhận thu" (menu riêng, Bảng 6.3) và liên kết "Ghi thu" mở sẵn đúng khoản. Tab Ghi nhận thu: nhãn form theo Hình 6.8 ("Ghi nhận thanh toán thủ công", "Số tiền", "Phương thức", "Mã tham chiếu ngân hàng", "Chứng từ", nút "Xác nhận ghi thu"); "Ngày thu" từ UC19 b2; nhãn "Đơn trả trước / khoản phải thu" ghép từ UC19 b1; lựa chọn dạng "DH-… · còn …" như hình. Danh sách "Giao dịch cần đối soát" (Q3) có nút Xác nhận / Từ chối mờ, ghi lát 4.8.
