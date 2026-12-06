"""Điều khiển module M5 – thu và hoàn tiền: UC08 (Hình 3.12), UC19 (Hình 3.14), UC21. Cổng thanh toán chỉ giao tiếp qua adapter (Hình 3.13)."""
import logging
from dataclasses import dataclass
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone

from ..loi import KhongCoQuyen, LoiNghiepVu
from ..models import ChiTietDonHang, DeNghiHoanTien, DonHang, GiaoDichThanhToan, GiuHang, KhoanPhaiThu, TonKho
from ..tich_hop.cong_thanh_toan import cong as cong_gia_lap
from .chung import yeu_cau_vai_tro

LOG = logging.getLogger(__name__)
DON, KHOAN = "DON_TRA_TRUOC", "KHOAN_PHAI_THU"      # loại đối tượng thanh toán


@dataclass
class KetQuaXuLy:
    giao_dich: GiaoDichThanhToan
    da_ghi_truoc: bool = False       # mã đã ghi thành công trước đó, trả kết quả cũ
    tien_cho_hoan: bool = False      # đơn đã hủy, tiền đưa vào "Tiền chờ hoàn"
    thong_bao: str = ""


@dataclass
class KetQuaThucHienHoan:
    de_nghi: DeNghiHoanTien
    giao_dich_moi: list
    da_hoan_du: bool
    thong_bao: str = ""


def _tong(qs):
    return qs.aggregate(t=Sum("so_tien"))["t"] or Decimal(0)


def _thu_ok():
    return GiaoDichThanhToan.objects.filter(loai="THU", trang_thai="THANH_CONG")


def tong_thu_don(don_id):
    """Đã thu của đơn trả trước = Σ so_tien THU, THANH_CONG gắn đơn (Bảng 5.14)."""
    return _tong(_thu_ok().filter(don_hang_id=don_id))


def tong_thu_hop_le(don_id):
    """Σ THU Thành công của đơn, trực tiếp hoặc qua khoản phải thu của đơn (UC21 bước 2)."""
    return _tong(_thu_ok().filter(Q(don_hang_id=don_id) | Q(khoan_phai_thu__don_hang_id=don_id)))


def _hoan_con_hieu_luc(**loc):
    return _tong(GiaoDichThanhToan.objects.filter(loai="HOAN", **loc).exclude(trang_thai="THAT_BAI"))


class ThanhToanCtrl:
    def __init__(self, cong=cong_gia_lap):
        self.cong = cong

    @staticmethod
    def _khoa():
        return settings.BANSI_KHOA_CONG

    # ============================ UC08 – Thanh toán trực tuyến ============================
    @transaction.atomic
    def tao_thanh_toan(self, doi_tuong, so_tien, khach_hang_id):
        """Thông điệp 2–12. Đơn trả trước: số tiền = tổng thanh toán − đã thu, tham số so_tien bị bỏ qua. Khoản phải thu: 0 < so_tien ≤ số dư.
        doi_tuong = (DON hoặc KHOAN, id). Kiểm chủ sở hữu ở tầng nghiệp vụ."""
        loai, doi_tuong_id = doi_tuong
        if loai == DON:
            don = DonHang.objects.get(pk=doi_tuong_id)
            if don.khach_hang_id != khach_hang_id:
                raise KhongCoQuyen("Đơn không thuộc khách hàng này")
            if don.hinh_thuc_tt != "TRA_TRUOC":
                raise LoiNghiepVu("Chỉ thanh toán trực tuyến cho đơn trả trước")
            if don.trang_thai not in ("CHO_THANH_TOAN", "CHO_XU_LY_NGOAI_LE"):
                raise LoiNghiepVu(f"Đơn đang ở {don.trang_thai}, không còn nhận thanh toán")
            so_can_thu = don.tong_thanh_toan - tong_thu_don(don.pk)        # thông điệp 3–4
            if so_can_thu <= 0:
                raise LoiNghiepVu("Đơn đã thu đủ")
            gd = GiaoDichThanhToan.khoi_tao(self._ma("ONL"), "THU", "ONLINE", so_can_thu, don_hang=don)
        else:
            k = KhoanPhaiThu.objects.get(pk=doi_tuong_id)
            if k.khach_hang_id != khach_hang_id:
                raise KhongCoQuyen("Khoản phải thu không thuộc khách hàng này")
            if not so_tien or so_tien <= 0 or so_tien > k.so_du:         # thông điệp 5–6
                raise LoiNghiepVu(f"Số tiền phải lớn hơn 0 và không vượt số dư {k.so_du}")
            so_can_thu = Decimal(so_tien)
            gd = GiaoDichThanhToan.khoi_tao(self._ma("ONL"), "THU", "ONLINE", so_can_thu, khoan_phai_thu=k)
        gd.save()                                                          # 7
        return {"ma_tham_chieu": gd.ma_tham_chieu, "url": self.cong.tao_yeu_cau(gd.ma_tham_chieu, so_can_thu), "so_tien": so_can_thu}   # 8–12

    @staticmethod
    def _ma(tien_to):
        import uuid
        return f"{tien_to}-{timezone.now():%y%m%d%H%M%S}-{uuid.uuid4().hex[:6].upper()}"

    @transaction.atomic
    def xu_ly_ket_qua(self, ma_tham_chieu, so_tien, ket_qua, chu_ky):
        """Thông điệp 16–36. Bốn nhánh loại trừ: (1) mã đã ghi thành công: trả kết quả cũ; (2) sai chữ ký hoặc số tiền: CAN_DOI_SOAT;
        (3) cổng báo thất bại: THAT_BAI; (4) thành công: một giao dịch dữ liệu ghi giao dịch, cập nhật đơn hoặc khoản phải thu.
        Tham số ket_qua (THANH_CONG hoặc THAT_BAI) thêm vào thông điệp 16 vì sơ đồ rẽ nhánh theo kết quả cổng và chữ ký bao phủ kết quả (docs/07 mục 7.6)."""
        gd = GiaoDichThanhToan.objects.select_for_update().filter(ma_tham_chieu=ma_tham_chieu).first()
        if gd is None:
            raise LoiNghiepVu(f"Mã tham chiếu không tồn tại: {ma_tham_chieu}")
        if gd.trang_thai == "THANH_CONG":   # A3, thông điệp 17–18
            return KetQuaXuLy(gd, da_ghi_truoc=True, thong_bao="Khoản thu đã được ghi nhận trước đó; trả kết quả cũ")
        if gd.loai != "THU" or gd.phuong_thuc != "ONLINE":
            raise LoiNghiepVu("Mã tham chiếu không phải khoản thu trực tuyến")
        if gd.trang_thai in ("CAN_DOI_SOAT", "THAT_BAI"):
            return KetQuaXuLy(gd, thong_bao=f"Giao dịch đang ở {gd.trang_thai}, chờ Kế toán xử lý, không tự ghi nhận")
        if not gd.xac_minh(chu_ky, ket_qua, self._khoa(), so_tien):   # A4
            gd.cap_nhat("CAN_DOI_SOAT")                                # 19
            return KetQuaXuLy(gd, thong_bao="Sai chữ ký hoặc số tiền; chuyển Cần đối soát")
        if ket_qua == "THAT_BAI":                                     # A1
            gd.cap_nhat("THAT_BAI")                                   # 20
            return KetQuaXuLy(gd, thong_bao="Thanh toán thất bại")
        if ket_qua != "THANH_CONG":
            raise LoiNghiepVu(f"Kết quả cổng không hợp lệ: {ket_qua}")
        return self._ap_dung_thu_online(gd)

    def _ap_dung_thu_online(self, gd):
        """Nhánh thanh toán thành công, thông điệp 21–35."""
        if gd.don_hang_id:
            don = DonHang.objects.select_for_update().get(pk=gd.don_hang_id)
            if don.trang_thai != "DA_HUY" and gd.so_tien > don.tong_thanh_toan - tong_thu_don(don.pk):   # đơn còn hiệu lực: không thu vượt (BR13)
                gd.cap_nhat("CAN_DOI_SOAT")
                return KetQuaXuLy(gd, thong_bao="Số tiền vượt số còn phải thu của đơn; chuyển Cần đối soát")
            gd.cap_nhat("THANH_CONG")                                 # 21
            return self._cap_nhat_sau_khi_thu_don(don, gd, None)
        k = KhoanPhaiThu.objects.select_for_update().get(pk=gd.khoan_phai_thu_id)
        if gd.so_tien > k.so_du:
            gd.cap_nhat("CAN_DOI_SOAT")
            return KetQuaXuLy(gd, thong_bao="Số tiền vượt số dư khoản phải thu; chuyển Cần đối soát")
        gd.cap_nhat("THANH_CONG")                                     # 21
        k.ghi_thu(gd.so_tien)                                         # 34–35
        return KetQuaXuLy(gd, thong_bao="Đã ghi thu khoản phải thu")

    def _cap_nhat_sau_khi_thu_don(self, don, gd, nguoi):
        """Dùng chung UC08 (Hình 3.12 thông điệp 22–33) và UC19 (Hình 3.14b bước 6–10). Đơn đã hủy: giữ Đã hủy, vào Tiền chờ hoàn, không giữ hàng."""
        if don.trang_thai == "DA_HUY":   # UC08 A6, UC19 A4
            LOG.info("Đơn %s đã hủy nhưng đã nhận %s (mã %s): vào Tiền chờ hoàn, NV bán hàng lập đề nghị THU_SAU_HUY (UC21)", don.ma_don, gd.so_tien, gd.ma_tham_chieu)
            return KetQuaXuLy(gd, tien_cho_hoan=True, thong_bao="Đơn đã hủy; khoản thu được ghi và đưa vào Tiền chờ hoàn")
        da_thu = tong_thu_don(don.pk)                                 # 22
        if da_thu < don.tong_thanh_toan:
            don.trang_thai_tt = "THU_MOT_PHAN"                        # 32
            don.save()
            return KetQuaXuLy(gd, thong_bao=f"Thu một phần; còn phải thu {don.tong_thanh_toan - da_thu}")
        don.trang_thai_tt = "DA_THU_DU"                               # 23
        thong_bao = "Đã thu đủ"
        if don.trang_thai == "CHO_THANH_TOAN":
            for g in GiuHang.objects.select_for_update().filter(don_hang=don, trang_thai="DANG_GIU"):
                g.bo_han_giu()                                        # 24 (BR08)
            don.chuyen_trang_thai("SAN_SANG_XUAT", "Thu đủ tổng thanh toán; bỏ hạn giữ hàng", nguoi)   # 25
        elif don.trang_thai == "CHO_XU_LY_NGOAI_LE":
            thong_bao = ("Đã thu đủ và giữ lại đủ hàng; đơn Sẵn sàng xuất kho" if self._thu_giu_lai(don, nguoi)
                         else "Đã thu đủ nhưng thiếu hàng; đơn ở lại Chờ xử lý ngoại lệ (DA_TT_THIEU_HANG)")
        don.save()
        return KetQuaXuLy(gd, thong_bao=thong_bao)

    @staticmethod
    def _thu_giu_lai(don, nguoi):
        """UC08 A5, UC12 bước 4 (thông điệp 26–31): đơn quá hạn giữ vừa thu đủ. Khóa tồn theo thứ tự SKU; giữ nguyên DANG_GIU còn đủ số lượng; SKU chưa có phân bổ hoặc thiếu
        thì giải phóng bản ghi cũ rồi tạo GiuHang mới đủ số lượng (het_han_luc = null). Chỉ ghi nhận khi mọi SKU giữ đủ, không kích hoạt lại bản ghi lịch sử.
        Thiếu thì giữ nguyên mọi thứ và đặt lý do DA_TT_THIEU_HANG. Trả True nếu đơn chuyển SAN_SANG_XUAT."""
        dong = list(ChiTietDonHang.objects.filter(don_hang=don).order_by("bien_the_id"))
        ton = {t.bien_the_id: t for t in TonKho.objects.select_for_update().filter(bien_the_id__in=[d.bien_the_id for d in dong]).order_by("bien_the_id")}   # 26–27
        hien = {g.bien_the_id: g for g in GiuHang.objects.select_for_update().filter(don_hang=don, trang_thai="DANG_GIU")}
        for d in dong:
            g, t = hien.get(d.bien_the_id), ton.get(d.bien_the_id)
            if (g is None or g.so_luong != d.so_luong) and (t is None or t.kha_dung + (g.so_luong if g else 0) < d.so_luong):
                don.ly_do_ngoai_le = "DA_TT_THIEU_HANG"               # 31
                return False
        for d in dong:
            g = hien.get(d.bien_the_id)
            if g and g.so_luong == d.so_luong:
                g.bo_han_giu()
                continue
            t = ton[d.bien_the_id]
            if g:
                g.giai_phong()                                       # bản ghi cũ giữ làm lịch sử
                t.giai_phong(g.so_luong)
            t.giu(d.so_luong)
            GiuHang.objects.create(don_hang=don, bien_the_id=d.bien_the_id, so_luong=d.so_luong, trang_thai="DANG_GIU", het_han_luc=None)   # 28
            t.luu()
        don.chuyen_trang_thai("SAN_SANG_XUAT", "Khách thu đủ; giữ lại đủ hàng", nguoi)   # 29
        don.ngay_vao_ngoai_le = don.ly_do_ngoai_le = None
        return True

    def lay_ket_qua(self, ma_tham_chieu, khach_hang_id):
        """Thông điệp 39–42: chỉ chủ giao dịch được xem."""
        gd = GiaoDichThanhToan.objects.select_related("don_hang", "khoan_phai_thu").filter(ma_tham_chieu=ma_tham_chieu).first()
        if gd is None:
            raise LoiNghiepVu("Không tìm thấy giao dịch")
        chu = gd.don_hang.khach_hang_id if gd.don_hang_id else gd.khoan_phai_thu.khach_hang_id
        if chu != khach_hang_id:
            raise KhongCoQuyen("Giao dịch không thuộc khách hàng này")
        return gd

    # ---- Đối soát (UC08 A2, UC21 A3) và xử lý Cần đối soát (Hình 3.15) ----
    def doi_soat_giao_dich_cho_xac_minh(self):
        """Mỗi giao dịch xử lý trong một giao dịch dữ liệu riêng để một lỗi không kéo theo các mục khác. Gọi từ lệnh tac_vu_dinh_ky."""
        for gid in list(GiaoDichThanhToan.objects.filter(trang_thai="CHO_XAC_MINH").order_by("id").values_list("id", flat=True)):
            try:
                with transaction.atomic():
                    self._doi_soat_mot(gid)
            except Exception:   # noqa: BLE001 - lỗi một mục không dừng cả đợt
                LOG.exception("Đối soát giao dịch %s lỗi", gid)

    def _doi_soat_mot(self, gid):
        gd = GiaoDichThanhToan.objects.select_for_update().get(pk=gid)
        if gd.trang_thai != "CHO_XAC_MINH":
            return
        if gd.loai == "THU":
            kq = self.cong.truy_van_ket_qua(gd.ma_tham_chieu)
            if kq == "THANH_CONG":
                self._ap_dung_thu_online(gd)
            elif kq == "THAT_BAI":
                gd.cap_nhat("THAT_BAI")
        else:
            kq = self.cong.truy_van_hoan(gd.ma_tham_chieu)
            if kq == "THANH_CONG":
                gd.cap_nhat("THANH_CONG")
                self._hoan_tat_de_nghi_neu_du(DeNghiHoanTien.objects.select_for_update().get(pk=gd.de_nghi_hoan_tien_id))
            elif kq == "TU_CHOI":   # cổng xác nhận chưa hoàn: cho phép thử lại
                gd.cap_nhat("THAT_BAI")

    @transaction.atomic
    def quyet_dinh_doi_soat(self, giao_dich_id, hop_le, ke_toan_id):
        ke_toan = yeu_cau_vai_tro(ke_toan_id, "KE_TOAN")
        gd = GiaoDichThanhToan.objects.select_for_update().get(pk=giao_dich_id)
        if gd.trang_thai != "CAN_DOI_SOAT":
            raise LoiNghiepVu("Giao dịch không ở trạng thái Cần đối soát")
        gd.nguoi_xac_nhan = ke_toan
        if not hop_le:
            gd.cap_nhat("THAT_BAI")
            return KetQuaXuLy(gd, thong_bao="Kế toán từ chối ghi nhận")
        if gd.loai == "HOAN":
            gd.cap_nhat("THANH_CONG")
            self._hoan_tat_de_nghi_neu_du(DeNghiHoanTien.objects.select_for_update().get(pk=gd.de_nghi_hoan_tien_id))
            return KetQuaXuLy(gd, thong_bao="Kế toán xác nhận giao dịch hoàn hợp lệ")
        return self._ap_dung_thu_online(gd)   # Kế toán đã xác minh ngoài hệ thống; vẫn không cho thu vượt số còn phải thu

    # ============================ UC19 – Ghi nhận thanh toán thủ công (Hình 3.14) ============================
    @transaction.atomic
    def ghi_thu(self, doi_tuong, so_tien, phuong_thuc, ngay_thu, ma_tham_chieu, chung_tu, ke_toan_id):
        """Kiểm mã tham chiếu, chứng từ, số tiền dương (A2); trong một giao dịch khóa đơn hoặc khoản phải thu, kiểm lại mã tham chiếu (đã ghi thành công trả giao dịch cũ, A1)
        và số tiền không vượt phần còn thiếu của đối tượng còn hiệu lực; đơn đã hủy ghi số tiền thực nhận không bị chặn (A4)."""
        ke_toan = yeu_cau_vai_tro(ke_toan_id, "KE_TOAN")
        ma = (ma_tham_chieu or "").strip()
        if not ma or not (chung_tu or "").strip():
            raise LoiNghiepVu("Phải nhập mã tham chiếu ngân hàng và đính kèm chứng từ (UC19 A2)")
        if not so_tien or so_tien <= 0 or not ngay_thu:
            raise LoiNghiepVu("Số tiền phải là số dương và phải nhập ngày thu (UC19 A2)")
        if phuong_thuc not in ("CHUYEN_KHOAN", "TIEN_MAT"):
            raise LoiNghiepVu("Ghi thủ công chỉ nhận chuyển khoản hoặc tiền mặt")
        so_tien, loai, doi_tuong_id = Decimal(so_tien), *doi_tuong
        if loai == DON:   # thông điệp 4: khóa đơn
            don = DonHang.objects.select_for_update().get(pk=doi_tuong_id)
            if don.hinh_thuc_tt != "TRA_TRUOC":
                raise LoiNghiepVu("Đơn mua chịu thu qua khoản phải thu, không ghi vào đơn")
        else:
            khoan = KhoanPhaiThu.objects.select_for_update().get(pk=doi_tuong_id)
        cu = GiaoDichThanhToan.objects.filter(ma_tham_chieu=ma).first()   # thông điệp 3: kiemTraTrung
        if cu:
            if cu.trang_thai == "THANH_CONG":
                return KetQuaXuLy(cu, da_ghi_truoc=True, thong_bao="Mã tham chiếu đã được ghi nhận thành công; không ghi lại (UC19 A1)")
            raise LoiNghiepVu(f"Mã tham chiếu {ma} đã được dùng cho một giao dịch khác chưa thành công")
        if loai == DON:
            if don.trang_thai != "DA_HUY":
                if don.trang_thai not in ("CHO_THANH_TOAN", "CHO_XU_LY_NGOAI_LE"):
                    raise LoiNghiepVu(f"Đơn đang ở {don.trang_thai}, không còn nhận thanh toán")
                con = don.tong_thanh_toan - tong_thu_don(don.pk)
                if so_tien > con:
                    raise LoiNghiepVu(f"Số tiền vượt số còn phải thu {con} của đơn (BR13)")
        elif so_tien > khoan.so_du:
            raise LoiNghiepVu(f"Số tiền vượt số dư {khoan.so_du} của khoản phải thu (BR13)")
        gd = GiaoDichThanhToan.khoi_tao(ma, "THU", phuong_thuc, so_tien, chung_tu=chung_tu.strip(), nguoi_xac_nhan=ke_toan, trang_thai="THANH_CONG",
                                        thoi_diem=timezone.now().replace(year=ngay_thu.year, month=ngay_thu.month, day=ngay_thu.day),
                                        **({"don_hang": don} if loai == DON else {"khoan_phai_thu": khoan}))
        gd.save()                                                         # thông điệp 5
        if loai == DON:
            return self._cap_nhat_sau_khi_thu_don(don, gd, ke_toan)
        khoan.ghi_thu(so_tien)                                            # thông điệp 11
        return KetQuaXuLy(gd, thong_bao=f"Đã ghi thu khoản phải thu; số dư còn {khoan.so_du}")

    def danh_sach_tien_cho_hoan(self, nhan_vien_id):
        """UC08 A6, UC19 A4: đơn Đã hủy có tiền thu chưa được các đề nghị còn hiệu lực bao phủ."""
        yeu_cau_vai_tro(nhan_vien_id, "KE_TOAN", "BAN_HANG")
        kq = []
        for d in DonHang.objects.filter(trang_thai="DA_HUY").order_by("id"):
            nghia_vu = _tong(DeNghiHoanTien.objects.filter(don_hang=d).exclude(trang_thai="TU_CHOI"))
            if tong_thu_don(d.pk) > nghia_vu:
                kq.append(d)
        return kq

    # ============================ UC21 – Duyệt và thực hiện hoàn tiền ============================
    def danh_sach_de_nghi_cho_duyet(self, ke_toan_id):
        yeu_cau_vai_tro(ke_toan_id, "KE_TOAN")
        return DeNghiHoanTien.objects.filter(trang_thai="CHO_DUYET").order_by("created_at")

    @transaction.atomic
    def duyet_hoan_tien(self, de_nghi_id, ke_toan_id):
        """Người duyệt có vai trò KE_TOAN, khác người lập (A1). Tổng nghĩa vụ hoàn của đơn = Σ so_tien đề nghị Chờ duyệt, Đã duyệt, Đã hoàn (mỗi đề nghị đúng một lần,
        không cộng giao dịch HOAN), không vượt Σ THU Thành công của đơn. Giới hạn theo nghĩa vụ đã chốt của yêu cầu do UC14 kiểm khi lập đề nghị (docs/07 mục 7.6)."""
        ke_toan = yeu_cau_vai_tro(ke_toan_id, "KE_TOAN")
        dn = DeNghiHoanTien.objects.select_for_update().get(pk=de_nghi_id)
        DonHang.objects.select_for_update().get(pk=dn.don_hang_id)
        if dn.trang_thai != "CHO_DUYET":
            raise LoiNghiepVu("Đề nghị không ở trạng thái Chờ duyệt")
        if dn.nguoi_lap_id == ke_toan.pk:
            raise LoiNghiepVu("Người duyệt phải khác người lập đề nghị (UC21 A1)")
        nghia_vu = _tong(DeNghiHoanTien.objects.filter(don_hang_id=dn.don_hang_id, trang_thai__in=["CHO_DUYET", "DA_DUYET", "DA_HOAN"]))
        da_thu = tong_thu_hop_le(dn.don_hang_id)
        if nghia_vu > da_thu:
            raise LoiNghiepVu(f"Tổng nghĩa vụ hoàn {nghia_vu} vượt tổng đã thu {da_thu}; trả đề nghị về NV bán hàng xem lại (UC21 A1)")
        dn.duyet(ke_toan)
        return dn

    @transaction.atomic
    def tu_choi_hoan_tien(self, de_nghi_id, ke_toan_id, ly_do):
        """A5: chỉ từ chối đề nghị đang Chờ duyệt; lý do ghi nhật ký."""
        ke_toan = yeu_cau_vai_tro(ke_toan_id, "KE_TOAN")
        if not (ly_do or "").strip():
            raise LoiNghiepVu("Phải nhập lý do từ chối")
        dn = DeNghiHoanTien.objects.select_for_update().get(pk=de_nghi_id)
        dn.tu_choi(ke_toan)
        LOG.info("UC21 A5: đề nghị %s bị từ chối bởi nhân viên %s. Lý do: %s", de_nghi_id, ke_toan_id, ly_do)
        return dn

    @transaction.atomic
    def thuc_hien_hoan(self, de_nghi_id, ke_toan_id, thu_cong=None):
        """Bước 3–5 (và thử lại). Khóa đơn và đề nghị; phân bổ phần còn được hoàn vào các THU gốc, mới nhất trước, kiểm riêng (a) tổng HOAN của đề nghị và (b) tổng HOAN trên
        THU gốc, đều gồm Thành công, Khởi tạo, Chờ xác minh, Cần đối soát, không gồm Thất bại. Mỗi HOAN gắn đúng một đề nghị và một THU gốc. Thu online gửi yêu cầu hoàn tới cổng
        (A2 từ chối, A3 không phản hồi); thu chuyển khoản hoặc tiền mặt cần Kế toán nhập mã tham chiếu và chứng từ trong thu_cong = {id THU gốc: (ma, chung_tu)}.
        Toàn bộ kế hoạch được kiểm trước khi tạo giao dịch nào."""
        ke_toan = yeu_cau_vai_tro(ke_toan_id, "KE_TOAN")
        dn = DeNghiHoanTien.objects.select_for_update().get(pk=de_nghi_id)
        DonHang.objects.select_for_update().get(pk=dn.don_hang_id)
        thu_cong = thu_cong or {}
        if dn.nguoi_lap_id == ke_toan.pk:
            raise LoiNghiepVu("Người thực hiện hoàn phải khác người lập đề nghị")
        if dn.trang_thai == "DA_HOAN":
            return KetQuaThucHienHoan(dn, [], True, "Đề nghị đã hoàn đủ")
        if dn.trang_thai != "DA_DUYET":
            raise LoiNghiepVu("Chỉ thực hiện hoàn đề nghị đã duyệt")
        if GiaoDichThanhToan.objects.filter(de_nghi_hoan_tien=dn, loai="HOAN", trang_thai="CHO_XAC_MINH").exists():
            raise LoiNghiepVu("Có giao dịch hoàn đang Chờ xác minh; chưa được hoàn lại cho đến khi đối soát xác nhận chưa hoàn (UC21 A3)")
        con_lai = dn.so_tien - _hoan_con_hieu_luc(de_nghi_hoan_tien=dn)
        if con_lai <= 0:
            return KetQuaThucHienHoan(dn, [], False, "Phần hoàn của đề nghị đang được xử lý; chờ đối soát hoặc xác nhận")

        ke = []   # kế hoạch phân bổ, kiểm trước (a) và (b)
        thu_goc = _thu_ok().filter(Q(don_hang_id=dn.don_hang_id) | Q(khoan_phai_thu__don_hang_id=dn.don_hang_id)).order_by("-id")
        for thu in thu_goc:
            if con_lai == 0:
                break
            duoc_hoan = thu.so_tien - _hoan_con_hieu_luc(giao_dich_goc=thu)
            if duoc_hoan > 0:
                x = min(con_lai, duoc_hoan)
                ke.append((thu, x))
                con_lai -= x
        if con_lai > 0:
            raise LoiNghiepVu(f"Các khoản thu gốc không còn đủ phần được hoàn cho đề nghị (thiếu {con_lai})")
        for thu, _ in ke:
            if thu.phuong_thuc != "ONLINE":
                tt = thu_cong.get(thu.pk)
                if not tt or not (tt[0] or "").strip() or not (tt[1] or "").strip():
                    raise LoiNghiepVu(f"Khoản thu {thu.ma_tham_chieu} là chuyển khoản hoặc tiền mặt: nhập mã tham chiếu và chứng từ của lần hoàn (UC21 bước 4)")
                if GiaoDichThanhToan.objects.filter(ma_tham_chieu=tt[0].strip()).exists():
                    raise LoiNghiepVu(f"Mã tham chiếu hoàn {tt[0]} đã được dùng")

        moi, thong_bao = [], "Đã thực hiện hoàn"
        for thu, so_tien in ke:
            if thu.phuong_thuc == "ONLINE":
                hoan = GiaoDichThanhToan.khoi_tao(self._ma("HOAN"), "HOAN", "ONLINE", so_tien, de_nghi_hoan_tien=dn, giao_dich_goc=thu, nguoi_xac_nhan=ke_toan)
                hoan.save()
                kq = self.cong.yeu_cau_hoan_tien(thu.ma_tham_chieu, hoan.ma_tham_chieu, so_tien)
                hoan.cap_nhat({"THANH_CONG": "THANH_CONG", "TU_CHOI": "THAT_BAI"}.get(kq, "CHO_XAC_MINH"))
                moi.append(hoan)
                if kq == "TU_CHOI":
                    thong_bao = "Cổng từ chối hoàn; đề nghị giữ Đã duyệt để thử lại hoặc hoàn thủ công (UC21 A2)"
                elif kq != "THANH_CONG":
                    thong_bao = "Cổng không phản hồi; giao dịch hoàn Chờ xác minh (UC21 A3)"
                if kq != "THANH_CONG":
                    break   # dừng ngay khi một phần chưa hoàn xong
            else:
                ma, chung_tu = thu_cong[thu.pk]
                hoan = GiaoDichThanhToan.khoi_tao(ma.strip(), "HOAN", thu.phuong_thuc, so_tien, de_nghi_hoan_tien=dn, giao_dich_goc=thu, chung_tu=chung_tu.strip(),
                                                  nguoi_xac_nhan=ke_toan, trang_thai="THANH_CONG")
                hoan.save()
                moi.append(hoan)
        return KetQuaThucHienHoan(dn, moi, self._hoan_tat_de_nghi_neu_du(dn), thong_bao)

    @staticmethod
    def _hoan_tat_de_nghi_neu_du(dn):
        """Tổng HOAN Thành công bằng số đề nghị thì Đã hoàn; cập nhật trạng thái thanh toán của đơn trả trước (hoàn hết số đã thu: DA_HOAN, mới hoàn một phần: DA_HOAN_MOT_PHAN).
        Yêu cầu hủy, trả, đổi liên quan chỉ Hoàn tất ở UC14 khi mọi nghĩa vụ xong nên không đổi ở đây."""
        da_hoan = _tong(GiaoDichThanhToan.objects.filter(de_nghi_hoan_tien=dn, loai="HOAN", trang_thai="THANH_CONG"))
        don = DonHang.objects.get(pk=dn.don_hang_id)
        if don.hinh_thuc_tt == "TRA_TRUOC":
            hoan_don = _tong(GiaoDichThanhToan.objects.filter(de_nghi_hoan_tien__don_hang_id=don.pk, loai="HOAN", trang_thai="THANH_CONG"))
            if hoan_don > 0:
                don.trang_thai_tt = "DA_HOAN" if hoan_don >= tong_thu_hop_le(don.pk) else "DA_HOAN_MOT_PHAN"
                don.save()
        if da_hoan >= dn.so_tien:
            dn.trang_thai = "DA_HOAN"
            dn.save()
            return True
        return False
