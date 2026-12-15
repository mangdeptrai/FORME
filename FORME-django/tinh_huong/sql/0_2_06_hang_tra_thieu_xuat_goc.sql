BEGIN;
\set QUIET on
\ir 0_2_du_lieu_kiem_tra.sql
\set QUIET off
INSERT INTO phieu_nhap
 (id,ma_phieu,loai,ngay_nhap,nhan_vien_id,trang_thai,phieu_xuat_goc_id)
VALUES (-900001,'QA02PN','HANG_TRA',now(),-900002,'NHAP',NULL);
ROLLBACK;
