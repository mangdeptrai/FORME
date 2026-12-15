-- SQL viết tay, độc lập với command nạp; công thức RPN3 Bảng 5.14.
SET TIME ZONE 'Asia/Ho_Chi_Minh';
\echo b) Du no, cam ket, han muc, con kha dung, doanh thu 12 thang, qua han
WITH b AS (
    SELECT id, hang_khach_hang_id FROM khach_hang WHERE ma_khach_hang='KH-00125'
), no AS (
    SELECT coalesce(sum(k.so_du),0) AS du_no,
           count(*) FILTER (WHERE k.so_du>0 AND k.ngay_den_han<CURRENT_DATE) AS so_khoan_qua_han
    FROM khoan_phai_thu k JOIN b ON b.id=k.khach_hang_id
), cam AS (
    SELECT coalesce(sum(d.tong_thanh_toan),0) AS cam_ket
    FROM don_hang d JOIN b ON b.id=d.khach_hang_id
    WHERE d.hinh_thuc_tt='MUA_CHIU' AND d.trang_thai NOT IN ('HOAN_THANH','DA_HUY')
), cs AS (
    SELECT c.han_muc FROM chinh_sach_hang c JOIN b ON b.hang_khach_hang_id=c.hang_khach_hang_id
    WHERE c.ngay_hieu_luc<=CURRENT_DATE ORDER BY c.ngay_hieu_luc DESC LIMIT 1
), dt AS (
    SELECT coalesce(sum(g.doanh_thu-g.chiet_khau-g.hang_tra_lai),0) AS doanh_thu_thuan_12_thang
    FROM but_toan_ghi_nhan g JOIN don_hang d ON d.id=g.don_hang_id JOIN b ON b.id=d.khach_hang_id
    WHERE d.trang_thai='HOAN_THANH'
      AND g.ngay_ghi_nhan >= CURRENT_DATE-INTERVAL '12 months' AND g.ngay_ghi_nhan<=CURRENT_DATE
)
SELECT no.du_no, cam.cam_ket, cs.han_muc, cs.han_muc-no.du_no-cam.cam_ket AS con_kha_dung,
       dt.doanh_thu_thuan_12_thang, no.so_khoan_qua_han
FROM no CROSS JOIN cam CROSS JOIN cs CROSS JOIN dt;

\echo c) Doi chieu ton tung SKU
WITH nhap AS (
    SELECT c.bien_the_id, sum(c.so_luong) AS sl FROM chi_tiet_phieu_nhap c
    JOIN phieu_nhap p ON p.id=c.phieu_nhap_id WHERE p.trang_thai='DA_XAC_NHAN' GROUP BY c.bien_the_id
), xuat AS (
    SELECT c.bien_the_id, sum(c.so_luong) AS sl FROM chi_tiet_phieu_xuat c
    JOIN phieu_xuat p ON p.id=c.phieu_xuat_id WHERE p.trang_thai='DA_XAC_NHAN' GROUP BY c.bien_the_id
), giu AS (
    SELECT bien_the_id, sum(so_luong) AS sl FROM giu_hang WHERE trang_thai='DANG_GIU' GROUP BY bien_the_id
)
SELECT b.sku, coalesce(n.sl,0) AS nhap_xac_nhan, coalesce(x.sl,0) AS xuat_xac_nhan,
       t.ton_thuc_te, coalesce(g.sl,0) AS giu_dang_giu, t.ton_da_giu,
       t.ton_thuc_te=coalesce(n.sl,0)-coalesce(x.sl,0) AND t.ton_da_giu=coalesce(g.sl,0) AS khop
FROM bien_the b JOIN ton_kho t ON t.bien_the_id=b.id
LEFT JOIN nhap n ON n.bien_the_id=b.id LEFT JOIN xuat x ON x.bien_the_id=b.id
LEFT JOIN giu g ON g.bien_the_id=b.id ORDER BY b.sku;

\echo c) Cac dong ton lech
SELECT b.sku FROM bien_the b JOIN ton_kho t ON t.bien_the_id=b.id
WHERE t.ton_thuc_te <>
    coalesce((SELECT sum(c.so_luong) FROM chi_tiet_phieu_nhap c JOIN phieu_nhap p ON p.id=c.phieu_nhap_id
              WHERE c.bien_the_id=b.id AND p.trang_thai='DA_XAC_NHAN'),0)
    - coalesce((SELECT sum(c.so_luong) FROM chi_tiet_phieu_xuat c JOIN phieu_xuat p ON p.id=c.phieu_xuat_id
                WHERE c.bien_the_id=b.id AND p.trang_thai='DA_XAC_NHAN'),0)
   OR t.ton_da_giu <> coalesce((SELECT sum(g.so_luong) FROM giu_hang g
                                WHERE g.bien_the_id=b.id AND g.trang_thai='DANG_GIU'),0);

\echo d) Tien tung don
SELECT d.ma_don, d.tien_hang, d.tien_chiet_khau, d.phi_van_chuyen, d.tong_thanh_toan
FROM don_hang d ORDER BY d.created_at;
\echo d) Don hoac dong chi tiet lech
SELECT d.ma_don FROM don_hang d
WHERE d.tong_thanh_toan <> d.tien_hang-d.tien_chiet_khau+d.phi_van_chuyen
   OR d.tien_hang <> coalesce((SELECT sum(c.thanh_tien) FROM chi_tiet_don_hang c WHERE c.don_hang_id=d.id),0)
   OR d.tien_chiet_khau <> round(d.tien_hang*d.ty_le_chiet_khau/100,0)
   OR EXISTS (SELECT 1 FROM chi_tiet_don_hang c WHERE c.don_hang_id=d.id AND c.thanh_tien<>c.so_luong*c.don_gia_si);
\echo d) So du khoan phai thu
SELECT d.ma_don, k.so_tien_goc,
       coalesce((SELECT sum(g.so_tien) FROM giao_dich_thanh_toan g
                 WHERE g.khoan_phai_thu_id=k.id AND g.loai='THU' AND g.trang_thai='THANH_CONG'),0) AS da_thu,
       k.so_du, k.ngay_den_han, k.trang_thai
FROM khoan_phai_thu k JOIN don_hang d ON d.id=k.don_hang_id ORDER BY d.created_at;
\echo d) Cac khoan phai thu lech
SELECT d.ma_don FROM khoan_phai_thu k JOIN don_hang d ON d.id=k.don_hang_id
WHERE k.so_du <> k.so_tien_goc-coalesce((SELECT sum(g.so_tien) FROM giao_dich_thanh_toan g
    WHERE g.khoan_phai_thu_id=k.id AND g.loai='THU' AND g.trang_thai='THANH_CONG'),0);

\echo BR05 tai THOI DIEM TAO moi don (khong dung so_du hoac trang_thai hien tai de hoi quy)
SELECT d.ma_don, d.created_at AS tao_luc, no.du_no_luc_tao, cam.cam_ket_luc_tao,
       d.tong_thanh_toan AS don_moi, cs.han_muc, no.so_khoan_qua_han,
       no.so_khoan_qua_han=0 AND no.du_no_luc_tao+cam.cam_ket_luc_tao+d.tong_thanh_toan<=cs.han_muc AS br05_dat
FROM don_hang d JOIN khach_hang b ON b.id=d.khach_hang_id
CROSS JOIN LATERAL (
    SELECT h.hang_moi_id FROM lich_su_hang h WHERE h.khach_hang_id=b.id AND h.thoi_diem<=d.created_at
    ORDER BY h.thoi_diem DESC LIMIT 1
) hang
CROSS JOIN LATERAL (
    SELECT c.han_muc FROM chinh_sach_hang c WHERE c.hang_khach_hang_id=hang.hang_moi_id
      AND c.ngay_hieu_luc<=d.created_at::date ORDER BY c.ngay_hieu_luc DESC LIMIT 1
) cs
CROSS JOIN LATERAL (
    SELECT coalesce(sum(q.so_du_luc_tao),0) AS du_no_luc_tao,
           count(*) FILTER (WHERE q.so_du_luc_tao>0 AND q.ngay_den_han<d.created_at::date) AS so_khoan_qua_han
    FROM (
        SELECT k.ngay_den_han, k.so_tien_goc
          - coalesce((SELECT sum(g.so_tien) FROM giao_dich_thanh_toan g WHERE g.khoan_phai_thu_id=k.id
                      AND g.loai='THU' AND g.trang_thai='THANH_CONG' AND g.thoi_diem<d.created_at),0)
          - coalesce((SELECT sum(bt.giam_cong_no) FROM but_toan_ghi_nhan bt WHERE bt.don_hang_id=k.don_hang_id
                      AND bt.loai='TRA_HANG' AND bt.ngay_ghi_nhan<d.created_at::date),0) AS so_du_luc_tao
        FROM khoan_phai_thu k JOIN don_hang cu ON cu.id=k.don_hang_id
        WHERE k.khach_hang_id=b.id AND cu.ngay_giao_thanh_cong<d.created_at
    ) q
) no
CROSS JOIN LATERAL (
    SELECT coalesce(sum(cu.tong_thanh_toan),0) AS cam_ket_luc_tao
    FROM don_hang cu JOIN LATERAL (
        SELECT h.trang_thai_moi FROM lich_su_trang_thai_don h
        WHERE h.don_hang_id=cu.id AND h.thoi_diem<d.created_at ORDER BY h.thoi_diem DESC LIMIT 1
    ) tt ON TRUE
    WHERE cu.khach_hang_id=b.id AND cu.hinh_thuc_tt='MUA_CHIU' AND cu.created_at<d.created_at
      AND tt.trang_thai_moi NOT IN ('HOAN_THANH','DA_HUY')
) cam
WHERE b.ma_khach_hang='KH-00125' AND d.hinh_thuc_tt='MUA_CHIU'
ORDER BY d.created_at;

\echo Moc tao don cam ket sau khoan thu cuoi
SELECT d.ma_don, g.thoi_diem AS thu_cuoi, d.created_at AS tao_cam_ket,
       d.created_at>g.thoi_diem AS dung_thu_tu
FROM don_hang d CROSS JOIN giao_dich_thanh_toan g
WHERE d.ma_don='DH-2611-0142' AND g.ma_tham_chieu='THU-DH-2610-0110';

\echo Don hoan thanh thieu chuoi chung tu
SELECT d.ma_don FROM don_hang d
WHERE d.trang_thai='HOAN_THANH' AND (
    NOT EXISTS (SELECT 1 FROM chi_tiet_don_hang c WHERE c.don_hang_id=d.id)
 OR NOT EXISTS (SELECT 1 FROM phieu_xuat p JOIN chi_tiet_phieu_xuat c ON c.phieu_xuat_id=p.id
                WHERE p.don_hang_id=d.id AND p.loai='BAN_HANG' AND p.trang_thai='DA_XAC_NHAN')
 OR NOT EXISTS (SELECT 1 FROM van_don v WHERE v.don_hang_id=d.id AND v.trang_thai='THANH_CONG')
 OR NOT EXISTS (SELECT 1 FROM but_toan_ghi_nhan b WHERE b.don_hang_id=d.id AND b.loai='BAN_HANG')
 OR NOT EXISTS (SELECT 1 FROM khoan_phai_thu k JOIN giao_dich_thanh_toan g ON g.khoan_phai_thu_id=k.id
                WHERE k.don_hang_id=d.id AND g.loai='THU' AND g.trang_thai='THANH_CONG')
 OR (SELECT count(*) FROM lich_su_trang_thai_don h WHERE h.don_hang_id=d.id)<>5
);
