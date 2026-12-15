-- Lát 7.1, UC23.2 b3, Bảng 5.14: số dư từng khoản phải thu tại ngày chốt D =
-- gốc − Σ THU Thành công có thời điểm ≤ D của chính khoản − Σ giam_cong_no TRA_HANG của đơn có ngày ≤ D, không âm.
SELECT kh.ten_cua_hang, d.ma_don,
       GREATEST(0, k.so_tien_goc
           - COALESCE((SELECT SUM(g.so_tien) FROM giao_dich_thanh_toan g
                       WHERE g.khoan_phai_thu_id = k.id AND g.loai = 'THU' AND g.trang_thai = 'THANH_CONG'
                         AND (g.thoi_diem AT TIME ZONE 'Asia/Ho_Chi_Minh')::date <= :'ngay_chot'), 0)
           - COALESCE((SELECT SUM(b.giam_cong_no) FROM but_toan_ghi_nhan b
                       WHERE b.don_hang_id = k.don_hang_id AND b.loai = 'TRA_HANG'
                         AND b.ngay_ghi_nhan <= :'ngay_chot'), 0)) AS so_du_tai_d
FROM khoan_phai_thu k
JOIN khach_hang kh ON kh.id = k.khach_hang_id
JOIN don_hang d ON d.id = k.don_hang_id
WHERE k.ngay_ghi_nhan <= :'ngay_chot'
ORDER BY kh.ten_cua_hang, k.ngay_den_han, k.id;
