BEGIN;
\set QUIET on
\ir 0_2_du_lieu_kiem_tra.sql
\set QUIET off
INSERT INTO giao_dich_thanh_toan
 (id,ma_tham_chieu,loai,phuong_thuc,so_tien,trang_thai,de_nghi_hoan_tien_id,giao_dich_goc_id,thoi_diem)
VALUES (-900001,'QA02HOAN','HOAN','ONLINE',10,'KHOI_TAO',-900001,NULL,now());
ROLLBACK;
