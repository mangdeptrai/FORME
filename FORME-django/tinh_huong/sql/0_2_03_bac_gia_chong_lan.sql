BEGIN;
\set QUIET on
\ir 0_2_du_lieu_kiem_tra.sql
\set QUIET off
INSERT INTO bac_gia_si (id,san_pham_id,so_luong_tu,so_luong_den,don_gia,ngay_hieu_luc)
VALUES (-900001,-900001,50,199,120000,DATE '2026-12-06');
INSERT INTO bac_gia_si (id,san_pham_id,so_luong_tu,so_luong_den,don_gia,ngay_hieu_luc)
VALUES (-900002,-900001,100,299,110000,DATE '2026-12-06');
ROLLBACK;
