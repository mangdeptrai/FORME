"""Một cấu hình menu theo Bảng 6.1, 6.3 và Hình 6.6–6.10 RPN3.

Các mục chưa có màn hình thật: url=None; chỉ chú thích lát, không tạo link 404.
Trang chủ tạm 0.4 không được coi là màn hình nghiệp vụ đã hoàn thành.
"""
from .quyen import vai_tro_cua
from m1_tai_khoan.choices import VaiTroNhanVien


def muc(ma, ten, duong_dan, lat):
    return {'ma': ma, 'ten': ten, 'duong_dan': duong_dan, 'lat': lat,
            'url': duong_dan if (ma in {'san_pham', 'bang_gia', 'chinh_sach', 'nguoi_dung'} and duong_dan.startswith('/noi-bo/quan-tri/')) or duong_dan in ('/san-pham','/gio-hang','/don-hang','/noi-bo/kho/nhap-thanh-pham','/noi-bo/ton-kho','/noi-bo/kho/xuat-kho','/noi-bo/ban-hang/giao-hang','/noi-bo/tai-chinh/ghi-thu','/noi-bo/tai-chinh/cong-no','/cong-no','/noi-bo/ban-hang/ngoai-le','/noi-bo/tai-chinh/hoan-tien','/noi-bo/tai-chinh/chi-phi','/noi-bo/ban-hang/yeu-cau','/noi-bo/kho/nhan-hang','/noi-bo/kho/kiem-ke','/noi-bo/dashboard','/noi-bo/bao-cao/doanh-thu','/noi-bo/bao-cao/cong-no','/noi-bo/bao-cao/ton-kho','/noi-bo/bao-cao/ket-qua-kinh-doanh') else None}


MENU = {
    'BAN_HANG': (
        ('Hàng đợi bán hàng', (
            muc('ngoai_le', 'Đơn ngoại lệ', '/noi-bo/ban-hang/ngoai-le', '4.4'),
            muc('giao_hang', 'Giao hàng', '/noi-bo/ban-hang/giao-hang', '3.4'),
            muc('yeu_cau', 'Yêu cầu hủy/trả/đổi', '/noi-bo/ban-hang/yeu-cau', '5.1'),
            muc('tra_cuu_ton', 'Tra cứu tồn kho', '/noi-bo/ton-kho', '3.2'),
        )),
    ),
    'KHO': (
        ('', (
            muc('xuat_kho', 'Chờ xuất kho', '/noi-bo/kho/xuat-kho', '3.3'),
            muc('nhap_thanh_pham', 'Nhập thành phẩm', '/noi-bo/kho/nhap-thanh-pham', '3.1'),
            muc('nhan_hang', 'Nhận hàng trả', '/noi-bo/kho/nhan-hang', '5.2'),
            muc('kiem_ke', 'Kiểm kê', '/noi-bo/kho/kiem-ke', '6.1'),
            muc('tra_cuu_ton', 'Tra cứu tồn kho', '/noi-bo/ton-kho', '3.2'),
        )),
    ),
    'KE_TOAN': (
        ('', (
            muc('ghi_thu', 'Ghi nhận thu', '/noi-bo/tai-chinh/ghi-thu', '4.2'),
            muc('cong_no', 'Công nợ khách hàng', '/noi-bo/tai-chinh/cong-no', '4.3'),
            muc('hoan_tien', 'Đề nghị hoàn tiền', '/noi-bo/tai-chinh/hoan-tien', '4.5'),
            muc('chi_phi', 'Chi phí', '/noi-bo/tai-chinh/chi-phi', '4.6'),
            # UC18 b4 (Kế toán duyệt chênh lệch) -> NB-02 tab Kiểm kê (Bảng 6.3); người soát chốt 6.2-dong câu 4.
            muc('kiem_ke', 'Kiểm kê', '/noi-bo/kho/kiem-ke', '6.1'),
            muc('dashboard', 'Dashboard', '/noi-bo/dashboard', '7.3'),
            muc('bc_doanh_thu', 'Báo cáo doanh thu', '/noi-bo/bao-cao/doanh-thu', '7.1'),
            muc('bc_cong_no', 'Báo cáo công nợ', '/noi-bo/bao-cao/cong-no', '7.1'),
            muc('bc_ton_kho', 'Báo cáo tồn kho', '/noi-bo/bao-cao/ton-kho', '7.1'),
            muc('bc_ket_qua', 'Kết quả kinh doanh', '/noi-bo/bao-cao/ket-qua-kinh-doanh', '7.2'),
        )),
    ),
    'QUAN_TRI': (
        ('', (
            muc('san_pham', 'Danh mục, sản phẩm', '/noi-bo/quan-tri/san-pham', '1.3'),
            muc('bang_gia', 'MOQ và bậc giá', '/noi-bo/quan-tri/bang-gia', '1.4'),
            muc('chinh_sach', 'Chính sách hạng', '/noi-bo/quan-tri/chinh-sach-hang', '1.5'),
            muc('nguoi_dung', 'Người dùng, phân quyền', '/noi-bo/quan-tri/nguoi-dung', '1.2'),
            muc('dashboard', 'Dashboard', '/noi-bo/dashboard', '7.3'),
            muc('bc_doanh_thu', 'Báo cáo doanh thu', '/noi-bo/bao-cao/doanh-thu', '7.1'),
            muc('bc_cong_no', 'Báo cáo công nợ', '/noi-bo/bao-cao/cong-no', '7.1'),
            muc('bc_ton_kho', 'Báo cáo tồn kho', '/noi-bo/bao-cao/ton-kho', '7.1'),
            muc('bc_ket_qua', 'Kết quả kinh doanh', '/noi-bo/bao-cao/ket-qua-kinh-doanh', '7.2'),
        )),
    ),
}


MENU_KHACH = (
    muc('san_pham', 'Sản phẩm', '/san-pham', '2.1'),
    muc('gio_hang', 'Giỏ hàng', '/gio-hang', '2.2'),
    muc('don_hang', 'Đơn hàng của tôi', '/don-hang', '2.6'),
    muc('cong_no', 'Công nợ', '/cong-no', '4.3'),
)


def giao_dien(request):
    role = vai_tro_cua(request.user)
    nhom = [
        {'ten': ten, 'cac_muc': [dict(item, dang_chon=(request.path == item['duong_dan'] or (item['url'] is not None and request.path.startswith(item['duong_dan'] + '/')))) for item in items]}
        for ten, items in MENU.get(role, ())
    ]
    nhan = dict(VaiTroNhanVien.choices).get(role, 'Khách hàng' if role == 'KHACH_HANG' else '')
    ket_qua = {'menu_noi_bo': nhom, 'nhan_vai_tro': nhan, 'la_nhan_vien_ban_hang': role == 'BAN_HANG'}
    if role == 'KHACH_HANG':
        khach = request.user.khach_hang
        from m3_ban_hang.models import DongGioHang
        so_dong = DongGioHang.objects.filter(gio_hang__khach_hang=khach).count()
        ket_qua.update({
            'menu_khach': [dict(item, ten=f'Giỏ hàng ({so_dong})' if item['ma']=='gio_hang' else item['ten'], dang_chon=(request.path==item['duong_dan'] or request.path.startswith(item['duong_dan']+'/'))) for item in MENU_KHACH],
            'ten_cua_hang': khach.ten_cua_hang,
            'ten_hang': khach.hang_khach_hang.ten_hang,
        })
    if request.user.is_authenticated:
        from m1_tai_khoan.du_lieu import DuLieuDoiMatKhau
        ket_qua['form_doi_mat_khau'] = DuLieuDoiMatKhau()
    return ket_qua
