-- Lát 7.2, UC23.4 b2–4: kết quả kinh doanh toàn doanh nghiệp trong kỳ [tu_ngay, den_ngay].
WITH bt AS (
    SELECT COALESCE(SUM(doanh_thu), 0) AS doanh_thu, COALESCE(SUM(chiet_khau), 0) AS chiet_khau,
           COALESCE(SUM(hang_tra_lai), 0) AS hang_tra_lai, COALESCE(SUM(gia_von), 0) AS gia_von
    FROM but_toan_ghi_nhan WHERE ngay_ghi_nhan BETWEEN :'tu_ngay' AND :'den_ngay'
), cp AS (
    SELECT COALESCE(SUM(so_tien), 0) AS chi_phi FROM chi_phi WHERE ngay_phat_sinh BETWEEN :'tu_ngay' AND :'den_ngay'
)
SELECT doanh_thu, chiet_khau, hang_tra_lai,
       doanh_thu - chiet_khau - hang_tra_lai                       AS doanh_thu_thuan,
       gia_von,
       doanh_thu - chiet_khau - hang_tra_lai - gia_von             AS loi_nhuan_gop,
       chi_phi,
       doanh_thu - chiet_khau - hang_tra_lai - gia_von - chi_phi   AS ket_qua_kinh_doanh
FROM bt, cp;
