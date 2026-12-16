"""Định dạng hiển thị; không tính nghiệp vụ. Nhãn do get_*_display cung cấp."""
from decimal import Decimal, InvalidOperation
from django import template

register = template.Library()

# docs/08 8.6: mã trùng giữa các enum được phân biệt bằng đối số nhom.
MAU_CHUNG = {
    'CHO_THANH_TOAN': 'warn', 'SAN_SANG_XUAT': 'info', 'DANG_CHUAN_BI': 'info',
    'DA_XUAT': 'info', 'DANG_GIAO': 'info', 'HOAN_THANH': 'ok',
    'GIAO_THAT_BAI': 'bad', 'CHO_XU_LY_NGOAI_LE': 'bad', 'DA_HUY': 'off',
    'CHUA_THU': 'warn', 'THU_MOT_PHAN': 'warn', 'DA_THU_DU': 'ok',
    'DA_HOAN_MOT_PHAN': 'info', 'DA_HOAN': 'off',
    'DANG_GIU': 'info', 'DA_GIAI_PHONG': 'off',
    'NHAP': 'warn', 'DA_XAC_NHAN': 'ok', 'CHO_DUYET': 'warn',
    'DA_DUYET': 'info', 'TU_CHOI': 'bad', 'KHOI_TAO': 'info',
    'CHO_XAC_MINH': 'warn', 'CAN_DOI_SOAT': 'bad', 'THANH_CONG': 'ok', 'THAT_BAI': 'off',
    'CHUA_DEN_HAN': 'info', 'QUA_HAN': 'bad', 'TAT_TOAN': 'ok',
    'CHO_NHAN_HANG': 'warn', 'DA_KIEM_HANG': 'info', 'DANG_GIAO_DOI': 'info',
    'CHO_HOAN_TIEN': 'warn', 'HOAN_TAT': 'ok', 'HOAT_DONG': 'ok', 'BI_KHOA': 'bad',
    'DANG_DUNG': 'ok', 'NGUNG': 'off', 'DA_TAO': 'info', 'GIAO_LAI': 'warn',
    'HOAN_HANG': 'warn', 'DANG_BAN': 'ok', 'NGUNG_BAN': 'off',
}
MAU_THEO_NHOM = {
    'giu_hang': {'DA_XUAT': 'ok'},
    'phieu_kiem_ke': {'DA_DUYET': 'ok'},
    'de_nghi_hoan_tien': {'DA_HOAN': 'ok'},
}


@register.filter
def mau_trang_thai(ma, nhom='don_hang'):
    return MAU_THEO_NHOM.get(nhom, {}).get(ma, MAU_CHUNG.get(ma, 'info'))


@register.filter
def tien(gia_tri):
    if gia_tri is None:
        return ''
    try:
        return format(Decimal(str(gia_tri)), ',.0f').replace(',', '.') + ' đ'
    except (InvalidOperation, ValueError):
        return ''


@register.filter
def trieu(gia_tri):
    """Hình 6.9: chỉ định dạng ngưỡng tiền theo triệu, không viết cứng chính sách."""
    if gia_tri is None:
        return ''
    text = format(Decimal(str(gia_tri)) / Decimal('1000000'), 'f')
    return (text.rstrip('0').rstrip('.') if '.' in text else text).replace('.', ',')


@register.filter
def so_nguyen(gia_tri):
    """Số nguyên có dấu chấm phân cách nghìn (UC23 bảng báo cáo, cột số lượng)."""
    if gia_tri is None or gia_tri == '':
        return ''
    try:
        return format(int(Decimal(str(gia_tri))), ',').replace(',', '.')
    except (InvalidOperation, ValueError):
        return str(gia_tri)


@register.filter
def rut_gon(gia_tri):
    """Hình 6.10: số tiền rút gọn trên thẻ Dashboard ("412,6 tr", "1,26 tỷ"); số đầy đủ hiện ngay dưới thẻ."""
    if gia_tri is None:
        return ''
    so = Decimal(str(gia_tri))
    if abs(so) >= Decimal('1000000000'):
        return format(so / Decimal('1000000000'), ',.2f').replace(',', ' ').replace('.', ',').replace(' ', '.') + ' tỷ'
    return format(so / Decimal('1000000'), ',.1f').replace(',', ' ').replace('.', ',').replace(' ', '.') + ' tr'


# Ảnh minh họa cho ô danh mục ở trang Danh sách sản phẩm (chỉ trình bày, theo tên danh mục).
ANH_DANH_MUC = {
    'Áo': 'img/san-pham/ao-polo.webp',
    'Quần': 'img/san-pham/quan-jean-ong-suong.webp',
    'Áo khoác': 'img/san-pham/ao-khoac-gio.webp',
    'Váy đầm': 'img/san-pham/dam-hoa-nhi.webp',
}


@register.filter
def anh_danh_muc(ten):
    return ANH_DANH_MUC.get(str(ten).strip(), '')
