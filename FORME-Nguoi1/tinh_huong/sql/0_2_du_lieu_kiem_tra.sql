-- Dữ liệu kỹ thuật tạm trong BEGIN/ROLLBACK; dùng ID âm để không tăng sequence.
-- '!' là mật khẩu vô hiệu theo Django, không phải mật khẩu thật.
INSERT INTO nguoi_dung
 (id,ten_dang_nhap,mat_khau_bam,ho_ten,email,so_dien_thoai,trang_thai,so_lan_sai,created_at,updated_at,phai_doi_mat_khau)
VALUES
 (-900001,'qa02_khach','!','Khach kiem tra',NULL,NULL,'HOAT_DONG',0,now(),now(),false),
 (-900002,'qa02_nhanvien','!','Nhan vien kiem tra',NULL,NULL,'HOAT_DONG',0,now(),now(),false);
INSERT INTO hang_khach_hang (id,ma_hang,ten_hang)
 VALUES (-900001,'QA02','Hang kiem tra');
INSERT INTO khach_hang (id,ma_khach_hang,ten_cua_hang,dia_chi,hang_khach_hang_id)
 VALUES (-900001,'QA02KH','Cua hang kiem tra','Dia chi kiem tra',-900001);
INSERT INTO nhan_vien (id,ma_nhan_vien,vai_tro)
 VALUES (-900002,'QA02NV','KE_TOAN');
INSERT INTO danh_muc (id,ma_danh_muc,ten_danh_muc,trang_thai)
 VALUES (-900001,'QA02DM','Danh muc kiem tra','DANG_DUNG');
INSERT INTO san_pham (id,ma_san_pham,ten_san_pham,danh_muc_id,moq,trang_thai)
 VALUES (-900001,'QA02SP','San pham kiem tra',-900001,50,'DANG_BAN');
INSERT INTO bien_the (id,san_pham_id,sku,mau_sac,kich_thuoc,trang_thai)
 VALUES (-900001,-900001,'QA02SKU','Den','M','DANG_BAN');
INSERT INTO don_hang
 (id,ma_don,khach_hang_id,hinh_thuc_tt,trang_thai,trang_thai_tt,
 ten_nguoi_nhan,sdt_nhan,dia_chi_nhan,ma_hang_ap_dung,ty_le_chiet_khau,so_ngay_no,
 tien_hang,tien_chiet_khau,phi_van_chuyen,tong_thanh_toan,so_lan_giu_lai,created_at)
 VALUES (-900001,'QA02DH',-900001,'TRA_TRUOC','CHO_THANH_TOAN','CHUA_THU',
 'Nguoi nhan kiem tra','0000000000','Dia chi kiem tra','DONG',0,0,100,0,0,100,0,now());
INSERT INTO de_nghi_hoan_tien
 (id,don_hang_id,nguon_phat_sinh,so_tien,trang_thai,nguoi_lap_id,created_at)
 VALUES (-900001,-900001,'NGOAI_LE',10,'CHO_DUYET',-900002,now());
