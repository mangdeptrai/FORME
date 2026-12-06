"""Điều khiển UC13 – Quản lý giao hàng và ghi nhận khi giao thành công (Hình 3.10). Theo docs/01 mục 1.3, tạo trực tiếp ButToanGhiNhan và KhoanPhaiThu."""
import logging
from dataclasses import dataclass

from django.db import transaction
from django.utils import timezone

from ..loi import LoiNghiepVu
from ..models import ButToanGhiNhan, ChiTietPhieuNhap, DonHang, KhoanPhaiThu, LichSuTrangThaiDon, PhieuNhap, PhieuXuat, VanDon
from ..tich_hop.van_chuyen import van_chuyen
from .chung import ma_moi, yeu_cau_vai_tro

LOG = logging.getLogger(__name__)


@dataclass
class KetQuaCapNhatVanDon:
    van_don: VanDon
    da_xu_ly_truoc: bool = False
    lenh_hoan_nhap: PhieuNhap | None = None


class GiaoHangCtrl:
    def __init__(self, dich_vu=van_chuyen):
        self.dich_vu = dich_vu

    def danh_sach_don_giao_hang(self, nhan_vien_id):
        """Đơn Đã xuất kho (chờ lập vận đơn, bàn giao) và Đang giao."""
        yeu_cau_vai_tro(nhan_vien_id, "BAN_HANG")
        return DonHang.objects.filter(trang_thai__in=["DA_XUAT", "DANG_GIAO"]).order_by("created_at")

    @transaction.atomic
    def tao_van_don(self, don_id, so_kien, nhan_vien_id):
        """Thông điệp 2–8: gửi yêu cầu (địa chỉ, người nhận, số kiện), nhận mã vận đơn, lưu VanDon. Mỗi đơn tối đa một vận đơn chính (BR12).
        Đơn vị vận chuyển không phản hồi thì VanChuyenKhongPhanHoi làm hoàn tác giao dịch; tầng trình bày chuyển sang tao_van_don_thu_cong (A1)."""
        yeu_cau_vai_tro(nhan_vien_id, "BAN_HANG")
        don = self._khoa_don_da_xuat(don_id)
        ma = self.dich_vu.gui_yeu_cau(don.dia_chi_nhan, don.ten_nguoi_nhan, don.sdt_nhan, so_kien)
        return self._luu_van_don(don, ma, self.dich_vu.ten_don_vi)

    @transaction.atomic
    def tao_van_don_thu_cong(self, don_id, ma_van_don, don_vi_van_chuyen, nhan_vien_id):
        """UC13 A1: NV nhập mã vận đơn thủ công."""
        yeu_cau_vai_tro(nhan_vien_id, "BAN_HANG")
        if not (ma_van_don or "").strip() or not (don_vi_van_chuyen or "").strip():
            raise LoiNghiepVu("Phải nhập mã vận đơn và tên đơn vị vận chuyển")
        return self._luu_van_don(self._khoa_don_da_xuat(don_id), ma_van_don.strip(), don_vi_van_chuyen.strip())

    @staticmethod
    def _khoa_don_da_xuat(don_id):
        don = DonHang.objects.select_for_update().get(pk=don_id)
        if don.trang_thai != "DA_XUAT":
            raise LoiNghiepVu(f"Chỉ lập vận đơn cho đơn Đã xuất kho; đơn đang ở {don.trang_thai}")
        if VanDon.objects.filter(don_hang=don, yeu_cau_huy_tra__isnull=True).exists():
            raise LoiNghiepVu("Đơn đã có vận đơn chính (BR12: mỗi đơn tối đa một vận đơn chính)")
        return don

    @staticmethod
    def _luu_van_don(don, ma, don_vi):
        if VanDon.objects.filter(ma_van_don=ma).exists():
            raise LoiNghiepVu(f"Mã vận đơn {ma} đã được dùng")
        return VanDon.objects.create(ma_van_don=ma, don_hang=don, don_vi_van_chuyen=don_vi)   # thông điệp 7

    @transaction.atomic
    def ban_giao(self, don_id, nhan_vien_id):
        """Thông điệp 9–12: đơn sang DANG_GIAO. Gọi lặp trả vận đơn hiện có."""
        nv = yeu_cau_vai_tro(nhan_vien_id, "BAN_HANG")
        don = DonHang.objects.select_for_update().get(pk=don_id)
        v = VanDon.objects.filter(don_hang=don, yeu_cau_huy_tra__isnull=True).first()
        if v is None:
            raise LoiNghiepVu("Đơn chưa có vận đơn; lập vận đơn trước khi bàn giao")
        if v.trang_thai == "DA_BAN_GIAO" and don.trang_thai == "DANG_GIAO":
            return v
        if v.trang_thai != "DA_TAO":
            raise LoiNghiepVu(f"Vận đơn đang ở {v.trang_thai}, không bàn giao được")
        don.chuyen_trang_thai("DANG_GIAO", "Bàn giao vận chuyển", nv)
        v.cap_nhat("DA_BAN_GIAO")
        return v

    def cap_nhat_trang_thai(self, ma_van_don, trang_thai):
        """Webhook từ đơn vị vận chuyển (thông điệp 14): không có nhân viên thao tác."""
        return self._xu_ly(ma_van_don, trang_thai, None)

    def cap_nhat_thu_cong(self, ma_van_don, trang_thai, ly_do, chung_tu, nhan_vien_id):
        """UC13 A4: bắt buộc có lý do và chứng từ; ghi nhật ký."""
        nv = yeu_cau_vai_tro(nhan_vien_id, "BAN_HANG")
        if not (ly_do or "").strip() or not (chung_tu or "").strip():
            raise LoiNghiepVu("Phải nhập lý do và chứng từ khi cập nhật thủ công")
        LOG.info("UC13 A4: NV %s cập nhật thủ công vận đơn %s -> %s. Lý do: %s. Chứng từ: %s", nhan_vien_id, ma_van_don, trang_thai, ly_do, chung_tu)
        return self._xu_ly(ma_van_don, trang_thai, nv)

    @transaction.atomic
    def _xu_ly(self, ma_van_don, moi, nguoi):
        v = VanDon.objects.select_for_update().filter(ma_van_don=ma_van_don).first()
        if v is None:
            raise LoiNghiepVu(f"Không tìm thấy vận đơn {ma_van_don}")
        if v.don_hang_id is None:
            raise LoiNghiepVu("Vận đơn giao hàng đổi do UC14 xử lý, không thuộc vận đơn chính của UC13")
        don = DonHang.objects.select_for_update().get(pk=v.don_hang_id)
        if v.trang_thai in ("THANH_CONG", "HOAN_HANG"):
            return KetQuaCapNhatVanDon(v, da_xu_ly_truoc=True)   # webhook gửi lặp: không ghi lần hai
        if v.trang_thai == "DA_TAO":
            raise LoiNghiepVu("Vận đơn chưa bàn giao nên chưa có kết quả giao")
        if moi == "THANH_CONG":
            return self._giao_thanh_cong(v, don, nguoi)
        if moi == "GIAO_LAI":   # A2: Đang giao -> Đang giao
            don.chuyen_trang_thai("DANG_GIAO", f"Giao lại trên cùng vận đơn {ma_van_don}", nguoi)
            v.cap_nhat("GIAO_LAI")
            return KetQuaCapNhatVanDon(v)
        if moi == "HOAN_HANG":
            return self._hoan_hang(v, don, nguoi)
        raise LoiNghiepVu(f"Trạng thái giao không hợp lệ: {moi}")

    @staticmethod
    def _giao_thanh_cong(v, don, nguoi):
        """Thông điệp 15–19 trong một giao dịch: đơn DANG_GIAO -> HOAN_THANH có điều kiện (Bảng 5.13); chỉ khi cập nhật được một dòng mới ghi
        ButToanGhiNhan BAN_HANG và, với đơn mua chịu, KhoanPhaiThu."""
        if DonHang.objects.filter(pk=don.pk, trang_thai="DANG_GIAO").update(trang_thai="HOAN_THANH", ngay_giao_thanh_cong=timezone.now()) == 0:
            return KetQuaCapNhatVanDon(v, da_xu_ly_truoc=True)
        v.cap_nhat("THANH_CONG")                                                    # 15
        don.refresh_from_db()
        px = PhieuXuat.objects.filter(don_hang=don, loai="BAN_HANG").first()
        if px is None:
            raise LoiNghiepVu("Đơn chưa có phiếu xuất bán hàng để chốt giá vốn")
        hom = timezone.localdate()
        ButToanGhiNhan.objects.get_or_create(don_hang=don, loai="BAN_HANG", defaults=dict(                       # 17
            ngay_ghi_nhan=hom, doanh_thu=don.tien_hang, chiet_khau=don.tien_chiet_khau, hang_tra_lai=0, gia_von=px.tong_gia_von, giam_cong_no=0))
        if don.hinh_thuc_tt == "MUA_CHIU" and not KhoanPhaiThu.objects.filter(don_hang=don).exists():
            KhoanPhaiThu.tao(don, don.tong_thanh_toan, hom)                                                       # 18
        LichSuTrangThaiDon.objects.create(don_hang=don, trang_thai_cu="DANG_GIAO", trang_thai_moi="HOAN_THANH",
                                          ly_do="Đơn vị vận chuyển xác nhận giao thành công toàn bộ (BR14)", nguoi_thuc_hien=nguoi)
        return KetQuaCapNhatVanDon(v)

    @staticmethod
    def _hoan_hang(v, don, nguoi):
        """UC13 A3 (BR12): đơn Giao thất bại và tạo lệnh nhận hàng hoàn (phiếu nhập nháp HOAN_NHAP gắn phiếu xuất gốc) cho kho (UC17).
        phieu_nhap.nhan_vien_id NOT NULL nên ghi NV của phiếu xuất gốc (docs/07 Q9)."""
        px = PhieuXuat.objects.filter(don_hang=don, loai="BAN_HANG").first()
        if px is None:
            raise LoiNghiepVu("Đơn chưa có phiếu xuất bán hàng để tạo lệnh nhận hàng hoàn")
        don.chuyen_trang_thai("GIAO_THAT_BAI", "Vận chuyển xác nhận hoàn hàng (BR12)", nguoi)
        v.cap_nhat("HOAN_HANG")
        lenh = PhieuNhap.objects.create(ma_phieu=ma_moi("PN"), loai="HOAN_NHAP", nhan_vien=px.nhan_vien, phieu_xuat_goc=px)
        for c in px.chi_tiet.all():
            ChiTietPhieuNhap.objects.create(phieu_nhap=lenh, bien_the=c.bien_the, so_luong=c.so_luong, gia_von_don_vi=c.gia_von_don_vi, gia_von_binh_quan_sau=c.gia_von_don_vi)
        return KetQuaCapNhatVanDon(v, lenh_hoan_nhap=lenh)
