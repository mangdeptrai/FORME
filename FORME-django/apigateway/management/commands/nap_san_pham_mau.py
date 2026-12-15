"""Nạp thêm danh mục, sản phẩm, bảng giá sỉ và tồn kho mẫu để trình diễn danh sách hàng.

Khác `nap_du_lieu_mau` (bộ lịch sử RPN3 đã duyệt, dựng thẳng qua model), lệnh này đi qua đúng
các lớp điều khiển nghiệp vụ như người dùng thao tác trên màn hình:

- Quản trị viên: SanPhamGiaSiCtrl.luuDanhMuc, luuSanPham (UC25), taoPhienBanBangGia (UC26).
- NV kho: KhoCtrl.taoPhieuNhap, xacNhanNhapKho (UC15) để có tồn thực tế và giá vốn bình quân (BR10).

Chạy lại an toàn: sản phẩm có mã đã tồn tại thì bỏ qua, chỉ nhập kho cho SKU vừa tạo trong lần chạy.
Không tạo đơn hàng, công nợ hay bút toán.
"""
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from m1_tai_khoan.models import NhanVien, NguoiDung
from m2_san_pham_gia_si.dieu_khien import LoiBangGia, LoiDuLieuSanPham, SanPhamGiaSiCtrl
from m2_san_pham_gia_si.models import DanhMuc, SanPham
from m4_kho_giao_hang.dieu_khien.kho import KhoCtrl, LoiKho

DANH_MUC = [
    ('DM-AO', 'Áo'),
    ('DM-QUAN', 'Quần'),
    ('DM-KHOAC', 'Áo khoác'),
    ('DM-VAY', 'Váy đầm'),
]

# (mã, tên, danh mục, mô tả, màu, size, MOQ, [(từ, đến, đơn giá)], giá vốn, số lượng nhập mỗi SKU)
# Bậc đầu bắt đầu đúng bằng MOQ, các bậc liên tục, không chồng lấn (BR02).
SAN_PHAM = [
    ('AO-POLO', 'Áo polo cá sấu', 'DM-AO',
     'Vải cá sấu cotton 65/35, cổ dệt bo, thấm hút tốt; phù hợp đồng phục công ty.',
     ['Trắng', 'Xanh navy', 'Đen'], ['M', 'L', 'XL'], 40,
     [(40, 99, 145000), (100, 299, 135000), (300, None, 125000)], 85000, 240),
    ('AO-SOMI-OXF', 'Áo sơ mi oxford tay dài', 'DM-AO',
     'Vải oxford dày dặn, form regular, túi ngực; giặt ít nhăn.',
     ['Trắng', 'Xanh nhạt'], ['S', 'M', 'L', 'XL'], 30,
     [(30, 99, 185000), (100, None, 170000)], 110000, 150),
    ('AO-THUN-TIM', 'Áo thun nữ cổ tim', 'DM-AO',
     'Thun cotton 4 chiều co giãn, cổ tim, form ôm nhẹ.',
     ['Hồng', 'Trắng', 'Đen'], ['S', 'M', 'L'], 60,
     [(60, 199, 79000), (200, None, 72000)], 45000, 300),
    ('QUAN-JEAN', 'Quần jean ống suông', 'DM-QUAN',
     'Denim 12oz không phai màu, ống suông, 5 túi.',
     ['Xanh đậm', 'Xanh nhạt'], ['29', '30', '31', '32'], 30,
     [(30, 99, 215000), (100, None, 199000)], 130000, 120),
    ('QUAN-SHORT', 'Quần short kaki', 'DM-QUAN',
     'Kaki thun mềm, lưng có đỉa, dài trên gối.',
     ['Be', 'Rêu', 'Đen'], ['30', '31', '32'], 40,
     [(40, 149, 115000), (150, None, 105000)], 65000, 160),
    ('QUAN-JOGGER', 'Quần jogger nỉ', 'DM-QUAN',
     'Nỉ da cá, lưng thun dây rút, bo gấu.',
     ['Đen', 'Xám'], ['M', 'L', 'XL'], 40,
     [(40, 119, 139000), (120, None, 129000)], 80000, 200),
    ('AO-HOODIE', 'Áo hoodie nỉ bông', 'DM-KHOAC',
     'Nỉ bông 2 da, có mũ và túi trước, dày vừa mặc mùa lạnh.',
     ['Xám', 'Đen', 'Be'], ['M', 'L', 'XL'], 20,
     [(20, 49, 265000), (50, 149, 245000), (150, None, 230000)], 160000, 90),
    ('KHOAC-GIO', 'Áo khoác gió 2 lớp', 'DM-KHOAC',
     'Vải dù chống nước nhẹ, lót lưới, khóa kéo YKK.',
     ['Rêu', 'Đen', 'Xanh navy'], ['M', 'L', 'XL'], 20,
     [(20, 59, 289000), (60, 199, 269000), (200, None, 255000)], 175000, 80),
    ('KHOAC-JEAN', 'Áo khoác jean', 'DM-KHOAC',
     'Denim wash nhạt, nút đồng, hai túi ngực nắp.',
     ['Xanh nhạt'], ['M', 'L', 'XL'], 20,
     [(20, 79, 320000), (80, None, 299000)], 205000, 60),
    ('VAY-HOA', 'Đầm hoa nhí dáng xòe', 'DM-VAY',
     'Voan lụa in hoa nhí, có lót, eo chiết, tay ngắn.',
     ['Vàng', 'Xanh'], ['S', 'M', 'L'], 30,
     [(30, 99, 195000), (100, None, 179000)], 115000, 100),
    ('VAY-CHU-A', 'Chân váy chữ A', 'DM-VAY',
     'Tuyết mưa đứng form, dáng chữ A, khóa kéo bên hông.',
     ['Đen', 'Be'], ['S', 'M', 'L'], 30,
     [(30, 99, 125000), (100, None, 115000)], 70000, 110),
    ('VAY-SOMI', 'Đầm sơ mi dáng suông', 'DM-VAY',
     'Lanh pha cotton, cổ đức, hàng nút giữa, kèm đai vải.',
     ['Trắng', 'Xanh nhạt'], ['S', 'M', 'L'], 30,
     [(30, None, 210000)], 130000, 90),
]

# Vài SKU nhập ít hoặc chưa nhập để danh sách có đủ nhãn "Còn hàng", "Sắp hết", "Hết hàng" (BR07).
NHAP_RIENG = {
    'KHOAC-JEAN-XANH-NHAT-XL': 12,
    'VAY-SOMI-XANH-NHAT-L': 0,
    'AO-HOODIE-BE-XL': 15,
}


def _nguoi_dung(vai_tro):
    nv = NhanVien.objects.filter(vai_tro=vai_tro).order_by('pk').first()
    if nv is None:
        raise CommandError(f'Chưa có nhân viên vai trò {vai_tro}. Chạy nap_du_lieu_mau hoặc tạo tài khoản trước.')
    return NguoiDung.objects.get(pk=nv.pk)


class Command(BaseCommand):
    help = 'Nạp thêm danh mục, sản phẩm, bảng giá sỉ và tồn kho mẫu qua các lớp điều khiển nghiệp vụ.'

    def handle(self, *args, **options):
        qtv = SanPhamGiaSiCtrl(_nguoi_dung('QUAN_TRI'))
        kho = KhoCtrl(_nguoi_dung('KHO'))
        hom_nay = timezone.localdate()
        try:
            danh_muc = {}
            for ma, ten in DANH_MUC:
                dm = DanhMuc.objects.filter(ma_danh_muc=ma).first()
                danh_muc[ma] = dm or qtv.luuDanhMuc({'ma_danh_muc': ma, 'ten_danh_muc': ten, 'trang_thai': 'DANG_DUNG'})

            dong_nhap, moi, bo_qua = [], [], []
            for ma, ten, ma_dm, mo_ta, mau, size, moq, bac, gia_von, so_luong in SAN_PHAM:
                if SanPham.objects.filter(ma_san_pham=ma).exists():
                    bo_qua.append(ma)
                    continue
                # UC25 b2–5: sản phẩm + biến thể; Ctrl tự gợi ý SKU và tạo TonKho 0/0 cho biến thể mới.
                sp = qtv.luuSanPham(
                    {'ma_san_pham': ma, 'ten_san_pham': ten, 'danh_muc': danh_muc[ma_dm],
                     'mo_ta': mo_ta, 'trang_thai': 'DANG_BAN'},
                    [{'mau_sac': m, 'kich_thuoc': s, 'trang_thai': 'DANG_BAN'} for m in mau for s in size])
                # UC26 b2–4: phiên bản bảng giá hiệu lực từ hôm nay; MOQ đi cùng bảng giá (BR02).
                qtv.taoPhienBanBangGia(sp.pk, moq, hom_nay,
                    [{'so_luong_tu': tu, 'so_luong_den': den, 'don_gia': Decimal(gia)} for tu, den, gia in bac])
                for bt in sp.ref_bien_the_san_pham.order_by('pk'):
                    sl = NHAP_RIENG.get(bt.sku, so_luong)
                    if sl:
                        dong_nhap.append({'sku': bt.sku, 'so_luong': sl, 'gia_von_don_vi': Decimal(gia_von)})
                moi.append(ma)

            phieu = None
            if dong_nhap:
                # UC15: một phiếu nhập thành phẩm cho toàn bộ SKU vừa tạo, xác nhận trong một transaction.
                phieu = kho.taoPhieuNhap()
                kho.xacNhanNhapKho(phieu.ma_phieu, dong_nhap)
        except (LoiDuLieuSanPham, LoiBangGia) as exc:
            raise CommandError(f'Không lưu được sản phẩm/bảng giá: {getattr(exc, "loi", None) or exc}') from None
        except LoiKho as exc:
            raise CommandError(f'Không nhập được kho: {exc}') from None

        self.stdout.write(f'Sản phẩm mới: {len(moi)} ({", ".join(moi) or "không có"})')
        if bo_qua:
            self.stdout.write(f'Đã có, bỏ qua: {", ".join(bo_qua)}')
        if phieu:
            self.stdout.write(f'Phiếu nhập {phieu.ma_phieu}: {len(dong_nhap)} SKU, '
                              f'{sum(d["so_luong"] for d in dong_nhap)} chiếc.')
