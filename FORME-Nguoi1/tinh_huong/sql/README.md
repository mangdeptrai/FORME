# Kiểm chứng lược đồ lát 0.2

Mỗi file `0_2_01_...sql` đến `0_2_06_...sql` tự mở `BEGIN`, nạp dữ liệu kiểm tra bằng
`\ir 0_2_du_lieu_kiem_tra.sql`, thực hiện câu lệnh vi phạm rồi `ROLLBACK`.
Chỉ chạy sáu file tình huống; file dữ liệu dùng chung không phải điểm chạy độc lập.

Tại thư mục chứa `manage.py`, trong terminal đã nhận các biến môi trường của dự án:

```powershell
.\.venv\Scripts\python.exe manage.py dbshell -- -X -P pager=off -v ON_ERROR_STOP=0 -f tinh_huong/sql/0_2_01_ton_kho.sql
```

Thay tên file để chạy các tình huống còn lại. `ON_ERROR_STOP=0` là có chủ ý để psql tiếp tục
đến `ROLLBACK` sau lỗi PostgreSQL dự kiến. Mỗi tình huống phải có đúng một lỗi, đúng tên ràng buộc
và kết thúc bằng `ROLLBACK`; không kết luận đạt chỉ từ mã thoát psql.

| File | Ràng buộc phải chặn |
| --- | --- |
| 0_2_01_ton_kho.sql | ck_ton_kho_so_luong |
| 0_2_02_giu_hang_trung.sql | uq_giu_hang_dang_giu_don |
| 0_2_03_bac_gia_chong_lan.sql | ex_bac_gia_si_khong_chong_lan |
| 0_2_04_hoan_thieu_goc.sql | ck_giao_dich_hoan_lien_ket |
| 0_2_05_nguoi_duyet_trung.sql | ck_de_nghi_hoan_tach_nhiem |
| 0_2_06_hang_tra_thieu_xuat_goc.sql | ck_phieu_nhap_xuat_goc |

ID âm tường minh chỉ phục vụ kiểm tra để không tiêu thụ sequence. Dữ liệu giả được rollback hết.
Đây là kiểm chứng lược đồ 0.2, chưa phải các test nghiệp vụ TC01–TC34.
