-- Lát 7.1, UC23.1 b2: doanh thu theo ngày lấy từ but_toan_ghi_nhan (viết tay, độc lập với BaoCaoCtrl).
-- Chạy: manage.py dbshell -- -X -P pager=off -v tu_ngay=2026-12-01 -v den_ngay=2026-12-31 -f tinh_huong/sql/7_1_doanh_thu_theo_ngay.sql
SELECT b.ngay_ghi_nhan,
       SUM(b.doanh_thu)                                    AS doanh_thu,
       SUM(b.chiet_khau)                                   AS chiet_khau,
       SUM(b.hang_tra_lai)                                 AS hang_tra_lai,
       SUM(b.doanh_thu - b.chiet_khau - b.hang_tra_lai)    AS doanh_thu_thuan,
       SUM(b.gia_von)                                      AS gia_von
FROM but_toan_ghi_nhan b
WHERE b.ngay_ghi_nhan BETWEEN :'tu_ngay' AND :'den_ngay'
GROUP BY b.ngay_ghi_nhan
ORDER BY b.ngay_ghi_nhan;
