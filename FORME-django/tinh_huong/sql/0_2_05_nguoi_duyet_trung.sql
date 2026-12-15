BEGIN;
\set QUIET on
\ir 0_2_du_lieu_kiem_tra.sql
\set QUIET off
INSERT INTO de_nghi_hoan_tien
 (id,don_hang_id,nguon_phat_sinh,so_tien,trang_thai,nguoi_lap_id,nguoi_duyet_id,created_at)
VALUES (-900002,-900001,'NGOAI_LE',10,'CHO_DUYET',-900002,-900002,now());
ROLLBACK;
