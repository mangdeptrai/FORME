-- Lát 7.1, UC23.1 b2 theo sản phẩm: dòng đơn của các đơn có bút toán BAN_HANG trong kỳ; giá vốn từ
-- chi_tiet_phieu_xuat (phiếu BAN_HANG đã xác nhận) của các đơn đó. (Kỳ không có trả hàng: hàng trả không tính ở đây.)
WITH don AS (
    SELECT DISTINCT b.don_hang_id FROM but_toan_ghi_nhan b
    WHERE b.loai = 'BAN_HANG' AND b.ngay_ghi_nhan BETWEEN :'tu_ngay' AND :'den_ngay'
), ban AS (
    SELECT s.ma_san_pham,
           SUM(c.so_luong * c.don_gia_si)                                   AS doanh_thu,
           SUM(ROUND(c.so_luong * c.don_gia_si * d.ty_le_chiet_khau / 100)) AS chiet_khau
    FROM chi_tiet_don_hang c
    JOIN don_hang d ON d.id = c.don_hang_id
    JOIN bien_the bt ON bt.id = c.bien_the_id
    JOIN san_pham s ON s.id = bt.san_pham_id
    WHERE c.don_hang_id IN (SELECT don_hang_id FROM don)
    GROUP BY s.ma_san_pham
), von AS (
    SELECT s.ma_san_pham, ROUND(SUM(x.so_luong * x.gia_von_don_vi)) AS gia_von
    FROM chi_tiet_phieu_xuat x
    JOIN phieu_xuat p ON p.id = x.phieu_xuat_id
    JOIN bien_the bt ON bt.id = x.bien_the_id
    JOIN san_pham s ON s.id = bt.san_pham_id
    WHERE p.loai = 'BAN_HANG' AND p.trang_thai = 'DA_XAC_NHAN' AND p.don_hang_id IN (SELECT don_hang_id FROM don)
    GROUP BY s.ma_san_pham
)
SELECT ban.ma_san_pham, ban.doanh_thu, ban.chiet_khau, ban.doanh_thu - ban.chiet_khau AS doanh_thu_thuan,
       COALESCE(von.gia_von, 0) AS gia_von
FROM ban LEFT JOIN von USING (ma_san_pham)
ORDER BY ban.ma_san_pham;
