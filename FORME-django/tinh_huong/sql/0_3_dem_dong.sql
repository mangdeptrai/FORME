-- Đếm trực tiếp đủ 31 bảng RPN3, không lấy số liệu từ lệnh nạp.
SELECT 'bac_gia_si' AS bang, count(*) AS so_dong FROM bac_gia_si
UNION ALL SELECT 'bien_the', count(*) FROM bien_the
UNION ALL SELECT 'but_toan_ghi_nhan', count(*) FROM but_toan_ghi_nhan
UNION ALL SELECT 'chi_phi', count(*) FROM chi_phi
UNION ALL SELECT 'chi_tiet_don_hang', count(*) FROM chi_tiet_don_hang
UNION ALL SELECT 'chi_tiet_kiem_ke', count(*) FROM chi_tiet_kiem_ke
UNION ALL SELECT 'chi_tiet_phieu_nhap', count(*) FROM chi_tiet_phieu_nhap
UNION ALL SELECT 'chi_tiet_phieu_xuat', count(*) FROM chi_tiet_phieu_xuat
UNION ALL SELECT 'chi_tiet_yeu_cau', count(*) FROM chi_tiet_yeu_cau
UNION ALL SELECT 'chinh_sach_hang', count(*) FROM chinh_sach_hang
UNION ALL SELECT 'danh_muc', count(*) FROM danh_muc
UNION ALL SELECT 'de_nghi_hoan_tien', count(*) FROM de_nghi_hoan_tien
UNION ALL SELECT 'don_hang', count(*) FROM don_hang
UNION ALL SELECT 'dong_gio_hang', count(*) FROM dong_gio_hang
UNION ALL SELECT 'giao_dich_thanh_toan', count(*) FROM giao_dich_thanh_toan
UNION ALL SELECT 'gio_hang', count(*) FROM gio_hang
UNION ALL SELECT 'giu_hang', count(*) FROM giu_hang
UNION ALL SELECT 'hang_khach_hang', count(*) FROM hang_khach_hang
UNION ALL SELECT 'khach_hang', count(*) FROM khach_hang
UNION ALL SELECT 'khoan_phai_thu', count(*) FROM khoan_phai_thu
UNION ALL SELECT 'lich_su_hang', count(*) FROM lich_su_hang
UNION ALL SELECT 'lich_su_trang_thai_don', count(*) FROM lich_su_trang_thai_don
UNION ALL SELECT 'nguoi_dung', count(*) FROM nguoi_dung
UNION ALL SELECT 'nhan_vien', count(*) FROM nhan_vien
UNION ALL SELECT 'phieu_kiem_ke', count(*) FROM phieu_kiem_ke
UNION ALL SELECT 'phieu_nhap', count(*) FROM phieu_nhap
UNION ALL SELECT 'phieu_xuat', count(*) FROM phieu_xuat
UNION ALL SELECT 'san_pham', count(*) FROM san_pham
UNION ALL SELECT 'ton_kho', count(*) FROM ton_kho
UNION ALL SELECT 'van_don', count(*) FROM van_don
UNION ALL SELECT 'yeu_cau_huy_tra', count(*) FROM yeu_cau_huy_tra
ORDER BY 1;
