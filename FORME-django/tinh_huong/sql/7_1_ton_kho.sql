-- Lát 7.1, UC23.3 b4, TC28: tồn tại ngày chốt D = tồn thực tế hiện tại − Σ nhập xác nhận sau D + Σ xuất xác nhận
-- sau D; giá vốn = gia_von_binh_quan_sau của dòng nhập xác nhận cuối cùng có ngày ≤ D.
SELECT bt.sku,
       t.ton_thuc_te
         - COALESCE((SELECT SUM(cn.so_luong) FROM chi_tiet_phieu_nhap cn JOIN phieu_nhap pn ON pn.id = cn.phieu_nhap_id
                     WHERE cn.bien_the_id = t.bien_the_id AND pn.trang_thai = 'DA_XAC_NHAN'
                       AND (pn.ngay_xac_nhan AT TIME ZONE 'Asia/Ho_Chi_Minh')::date > :'ngay_chot'), 0)
         + COALESCE((SELECT SUM(cx.so_luong) FROM chi_tiet_phieu_xuat cx JOIN phieu_xuat px ON px.id = cx.phieu_xuat_id
                     WHERE cx.bien_the_id = t.bien_the_id AND px.trang_thai = 'DA_XAC_NHAN'
                       AND (px.ngay_xac_nhan AT TIME ZONE 'Asia/Ho_Chi_Minh')::date > :'ngay_chot'), 0) AS so_luong,
       COALESCE((SELECT cn.gia_von_binh_quan_sau FROM chi_tiet_phieu_nhap cn JOIN phieu_nhap pn ON pn.id = cn.phieu_nhap_id
                 WHERE cn.bien_the_id = t.bien_the_id AND pn.trang_thai = 'DA_XAC_NHAN'
                   AND (pn.ngay_xac_nhan AT TIME ZONE 'Asia/Ho_Chi_Minh')::date <= :'ngay_chot'
                 ORDER BY pn.ngay_xac_nhan DESC, cn.id DESC LIMIT 1), 0) AS gia_von
FROM ton_kho t JOIN bien_the bt ON bt.id = t.bien_the_id
ORDER BY bt.sku;
