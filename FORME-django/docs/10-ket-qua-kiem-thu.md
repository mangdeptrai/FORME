# 10. Kết quả kiểm thử 34 tình huống TC01–TC34 (lát 8.1)

Cột "Tình huống" và "Kết quả mong đợi" chép nguyên văn RPN3 Phụ lục, bảng kịch bản kiểm thử. Mỗi TC có ít nhất một
test tự động kiểm đúng kết quả mong đợi (đã đọc lại phần assert từng test ở lát 8.1). Cột "Kết quả" lấy từ lần chạy
toàn bộ `python manage.py test --noinput` ghi ở cuối file.

Ghi chú rà soát 8.1:
- TC10: test cũ dùng đơn ví dụ xuyên suốt 10.820.000 (còn 4.820.000), chưa đúng con số RPN3 → **viết test bổ sung**
  `test_tc10_dung_so_rpn3_chuyen_6_trieu_cho_don_10_trieu_con_4_trieu` (dàn dựng trên CSDL test đơn tổng 10.000.000,
  chuyển 6.000.000, màn hình hiện "Còn phải thu: 4.000.000 đ", không bắt đầu xuất kho được).
- TC20: vế "Không cho di chuyển SKU trong lượt đếm" kiểm ở `test_tc34_xuat_trong_luot_dem_phai_cho_chot` (xuất và nhập SKU
  đang đếm đều bị chặn) và `test_a2_phieu_chua_xac_nhan_va_sku_dang_kiem_ke` (di chuyển ngoài quy trình chặn chốt).
- TC06, TC07 chạy đồng thời thật trên PostgreSQL (`TransactionTestCase`, năm vòng).

| Mã TC | Tình huống (RPN3) | Kết quả mong đợi (RPN3) | Test tự động (tệp::hàm) | Kết quả |
| --- | --- | --- | --- | --- |
| TC01 | Khách đặt 49 áo A khi MOQ của A là 50 | Không tạo đơn; báo sản phẩm A còn thiếu 1 áo. | `tinh_huong/test_uc07_dat_hang.py::test_tc01_49_ao_a_thieu1_khong_tao_don` | Đạt |
| TC02 | Đặt 50 áo A đen và 50 áo A trắng | Cộng gộp thành 100 áo của sản phẩm A; áp dụng bậc giá 100–299. | `tinh_huong/test_uc07_dat_hang.py::test_tc02_50_den_50_trang_tong100_bac100_299_nhap_chua_ghi_db` | Đạt |
| TC03 | Đặt 30 áo A và 30 áo B, cả hai có MOQ 50 | Không cộng chéo giữa hai sản phẩm; cả A và B đều chưa đạt MOQ. | `tinh_huong/test_uc07_dat_hang.py::test_tc03_khong_cong_cheo_30_ao_a_30_ao_b` | Đạt |
| TC04 | Khách Bạc đặt đơn theo ví dụ xuyên suốt | Tổng 10.820.000 đ; nghĩa vụ sau đặt 19.320.000 đ; hạn mức còn 680.000 đ. | `tinh_huong/test_uc07_dat_hang.py::test_tc04_10820000_nghia_vu19320000_con680000_sql_doc_lap`<br>`tinh_huong/test_uc11_uc20_cong_no.py::test_uc20_cua_hang_b_bon_the_khop_hinh_6_8_va_tc04_con_680000` | Đạt |
| TC05 | Khách có nợ quá hạn chọn mua chịu | Từ chối mua chịu; vẫn cho chọn trả trước. | `tinh_huong/test_uc07_dat_hang.py::test_tc05_no_qua_han_tu_choi_mua_chiu_chuyen_tra_truoc_http`<br>`tinh_huong/test_47_tac_vu_no_hang.py::test_chuyen_no_qua_han_va_tc05_chan_mua_chiu` | Đạt |
| TC06 | Hai khách cùng lúc đặt vượt số tồn của một SKU | Chỉ đơn đến trước được giữ hàng; tồn khả dụng không âm. | `tinh_huong/test_uc07_dong_thoi.py::test_tc06_hai_khach_50_tren_kha_dung60_nam_vong` | Đạt |
| TC07 | Hai đơn mua chịu của cùng khách gửi đồng thời | Xử lý lần lượt theo khóa hồ sơ tín dụng; không chấp nhận cả hai nếu tổng vượt hạn mức. | `tinh_huong/test_uc07_dong_thoi.py::test_tc07_cung_khach_chi_du_mot_don_nam_vong` | Đạt |
| TC08 | Chính sách hạng thay đổi sau khi khách đã đặt đơn | Đơn cũ giữ nguyên tỷ lệ chiết khấu và thời hạn nợ đã chụp. | `tinh_huong/test_uc07_dat_hang.py::test_tc08_don_chup_3_phan_tram_15_ngay_khong_doi_sau_chinh_sach`<br>`tinh_huong/test_47_tac_vu_no_hang.py::test_tc08_don_tao_truoc_khi_doi_hang_giu_chiet_khau_cu`<br>`tinh_huong/test_uc27_chinh_sach.py::test_bac_60_tr_tao_dung_mot_dong_kem_va_khong_sua_cu_tc08` | Đạt |
| TC09 | Cổng thanh toán gửi cùng một kết quả hai lần | Chỉ một khoản thu; trạng thái đơn không đổi lần hai. | `tinh_huong/test_uc08_thanh_toan.py::test_tc09_thanh_cong_hai_lan_mot_khoan_thu_bo_han_giu_san_sang_xuat` | Đạt |
| TC10 | Khách chuyển 6 triệu cho đơn trả trước 10 triệu | Đơn ở Thu một phần, chưa được xuất kho; hiển thị còn phải thu 4 triệu. | `tinh_huong/test_uc19_ghi_thu.py::test_tc10_dung_so_rpn3_chuyen_6_trieu_cho_don_10_trieu_con_4_trieu` (bổ sung lát 8.1)<br>`tinh_huong/test_uc19_ghi_thu.py::test_tc10_chuyen_thieu_thu_mot_phan_khong_xuat_kho_roi_thu_du` | Đạt |
| TC11 | Khách đã chuyển 6 triệu cho đơn 10 triệu rồi đơn bị hủy | NV lập đề nghị hoàn 6 triệu; Kế toán khác người lập mới được duyệt. | `tinh_huong/test_uc21_hoan_tien.py::test_tc11_thu_6_trieu_huy_lap_de_nghi_ke_toan_khac_nguoi_lap_duyet_hoan_thu_cong`<br>`tinh_huong/test_51_yeu_cau_huy.py::test_tc11_thu_6_trieu_khach_yeu_cau_huy_nv_duyet_lap_de_nghi_ke_toan_duyet_hoan_yeu_cau_hoan_tat` | Đạt |
| TC12 | Khách thanh toán đủ sau khi đơn đã quá hạn giữ | Tạo bản ghi giữ hàng mới; đủ hàng thì đơn sẵn sàng xuất, thiếu hàng chuyển ngoại lệ. | `tinh_huong/test_uc12_ngoai_le.py::test_tc12_thanh_toan_du_khi_qua_han_giu_du_hang_va_thieu_hang`<br>`tinh_huong/test_uc12_ngoai_le.py::test_tc12_qua_ghi_thu_thu_cong_uc19` | Đạt |
| TC13 | Kết quả thanh toán về sau khi đơn đã hủy | Ghi nhận khoản thu, không khôi phục đơn; đơn vào danh sách Tiền chờ hoàn. | `tinh_huong/test_uc12_ngoai_le.py::test_tc13_tc33_tien_ve_sau_huy_tien_cho_hoan_va_lap_de_nghi` | Đạt |
| TC14 | Ghi thu 2 triệu cho khoản phải thu còn 1 triệu | Chặn số tiền vượt số dư; số dư không âm. | `tinh_huong/test_uc19_ghi_thu.py::test_tc14_ghi_2_trieu_khoan_con_1_trieu_bi_chan_so_du_khong_am` | Đạt |
| TC15 | Hoàn qua cổng không nhận được kết quả | Giao dịch HOAN Chờ xác minh; không cho hoàn lại đến khi đối soát xác nhận chưa hoàn. | `tinh_huong/test_uc21_hoan_tien.py::test_tc15_khong_nhan_ket_qua_cho_xac_minh_doi_soat_roi_thu_lai` | Đạt |
| TC16 | Quét thiếu một SKU khi xuất kho | Chặn xuất nguyên đơn; không trừ tồn SKU nào. | `tinh_huong/test_uc16_xuat_kho.py::test_tc16_thieu_mot_sku_khong_tru_bat_ky_sku_ngoai_le_q5` | Đạt |
| TC17 | Nhấn xác nhận xuất kho hai lần | Trả phiếu đã có; không trừ tồn lần hai. | `tinh_huong/test_uc16_xuat_kho.py::test_tc17_xac_nhan_hai_lan_mot_phieu_chi_tru_mot_lan` | Đạt |
| TC18 | Đơn vị vận chuyển báo giao thành công hai lần | Một bút toán BAN_HANG; một khoản phải thu nếu mua chịu. | `tinh_huong/test_uc13_giao_hang.py::test_luong_chinh_mua_chiu_va_tc18_gui_hai_lan` | Đạt |
| TC19 | Kiểm kê thiếu hàng đang được giữ cho đơn | Giải phóng phần giữ bị ảnh hưởng trong cùng giao dịch; đơn chuyển ngoại lệ. | `tinh_huong/test_61_kiem_ke.py::test_tc19_giam_giai_phong_phan_giu_don_vao_ngoai_le` | Đạt |
| TC20 | Chốt đếm xong, cho SKU hoạt động lại rồi xuất thêm trước khi duyệt | Cộng chênh lệch vào tồn hiện tại, không ghi đè; duyệt lần hai bị chặn. Không cho di chuyển SKU trong lượt đếm. | `tinh_huong/test_61_kiem_ke.py::test_tc20_cong_chenh_lech_vao_ton_hien_tai_duyet_lan_hai_bi_chan`<br>`tinh_huong/test_61_kiem_ke.py::test_tc34_xuat_trong_luot_dem_phai_cho_chot` (vế "không cho di chuyển SKU trong lượt đếm") | Đạt |
| TC21 | Người lập phiếu kiểm kê tự duyệt | Chặn thao tác theo kiểm soát tách nhiệm. | `tinh_huong/test_61_kiem_ke.py::test_tc21_nguoi_lap_tu_duyet_bi_chan` | Đạt |
| TC22 | Khách trả 10 áo của đơn trong ví dụ xuyên suốt | Giảm tiền hàng 1.067.000 đ; đảo giá vốn 700.000 đ; không hoàn phí vận chuyển. | `tinh_huong/test_53_tra_hang.py::test_tc22_tra_10_ao_giam_tien_hang_1067000_dao_gia_von_700000` | Đạt |
| TC23 | Trả hàng trị giá 5 triệu khi khoản phải thu còn 2 triệu | Giảm nợ 2 triệu về 0; NV lập đề nghị hoàn 3 triệu. | `tinh_huong/test_53_tra_hang.py::test_tc23_tra_5_trieu_no_con_2_trieu_giam_no_2_trieu_de_nghi_3_trieu` | Đạt |
| TC24 | Đổi hàng, áo cũ bị lỗi sản xuất | DOI_HANG +5; chi phí hỏng 70; tổng 145 theo Bảng 5.12. | `tinh_huong/test_54_doi_hang.py::test_bang_512_dong_2_tc24_ao_cu_loi_sx_tong_145` | Đạt |
| TC25 | Giao hàng đổi thất bại, khách không nhận | Áo mới nhập lại theo phiếu xuất đổi; TRA_HANG đảo giá vốn 75; giảm nợ hoặc lập đề nghị hoàn. | `tinh_huong/test_54_doi_hang.py::test_bang_512_dong_3_tc25_tc32_giao_doi_that_bai_tra_truoc_tu_lap_de_nghi`<br>`tinh_huong/test_54_doi_hang.py::test_bang_512_dong_4_tc25_loi_sx_that_bai_mua_chiu_giam_no` | Đạt |
| TC26 | Khách gửi yêu cầu trả vào ngày thứ 7, NV duyệt ngày thứ 9 | Yêu cầu vẫn hợp lệ vì hạn được xét tại thời điểm gửi. | `tinh_huong/test_53_tra_hang.py::test_tc26_gui_ngay_7_duyet_ngay_9_van_hop_le` | Đạt |
| TC27 | Khách mở đơn của khách khác | Từ chối truy cập và ghi nhật ký. | `tinh_huong/test_uc09_don_hang.py::test_tc27_khach_khac_403_mot_dong_log_khong_lo_noi_dung` | Đạt |
| TC28 | Lập báo cáo tồn tại một ngày trước khi giá vốn thay đổi | Dùng giá vốn bình quân sau dòng nhập cuối cùng trước ngày chốt. | `tinh_huong/test_71_bao_cao.py::test_tc28_ton_kho_ngay_truoc_khi_gia_von_doi` | Đạt |
| TC29 | Đối chiếu Dashboard với báo cáo cùng kỳ | Các chỉ tiêu cùng kỳ khớp nhau. | `tinh_huong/test_73_dashboard.py::test_tc29_the_khop_bao_cao_cung_ky`<br>`tinh_huong/test_vi_du_xuyen_suot_35.py::test_buoc_1_den_8` (bước 9) | Đạt |
| TC30 | Đã thu 1.000.000 đ; đề nghị A 600.000 đ đã hoàn 400.000 đ; đề nghị B 400.000 đ | Tổng nghĩa vụ A + B = 1.000.000 đ; B hợp lệ. Không cộng lại 400.000 đ HOAN của A. Phần A còn thực hiện tối đa 200.000 đ. | `tinh_huong/test_uc21_hoan_tien.py::test_tc30_dung_tung_con_so` | Đạt |
| TC31 | Nhận trả 10 áo thành hai đợt 4 và 6 áo; giá trả 100.000 đ/áo | Đợt đầu chưa chốt tài chính. Sau đợt hai, TRA_HANG và nghĩa vụ trả = 1.000.000 đ một lần; gọi chốt lại không tăng số tiền. | `tinh_huong/test_53_tra_hang.py::test_tc31_hai_dot_4_va_6_chot_mot_lan_1000000` | Đạt |
| TC32 | Giao hàng đổi thành công hoặc thất bại rồi thu hồi | Thành công không ghi TRA_HANG. Thất bại chưa thu hồi giữ Đang giao hàng đổi; xử lý đủ hàng mới chốt TRA_HANG và nghĩa vụ hoàn nếu có. | `tinh_huong/test_54_doi_hang.py::test_bang_512_dong_1_doi_ao_cu_dat_giao_thanh_cong_tc32`<br>`tinh_huong/test_54_doi_hang.py::test_bang_512_dong_3_tc25_tc32_giao_doi_that_bai_tra_truoc_tu_lap_de_nghi` | Đạt |
| TC33 | Đơn đã hủy nhận thêm một khoản chuyển tiền có chứng từ hợp lệ | Ghi THU một lần và đưa vào Tiền chờ hoàn; đơn vẫn Đã hủy, không có giữ hàng mới hoặc lệnh Sẵn sàng xuất kho. | `tinh_huong/test_uc12_ngoai_le.py::test_tc13_tc33_tien_ve_sau_huy_tien_cho_hoan_va_lap_de_nghi` | Đạt |
| TC34 | Bắt đầu đếm SKU có 100 áo; yêu cầu xuất 20 áo đến trong lượt đếm | Yêu cầu xuất chờ đến khi chốt số đếm 100. Sau đó xuất 20, tồn còn 80; chênh lệch kiểm kê bằng 0. | `tinh_huong/test_61_kiem_ke.py::test_tc34_xuat_trong_luot_dem_phai_cho_chot` | Đạt |

## Lần chạy toàn bộ `python manage.py test --noinput` (nguyên văn)

Chạy ngày 09/12/2026 trên CSDL test PostgreSQL của Django (không đụng `Webbansiquanao`):

```
Creating test database for alias 'default'...

Found 309 test(s).
System check identified no issues (0 silenced).
.................................................................................................................................................................................................................................................................................................................
[test_52_dong_thoi] chạy tự do, bên thắng mỗi vòng: ['ban_giao', 'ban_giao', 'ban_giao']
....
----------------------------------------------------------------------
Ran 309 tests in 613.379s

OK
Destroying test database for alias 'default'...
```

