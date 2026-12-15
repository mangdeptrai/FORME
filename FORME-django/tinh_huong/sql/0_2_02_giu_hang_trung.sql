BEGIN;
\set QUIET on
\ir 0_2_du_lieu_kiem_tra.sql
\set QUIET off
INSERT INTO giu_hang (id,don_hang_id,bien_the_id,so_luong,trang_thai)
VALUES (-900001,-900001,-900001,1,'DANG_GIU');
INSERT INTO giu_hang (id,don_hang_id,bien_the_id,so_luong,trang_thai)
VALUES (-900002,-900001,-900001,1,'DANG_GIU');
ROLLBACK;
