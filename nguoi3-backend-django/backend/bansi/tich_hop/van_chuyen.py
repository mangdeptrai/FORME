"""Cổng giao tiếp duy nhất với đơn vị vận chuyển (Hình 3.10)."""
import itertools


class VanChuyenKhongPhanHoi(Exception):
    """Đơn vị vận chuyển không phản hồi hoặc từ chối tạo vận đơn (UC13 A1)."""


class VanChuyenGiaLap:
    ten_don_vi = "GIAO-HANG-GIA-LAP"

    def __init__(self):
        self.dat_lai()

    def dat_lai(self):
        self._dem, self.khong_phan_hoi = itertools.count(1001), False

    def gui_yeu_cau(self, dia_chi, nguoi_nhan, sdt, so_kien):
        """UC13 thông điệp 3–6: trả mã vận đơn."""
        if self.khong_phan_hoi:
            raise VanChuyenKhongPhanHoi("Đơn vị vận chuyển không phản hồi")
        if so_kien <= 0:
            raise ValueError("Số kiện phải lớn hơn 0")
        return f"VC-{next(self._dem)}"


van_chuyen = VanChuyenGiaLap()
