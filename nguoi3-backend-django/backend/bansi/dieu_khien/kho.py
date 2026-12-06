"""Điều khiển module M4 – Kho: UC15, UC16, UC17, UC18, UC29. Tên phương thức lấy theo thông điệp Hình 3.9 (UC16), Hình 3.18a (UC17)."""
import threading
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction
from django.db.models import Q

from ..loi import LoiNghiepVu, SkuDangKiemKe
from ..models import (BienThe, ChiPhi, ChiTietDonHang, ChiTietKiemKe, ChiTietPhieuNhap, ChiTietYeuCau, DonHang, GiuHang, PhieuKiemKe,
                      PhieuNhap, PhieuXuat, TonKho)
from .chung import ma_moi, yeu_cau_vai_tro


class LuotDem:
    """Sổ các lượt đếm kiểm kê đang mở (BR11). 31 bảng của RPN3 không có cột lưu "lượt đếm đang mở" nên giữ trong bộ nhớ
    máy chủ ứng dụng duy nhất (RPN3 chương 1); khởi động lại làm mất lượt đang mở, khớp UC18 "lượt gián đoạn thì hủy, đếm lại" (docs/07 mục 7.6)."""
    _luot, _pham_vi, _khoa = {}, {}, threading.Lock()

    @classmethod
    def dat_lai(cls):
        cls._luot.clear()
        cls._pham_vi.clear()

    @classmethod
    def bat_dau(cls, phieu_id, bien_the_id, ton_so_sach):
        with cls._khoa:
            if bien_the_id in cls._luot:
                return False
            cls._luot[bien_the_id] = (phieu_id, ton_so_sach)
            return True

    @classmethod
    def luot(cls, bien_the_id):
        return cls._luot.get(bien_the_id)

    @classmethod
    def ket_thuc(cls, bien_the_id):
        cls._luot.pop(bien_the_id, None)


def _khoa_ton(bien_the_ids, tao_neu_thieu=False):
    """Khóa bản ghi tồn theo thứ tự bien_the_id tăng dần (Bảng 4.37); SKU chưa có bản ghi tồn thì tạo mới khi nhập kho."""
    ids = sorted(set(bien_the_ids))
    ton = {t.bien_the_id: t for t in TonKho.objects.select_for_update().filter(bien_the_id__in=ids).order_by("bien_the_id")}
    for i in ids:
        if i not in ton:
            bt = BienThe.objects.get(pk=i)
            if not tao_neu_thieu:
                raise LoiNghiepVu(f"SKU {bt.sku} chưa có bản ghi tồn kho")
            ton[i] = TonKho.objects.create(bien_the=bt)
    return ton


def _luu(ton):
    for t in ton.values():
        t.luu()


def _khong_dang_dem(bien_the_list):
    for bt in bien_the_list:
        if LuotDem.luot(bt.pk):
            raise SkuDangKiemKe(bt.sku)


@dataclass
class KetQuaXuatKho:
    da_xuat: bool
    phieu_da_co_truoc: bool = False
    phieu_xuat: PhieuXuat | None = None
    sku_thieu_hoac_lech: list = field(default_factory=list)
    thong_bao: str = ""


@dataclass
class KetQuaKiemNhan:
    phieu: PhieuNhap
    da_xac_nhan_truoc: bool = False
    lenh_nhan_tiep: PhieuNhap | None = None
    don_da_huy: bool = False


class KhoCtrl:
    # ============================ UC15 – Nhập kho thành phẩm ============================
    @transaction.atomic
    def tao_phieu_nhap(self, nhan_vien_id):
        nv = yeu_cau_vai_tro(nhan_vien_id, "KHO")
        return PhieuNhap.objects.create(ma_phieu=ma_moi("PN"), loai="THANH_PHAM", nhan_vien=nv)

    @transaction.atomic
    def them_dong_nhap(self, phieu_nhap_id, sku, so_luong, gia_von):
        p = PhieuNhap.objects.get(pk=phieu_nhap_id)
        if p.trang_thai != "NHAP":
            raise LoiNghiepVu("Phiếu đã xác nhận không được sửa hay xóa; sai sót xử lý bằng kiểm kê (UC18)")
        if p.loai != "THANH_PHAM":
            raise LoiNghiepVu("Chỉ thêm dòng tay vào phiếu nhập thành phẩm")
        bt = BienThe.objects.filter(sku=(sku or "").strip()).first()
        if bt is None:
            raise LoiNghiepVu(f"SKU {sku} chưa tồn tại; đề nghị Quản trị viên khai báo biến thể trước (UC15 A1)")
        if so_luong <= 0:
            raise LoiNghiepVu("Số lượng phải lớn hơn 0")
        if gia_von is None or Decimal(gia_von) <= 0:
            raise LoiNghiepVu("Giá vốn đơn vị phải lớn hơn 0")
        return ChiTietPhieuNhap.objects.create(phieu_nhap=p, bien_the=bt, so_luong=so_luong, gia_von_don_vi=gia_von, gia_von_binh_quan_sau=gia_von)

    @transaction.atomic
    def xac_nhan_nhap_kho(self, phieu_nhap_id, nhan_vien_id):
        """Một giao dịch: khóa tồn theo thứ tự SKU, tăng tồn, tính lại giá vốn bình quân (BR10), ghi giá vốn sau từng dòng. Lỗi thì hoàn tác cả phiếu."""
        yeu_cau_vai_tro(nhan_vien_id, "KHO")
        p = PhieuNhap.objects.select_for_update().get(pk=phieu_nhap_id)
        if p.trang_thai == "DA_XAC_NHAN":
            return p  # xác nhận lặp: không cộng tồn lần hai
        if p.loai != "THANH_PHAM":
            raise LoiNghiepVu("UC15 chỉ xác nhận phiếu nhập thành phẩm")
        dong = list(p.chi_tiet.select_related("bien_the").order_by("bien_the_id"))
        if not dong:
            raise LoiNghiepVu("Phiếu chưa có dòng nào")
        _khong_dang_dem(d.bien_the for d in dong)
        ton = _khoa_ton([d.bien_the_id for d in dong], tao_neu_thieu=True)
        for d in dong:
            d.gia_von_binh_quan_sau = ton[d.bien_the_id].nhap(d.so_luong, d.gia_von_don_vi)
            d.save()
        _luu(ton)
        p.xac_nhan()
        return p

    # ============================ UC16 – Xuất kho theo đơn (Hình 3.9) ============================
    @transaction.atomic
    def bat_dau_chuan_bi(self, don_id, nhan_vien_id):
        """Thông điệp 2–4: đơn sang DANG_CHUAN_BI, trả phiếu lấy hàng. Gọi lặp không đổi trạng thái lần hai."""
        nv = yeu_cau_vai_tro(nhan_vien_id, "KHO")
        don = DonHang.objects.select_for_update().get(pk=don_id)
        if don.trang_thai == "SAN_SANG_XUAT":
            don.chuyen_trang_thai("DANG_CHUAN_BI", "Kho nhận lệnh xuất", nv)
        elif don.trang_thai != "DANG_CHUAN_BI":
            raise LoiNghiepVu(f"Chỉ chuẩn bị hàng cho đơn Sẵn sàng xuất kho; đơn đang ở {don.trang_thai}")
        dong = list(don.chi_tiet.select_related("bien_the__san_pham").order_by("bien_the_id"))
        gia_von = {t.bien_the_id: t.gia_von_binh_quan for t in TonKho.objects.filter(bien_the_id__in=[d.bien_the_id for d in dong])}
        return {"don_id": don.pk, "ma_don": don.ma_don, "dong": [
            {"sku": d.bien_the.sku, "ten": f"{d.bien_the.san_pham.ten_san_pham} · {d.bien_the.mau_sac} · {d.bien_the.kich_thuoc}",
             "so_luong": d.so_luong, "gia_von_binh_quan": gia_von.get(d.bien_the_id)} for d in dong]}

    @transaction.atomic
    def xac_nhan_xuat(self, don_id, ds_quet, nhan_vien_id):
        """Thông điệp 6–19. Đủ toàn bộ SKU: một PhieuXuat duy nhất, giảm tồn thực tế và tồn đã giữ, chốt giá vốn, GiuHang sang DA_XUAT, đơn sang DA_XUAT.
        Thiếu hoặc lệch: không xuất SKU nào, đơn sang CHO_XU_LY_NGOAI_LE (BR09). Kết quả đó được ghi chứ không hoàn tác nên trả về, không ném lỗi.
        ds_quet: danh sách {"sku", "so_luong"}."""
        nv = yeu_cau_vai_tro(nhan_vien_id, "KHO")
        don = DonHang.objects.select_for_update().get(pk=don_id)
        da_co = PhieuXuat.objects.filter(don_hang=don, loai="BAN_HANG").first()
        if da_co:  # A3: gửi lặp, trả phiếu đã có, không trừ tồn lần hai
            return KetQuaXuatKho(True, True, da_co, [], "Phiếu xuất của đơn đã tồn tại; không trừ tồn lần hai")
        if don.trang_thai == "DA_HUY":  # A2
            raise LoiNghiepVu("Đơn đã bị hủy trong lúc chuẩn bị; đưa hàng về vị trí cũ (UC16 A2)")
        if don.trang_thai != "DANG_CHUAN_BI":
            raise LoiNghiepVu(f"Chỉ xuất kho đơn Đang chuẩn bị hàng; đơn đang ở {don.trang_thai}")

        dong = list(don.chi_tiet.select_related("bien_the").order_by("bien_the_id"))
        _khong_dang_dem(d.bien_the for d in dong)
        quet = {}
        for q in ds_quet or []:
            sku = (q["sku"] or "").strip()
            quet[sku] = quet.get(sku, 0) + q["so_luong"]
        lech = [d.bien_the.sku for d in dong if quet.get(d.bien_the.sku, 0) != d.so_luong]   # bước 4: so sánh dsQuet với chi tiết đơn
        lech += [s for s in quet if s not in {d.bien_the.sku for d in dong}]
        giu = {g.bien_the_id: g for g in GiuHang.objects.select_for_update().filter(don_hang=don, trang_thai="DANG_GIU")}
        ton = _khoa_ton([d.bien_the_id for d in dong])
        for d in dong:  # thông điệp 8: kiểm tra GiuHang hiện hành
            g, t = giu.get(d.bien_the_id), ton[d.bien_the_id]
            if g is None or g.so_luong != d.so_luong or not g.con_hieu_luc() or t.ton_thuc_te < d.so_luong or t.ton_da_giu < d.so_luong:
                lech.append(d.bien_the.sku)
        lech = list(dict.fromkeys(lech))

        if lech:  # nhánh [thiếu hoặc lệch SKU]: thông điệp 17–19
            don.chuyen_trang_thai("CHO_XU_LY_NGOAI_LE", "Thiếu hoặc lệch SKU khi xuất kho: " + ", ".join(lech), nv)
            don.ly_do_ngoai_le = "THIEU_HANG_KHI_XUAT"
            don.save()
            return KetQuaXuatKho(False, False, None, lech, "Thiếu hoặc lệch SKU " + ", ".join(lech) + ": không xuất SKU nào, đơn chuyển Chờ xử lý ngoại lệ, đề nghị kiểm kê (BR09)")

        px = PhieuXuat.objects.create(ma_phieu=ma_moi("PX"), loai="BAN_HANG", don_hang=don, nhan_vien=nv)  # nhánh [đủ toàn bộ SKU]: thông điệp 9–15
        for d in dong:
            px.them_dong(d.bien_the, d.so_luong, ton[d.bien_the_id].xuat(d.so_luong))   # 10–12
            giu[d.bien_the_id].xac_nhan_xuat()                                          # 13
        _luu(ton)
        px.xac_nhan()
        don.chuyen_trang_thai("DA_XUAT", "Xuất kho đủ toàn bộ SKU", nv)                  # 14
        return KetQuaXuatKho(True, False, px, [], "Đã xuất kho; thông báo NV bán hàng lập vận đơn (UC13)")

    # ============================ UC17 – Nhận hàng trả, hàng hoàn (Hình 3.18a) ============================
    def mo_lenh_nhan_hang(self, phieu_nhap_id, nhan_vien_id):
        """Bước 1: SKU, số lượng tối đa còn được nhận và giá vốn trên phiếu xuất gốc."""
        yeu_cau_vai_tro(nhan_vien_id, "KHO")
        p = PhieuNhap.objects.get(pk=phieu_nhap_id)
        return [{"bien_the_id": c.bien_the_id, "sku": c.bien_the.sku, "so_luong_toi_da": c.so_luong, "gia_von_goc": c.gia_von_don_vi}
                for c in p.chi_tiet.select_related("bien_the")]

    @transaction.atomic
    def xac_nhan_phan_loai(self, phieu_nhap_id, ds_kiem_nhan, nhan_vien_id, duong_dan_bien_ban=None):
        """Thông điệp 2–6. Một giao dịch: khóa phiếu, kiểm Đạt + Lỗi + Không nhận không vượt số còn được nhận, tăng tồn bằng phần Đạt theo giá vốn gốc,
        tối đa một ChiPhi HANG_HONG cho phiếu, cộng dồn ChiTietYeuCau với hàng trả, tạo lệnh nhận tiếp nếu còn thiếu. Phiếu đã xác nhận trả kết quả cũ.
        ds_kiem_nhan: danh sách {"bien_the_id", "dat", "loi", "khong_nhan"}."""
        nv = yeu_cau_vai_tro(nhan_vien_id, "KHO")
        p = PhieuNhap.objects.select_for_update().get(pk=phieu_nhap_id)
        if p.trang_thai == "DA_XAC_NHAN":
            return KetQuaKiemNhan(p, da_xac_nhan_truoc=True)
        if p.loai not in ("HOAN_NHAP", "HANG_TRA"):
            raise LoiNghiepVu("UC17 chỉ xử lý lệnh nhận hàng HOAN_NHAP hoặc HANG_TRA")
        if p.phieu_xuat_goc_id is None:
            raise LoiNghiepVu("Lệnh nhận hàng phải gắn phiếu xuất gốc (BR10)")
        dong = list(p.chi_tiet.select_related("bien_the").order_by("bien_the_id"))
        nhap = {d["bien_the_id"]: d for d in ds_kiem_nhan or []}
        if set(nhap) - {c.bien_the_id for c in dong}:
            raise LoiNghiepVu("SKU không thuộc lệnh nhận hàng")
        for c in dong:  # bước 3: tổng ba số không vượt số còn được nhận
            d = nhap.get(c.bien_the_id)
            if d and (min(d["dat"], d["loi"], d["khong_nhan"]) < 0 or d["dat"] + d["loi"] + d["khong_nhan"] > c.so_luong):
                raise LoiNghiepVu(f"SKU {c.bien_the.sku}: số lượng không hợp lệ hoặc tổng Đạt + Lỗi + Không chấp nhận vượt số còn được nhận ({c.so_luong})")
        _khong_dang_dem(c.bien_the for c in dong)
        ton = _khoa_ton([c.bien_the_id for c in dong], tao_neu_thieu=True)
        tong_hong, con_thieu = Decimal(0), []
        for c in dong:
            d = nhap.get(c.bien_the_id) or {"dat": 0, "loi": 0, "khong_nhan": 0}
            muc_tieu, gia_goc = c.so_luong, c.gia_von_don_vi
            c.so_luong, c.so_luong_loi, c.so_luong_khong_nhan = d["dat"], d["loi"], d["khong_nhan"]
            c.gia_von_binh_quan_sau = ton[c.bien_the_id].nhap(d["dat"], gia_goc)   # bước 5: tăng tồn bằng phần Đạt
            c.save()
            tong_hong += gia_goc * d["loi"]
            if muc_tieu - d["dat"] - d["loi"] - d["khong_nhan"] > 0:
                con_thieu.append((c, muc_tieu - d["dat"] - d["loi"] - d["khong_nhan"], gia_goc))
            if p.loai == "HANG_TRA" and p.yeu_cau_huy_tra_id:
                self._cong_don_yeu_cau(p, c, d, gia_goc)
        _luu(ton)
        p.xac_nhan()
        so_tien = tong_hong.quantize(Decimal("1"), ROUND_HALF_UP)   # tối đa một dòng cho mỗi phiếu (UNIQUE khi HANG_HONG)
        if so_tien > 0 and not ChiPhi.objects.filter(phieu_nhap=p, loai_chi_phi="HANG_HONG").exists():
            ChiPhi.objects.create(loai_chi_phi="HANG_HONG", so_tien=so_tien, ngay_phat_sinh=p.ngay_xac_nhan.date(), phieu_nhap=p, yeu_cau_huy_tra=p.yeu_cau_huy_tra,
                                  nhan_vien=nv, mo_ta=f"Hàng hỏng/lỗi sản xuất khi kiểm nhận phiếu {p.ma_phieu}", chung_tu=duong_dan_bien_ban)
        tiep = None
        if con_thieu:  # bước 6: còn lượng chưa nhận thì tạo lệnh nhận tiếp
            tiep = PhieuNhap.objects.create(ma_phieu=ma_moi("PN"), loai=p.loai, nhan_vien=p.nhan_vien, phieu_xuat_goc=p.phieu_xuat_goc, yeu_cau_huy_tra=p.yeu_cau_huy_tra)
            for c, sl, gia in con_thieu:
                ChiTietPhieuNhap.objects.create(phieu_nhap=tiep, bien_the=c.bien_the, so_luong=sl, gia_von_don_vi=gia, gia_von_binh_quan_sau=gia)
        da_huy = False
        if tiep is None and p.loai == "HOAN_NHAP" and p.yeu_cau_huy_tra_id is None and p.phieu_xuat_goc.don_hang_id:  # hàng hoàn do giao thất bại: nhận đủ thì hủy đơn (BR15)
            don = DonHang.objects.select_for_update().get(pk=p.phieu_xuat_goc.don_hang_id)
            if don.trang_thai == "GIAO_THAT_BAI":
                don.chuyen_trang_thai("DA_HUY", "Kho xác nhận hoàn nhập sau giao thất bại (BR12, BR15)", nv)
                da_huy = True
        return KetQuaKiemNhan(p, False, tiep, da_huy)

    @staticmethod
    def _cong_don_yeu_cau(p, c, d, gia_goc):
        yc = ChiTietYeuCau.objects.filter(yeu_cau_huy_tra=p.yeu_cau_huy_tra, chi_tiet_don_hang__bien_the=c.bien_the).first()
        if yc is None:
            return
        if yc.so_luong_dat + yc.so_luong_loi_sx + yc.so_luong_khong_nhan + d["dat"] + d["loi"] + d["khong_nhan"] > yc.so_luong_yeu_cau:
            raise LoiNghiepVu("Tổng số lượng kiểm nhận vượt số lượng khách yêu cầu trả hoặc đổi")
        yc.so_luong_dat += d["dat"]
        yc.so_luong_loi_sx += d["loi"]
        yc.so_luong_khong_nhan += d["khong_nhan"]
        yc.gia_von_don_vi = yc.gia_von_don_vi or gia_goc
        yc.save()

    # ============================ UC18 – Kiểm kê kho ============================
    @transaction.atomic
    def lap_phieu_kiem_ke(self, nhan_vien_id, ds_bien_the_id):
        nv = yeu_cau_vai_tro(nhan_vien_id, "KHO")
        if not ds_bien_the_id or BienThe.objects.filter(pk__in=ds_bien_the_id).count() != len(set(ds_bien_the_id)):
            raise LoiNghiepVu("Phải chọn ít nhất một SKU hợp lệ cần kiểm kê")
        p = PhieuKiemKe.objects.create(ma_phieu=ma_moi("KK"), nguoi_lap=nv)
        LuotDem._pham_vi[p.pk] = set(ds_bien_the_id)
        return p

    @transaction.atomic
    def bat_dau_dem(self, phieu_id, bien_the_id, nhan_vien_id):
        """Hoàn tất phiếu nhập đang xử lý (A2); chụp tồn sổ sách và tạm dừng nhập, xuất của riêng SKU đó (BR11). Không giữ khóa CSDL trong lúc đếm. Trả tồn sổ sách."""
        yeu_cau_vai_tro(nhan_vien_id, "KHO")
        p = PhieuKiemKe.objects.get(pk=phieu_id)
        if p.trang_thai != "NHAP":
            raise LoiNghiepVu("Chỉ đếm khi phiếu ở trạng thái Nháp")
        pham_vi = LuotDem._pham_vi.get(phieu_id)
        if pham_vi and bien_the_id not in pham_vi:
            raise LoiNghiepVu("SKU không thuộc phạm vi phiếu kiểm kê")
        if PhieuNhap.objects.filter(trang_thai="NHAP", chi_tiet__bien_the_id=bien_the_id).exists():
            raise LoiNghiepVu("Còn phiếu nhập của SKU chưa xác nhận; hoàn tất phiếu trước khi chụp tồn (UC18 A2)")
        ton = TonKho.objects.get(bien_the_id=bien_the_id)
        if not LuotDem.bat_dau(phieu_id, bien_the_id, ton.ton_thuc_te):
            raise LoiNghiepVu("SKU đang có một lượt đếm khác chưa chốt")
        return ton.ton_thuc_te

    @transaction.atomic
    def chot_dem(self, phieu_id, bien_the_id, ton_thuc_dem, nhan_vien_id):
        """Chốt tồn đếm, cho SKU hoạt động lại. Lượt gián đoạn hoặc có di chuyển ngoài quy trình thì hủy kết quả lượt đó, chụp và đếm lại."""
        yeu_cau_vai_tro(nhan_vien_id, "KHO")
        luot = LuotDem.luot(bien_the_id)
        if not luot or luot[0] != phieu_id:
            raise LoiNghiepVu("Lượt đếm không còn mở (bị gián đoạn); chụp tồn và đếm lại")
        if ton_thuc_dem < 0:
            raise LoiNghiepVu("Tồn đếm không được âm")
        ton = TonKho.objects.get(bien_the_id=bien_the_id)
        if ton.ton_thuc_te != luot[1]:
            LuotDem.ket_thuc(bien_the_id)
            raise LoiNghiepVu("Có di chuyển ngoài quy trình trong lượt đếm; hủy kết quả lượt này, chụp tồn và đếm lại")
        ct, _ = ChiTietKiemKe.objects.update_or_create(phieu_kiem_ke_id=phieu_id, bien_the_id=bien_the_id, defaults={"ton_so_sach": luot[1], "ton_thuc_dem": ton_thuc_dem})
        LuotDem.ket_thuc(bien_the_id)
        return ct

    @transaction.atomic
    def gui_duyet(self, phieu_id, nhan_vien_id):
        yeu_cau_vai_tro(nhan_vien_id, "KHO")
        p = PhieuKiemKe.objects.get(pk=phieu_id)
        if p.trang_thai != "NHAP":
            raise LoiNghiepVu("Chỉ gửi duyệt phiếu ở trạng thái Nháp")
        da_chot = set(p.chi_tiet.values_list("bien_the_id", flat=True))
        if not da_chot or LuotDem._pham_vi.get(phieu_id, set()) - da_chot:
            raise LoiNghiepVu("Còn SKU trong phạm vi chưa chốt số đếm")
        if any(LuotDem.luot(i) for i in da_chot):
            raise LoiNghiepVu("Còn SKU đang trong lượt đếm")
        p.trang_thai = "CHO_DUYET"
        p.save()
        return p

    @transaction.atomic
    def duyet_kiem_ke(self, phieu_id, ke_toan_id):
        """Kế toán duyệt: vai trò KE_TOAN, khác người lập; cập nhật có điều kiện CHO_DUYET (A4); cộng chênh lệch vào tồn hiện tại, không ghi đè;
        phiếu nhập điều chỉnh tăng, phiếu xuất điều chỉnh giảm, ChiPhi HAO_HUT; giải phóng phân bổ đơn bị ảnh hưởng khi tồn giảm dưới tồn đã giữ (A3);
        tồn thực tế sẽ âm thì chặn và hoàn tác (A4)."""
        ke_toan = yeu_cau_vai_tro(ke_toan_id, "KE_TOAN")
        truoc = PhieuKiemKe.objects.get(pk=phieu_id)
        if truoc.nguoi_lap_id == ke_toan.pk:
            raise LoiNghiepVu("Người duyệt phải khác người lập phiếu (BR11)")
        if PhieuKiemKe.objects.filter(pk=phieu_id, trang_thai="CHO_DUYET").update(trang_thai="DA_DUYET", nguoi_duyet=ke_toan) == 0:
            raise LoiNghiepVu("Phiếu đã được duyệt hoặc từ chối trước đó; không điều chỉnh tồn lần hai (UC18 A4)")
        p = PhieuKiemKe.objects.get(pk=phieu_id)
        dong = list(p.chi_tiet.select_related("bien_the").order_by("bien_the_id"))
        ton = _khoa_ton([c.bien_the_id for c in dong])
        pn = px = None
        for c in dong:
            chenh, t = c.chenh_lech, ton[c.bien_the_id]
            if chenh > 0:  # thừa: giá vốn = giá vốn bình quân hiện tại (BR10)
                if t.gia_von_binh_quan <= 0:
                    raise LoiNghiepVu(f"SKU {c.bien_the.sku} chưa có giá vốn bình quân để lập phiếu điều chỉnh tăng")
                pn = pn or PhieuNhap.objects.create(ma_phieu=ma_moi("PN"), loai="DIEU_CHINH_TANG", nhan_vien=ke_toan)
                ChiTietPhieuNhap.objects.create(phieu_nhap=pn, bien_the=c.bien_the, so_luong=chenh, gia_von_don_vi=t.gia_von_binh_quan, gia_von_binh_quan_sau=t.nhap(chenh, t.gia_von_binh_quan))
            elif chenh < 0:  # thiếu
                thieu = -chenh
                ton_moi = t.ton_thuc_te - thieu
                if ton_moi < 0:
                    raise LoiNghiepVu(f"SKU {c.bien_the.sku}: điều chỉnh giảm làm tồn thực tế âm (đã xuất sau thời điểm đếm); trả phiếu về để đếm lại (UC18 A4)")
                if ton_moi < t.ton_da_giu:
                    self._giai_phong_phan_bo(t, ton_moi, ton, ke_toan)
                px = px or PhieuXuat.objects.create(ma_phieu=ma_moi("PX"), loai="DIEU_CHINH_GIAM", nhan_vien=ke_toan)
                px.them_dong(c.bien_the, thieu, t.giam_ton_thuc_te(thieu))
        _luu(ton)
        if pn:
            pn.xac_nhan()
        if px:
            px.xac_nhan()
            if px.tong_gia_von > 0 and not ChiPhi.objects.filter(phieu_kiem_ke=p, loai_chi_phi="HAO_HUT").exists():
                ChiPhi.objects.create(loai_chi_phi="HAO_HUT", so_tien=px.tong_gia_von, ngay_phat_sinh=px.ngay_xac_nhan.date(), phieu_kiem_ke=p, nhan_vien=ke_toan, mo_ta=f"Hao hụt kiểm kê {p.ma_phieu}")
        LuotDem._pham_vi.pop(phieu_id, None)
        return p

    @staticmethod
    def _giai_phong_phan_bo(t, ton_moi, ton, nguoi):
        """UC18 A3: giải phóng DANG_GIU của các đơn bị ảnh hưởng (đơn giữ gần nhất trước) tới khi tồn đã giữ không vượt tồn thực tế mới; đơn sang ngoại lệ."""
        for g in GiuHang.objects.select_for_update().filter(bien_the=t.bien_the, trang_thai="DANG_GIU").order_by("-id"):
            if t.ton_da_giu <= ton_moi:
                break
            if g.don_hang_id is None:  # giữ cho yêu cầu đổi: chỉ giải phóng bản ghi này
                g.giai_phong()
                t.giai_phong(g.so_luong)
                continue
            don = DonHang.objects.select_for_update().get(pk=g.don_hang_id)
            for cua in GiuHang.objects.select_for_update().filter(don_hang=don, trang_thai="DANG_GIU").order_by("bien_the_id"):  # BR09: giải phóng cả đơn
                if cua.bien_the_id not in ton:
                    ton.update(_khoa_ton([cua.bien_the_id]))
                cua.giai_phong()
                ton[cua.bien_the_id].giai_phong(cua.so_luong)
            if don.trang_thai != "CHO_XU_LY_NGOAI_LE":
                da_thu_du = don.hinh_thuc_tt == "TRA_TRUOC" and don.trang_thai_tt == "DA_THU_DU"
                don.chuyen_ngoai_le_do_kiem_ke("DA_TT_THIEU_HANG" if da_thu_du else "THIEU_HANG_KHI_XUAT", "Kiểm kê điều chỉnh giảm làm thiếu hàng đã giữ (UC18 A3)", nguoi)
        if t.ton_da_giu > ton_moi:
            raise LoiNghiepVu("Không giải phóng đủ phân bổ để tồn đã giữ không vượt tồn thực tế sau điều chỉnh")

    @transaction.atomic
    def tu_choi_kiem_ke(self, phieu_id, ke_toan_id, ly_do):
        """A1: lý do ghi nhật ký vì 31 bảng không có cột lý do từ chối."""
        ke_toan = yeu_cau_vai_tro(ke_toan_id, "KE_TOAN")
        truoc = PhieuKiemKe.objects.get(pk=phieu_id)
        if truoc.nguoi_lap_id == ke_toan.pk:
            raise LoiNghiepVu("Người xử lý phải khác người lập phiếu")
        if not (ly_do or "").strip():
            raise LoiNghiepVu("Phải nhập lý do từ chối")
        if PhieuKiemKe.objects.filter(pk=phieu_id, trang_thai="CHO_DUYET").update(trang_thai="TU_CHOI", nguoi_duyet=ke_toan) == 0:
            raise LoiNghiepVu("Phiếu đã được duyệt hoặc từ chối trước đó")
        LuotDem._pham_vi.pop(phieu_id, None)
        return PhieuKiemKe.objects.get(pk=phieu_id)

    # ============================ UC29 – Tra cứu tồn kho ============================
    def tra_cuu_ton(self, tu_khoa, nhan_vien_id):
        """Tìm theo SKU, tên hoặc mã sản phẩm; chỉ NV kho thấy giá vốn bình quân."""
        nv = yeu_cau_vai_tro(nhan_vien_id, "KHO", "BAN_HANG")
        tu = (tu_khoa or "").strip()
        bt = BienThe.objects.select_related("san_pham").filter(Q(sku__icontains=tu) | Q(san_pham__ten_san_pham__icontains=tu) | Q(san_pham__ma_san_pham__icontains=tu)).order_by("sku")
        dong = [self._dong_ton(b, nv.vai_tro == "KHO") for b in bt]
        return {"dong": dong, "khong_tim_thay": not dong, "goi_y": "Không tìm thấy SKU; thử tìm theo tên sản phẩm (UC29 A1)" if not dong else None}

    def chi_tiet_ton(self, sku, nhan_vien_id):
        """Đơn đang giữ hàng, hạn giữ, và các phiếu nhập, xuất gần nhất của SKU."""
        nv = yeu_cau_vai_tro(nhan_vien_id, "KHO", "BAN_HANG")
        bt = BienThe.objects.select_related("san_pham").filter(sku=sku).first()
        if bt is None:
            raise LoiNghiepVu(f"Không tìm thấy SKU {sku}")
        giu = GiuHang.objects.filter(bien_the=bt, trang_thai="DANG_GIU", don_hang__isnull=False).select_related("don_hang").order_by("-id")
        return {"ton": self._dong_ton(bt, nv.vai_tro == "KHO"),
                "don_dang_giu": [{"ma_don": g.don_hang.ma_don, "so_luong": g.so_luong, "het_han_luc": g.het_han_luc} for g in giu],
                "phieu_nhap_gan_nhat": list(PhieuNhap.objects.filter(trang_thai="DA_XAC_NHAN", chi_tiet__bien_the=bt).order_by("-ngay_xac_nhan").values_list("ma_phieu", flat=True)[:5]),
                "phieu_xuat_gan_nhat": list(PhieuXuat.objects.filter(trang_thai="DA_XAC_NHAN", chi_tiet__bien_the=bt).order_by("-ngay_xac_nhan").values_list("ma_phieu", flat=True)[:5])}

    @staticmethod
    def _dong_ton(bt, thay_gia_von):
        t = TonKho.objects.filter(bien_the=bt).first()
        thuc, giu = (t.ton_thuc_te, t.ton_da_giu) if t else (0, 0)
        return {"bien_the_id": bt.pk, "sku": bt.sku, "ten_san_pham": bt.san_pham.ten_san_pham, "mau_sac": bt.mau_sac, "kich_thuoc": bt.kich_thuoc,
                "ton_thuc_te": thuc, "ton_da_giu": giu, "ton_kha_dung": thuc - giu, "gia_von_binh_quan": t.gia_von_binh_quan if t and thay_gia_von else None}
