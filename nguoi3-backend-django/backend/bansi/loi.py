class LoiNghiepVu(Exception):
    """Vi phạm quy tắc nghiệp vụ hoặc điều kiện của Use Case. Ném trong transaction.atomic thì hoàn tác giao dịch."""


class KhongCoQuyen(LoiNghiepVu):
    """Sai vai trò hoặc không phải chủ sở hữu; kiểm ở tầng điều khiển, không dựa vào nút ẩn (Bảng 4.37)."""


class SkuDangKiemKe(LoiNghiepVu):
    """SKU đang trong lượt đếm kiểm kê: tạm dừng nhập, xuất của SKU đó (BR11, UC18)."""

    def __init__(self, sku):
        super().__init__(f"SKU {sku} đang trong lượt đếm kiểm kê. Yêu cầu nhập, xuất phải chờ đến khi chốt số đếm (BR11).")
