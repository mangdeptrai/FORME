# Đối chiếu màn hình – hợp đồng tích hợp

Nguồn: `docs/03-doi-chieu-usecase.md` trong ZIP tài liệu nhóm. Đây là route mục tiêu Spring MVC, không phải API đang hoạt động. Tên biến form, model attribute và cấu trúc DTO phải thống nhất với backend.

| Màn hình HTML | Use Case | GET mục tiêu | Lớp biên |
|---|---|---|---|
| `pages/dashboard.html` | UC24 | `/noi-bo/dashboard` | `FormBaoCao` |
| `pages/don-ngoai-le.html` | UC12 · NB-01 | `/noi-bo/ban-hang/ngoai-le` | `FormDonNgoaiLe` |
| `pages/giao-hang.html` | UC13 | `/noi-bo/ban-hang/giao-hang` | `FormGiaoHang` |
| `pages/yeu-cau-huy-tra-doi.html` | UC14 | `/noi-bo/ban-hang/yeu-cau` | `FormXetDuyetYeuCau` |
| `pages/nhap-thanh-pham.html` | UC15 | `/noi-bo/kho/nhap-thanh-pham` | `FormNhapKho` |
| `pages/xuat-kho.html` | UC16 · NB-02 | `/noi-bo/kho/xuat-kho` | `FormXuatKho` |
| `pages/nhan-hang-tra.html` | UC17 | `/noi-bo/kho/nhan-hang` | `FormNhanHangTra` |
| `pages/kiem-ke.html` | UC18 | `/noi-bo/kho/kiem-ke` | `FormKiemKe` |
| `pages/tra-cuu-ton.html` | UC29 | `/noi-bo/ton-kho` | `FormTraCuuTon` |
| `pages/ghi-thu.html` | UC19 | `/noi-bo/tai-chinh/ghi-thu` | `FormGhiThu` |
| `pages/cong-no.html` | UC20 · NB-03 | `/noi-bo/tai-chinh/cong-no` | `FormCongNo` |
| `pages/hoan-tien.html` | UC21 | `/noi-bo/tai-chinh/hoan-tien` | `FormHoanTien` |
| `pages/chi-phi.html` | UC22 | `/noi-bo/tai-chinh/chi-phi` | `FormChiPhi` |
| `pages/doanh-thu.html` | UC23.1 | `/noi-bo/bao-cao/doanh-thu` | `FormBaoCao` |
| `pages/bao-cao-cong-no.html` | UC23.2 | `/noi-bo/bao-cao/cong-no` | `FormBaoCao` |
| `pages/bao-cao-ton-kho.html` | UC23.3 | `/noi-bo/bao-cao/ton-kho` | `FormBaoCao` |
| `pages/ket-qua-kinh-doanh.html` | UC23.4 | `/noi-bo/bao-cao/ket-qua-kinh-doanh` | `FormBaoCao` |
| `pages/gia-lap-van-chuyen.html` | DEMO · UC13 | `(trang giả lập, cần thống nhất route)` | `VanChuyenAdapter` |
