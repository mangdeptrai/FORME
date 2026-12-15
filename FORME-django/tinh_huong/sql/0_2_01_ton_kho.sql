BEGIN;
\set QUIET on
\ir 0_2_du_lieu_kiem_tra.sql
\set QUIET off
INSERT INTO ton_kho (id,bien_the_id,ton_thuc_te,ton_da_giu,gia_von_binh_quan,updated_at)
VALUES (-900001,-900001,5,6,70,now());
ROLLBACK;
