"""Cổng giao tiếp duy nhất với cổng thanh toán (Hình 3.13). Bản chạy thật chỉ thay lớp này, không đổi nghiệp vụ (docs/06 mục 6.2)."""
from django.conf import settings


class CongThanhToanGiaLap:
    THANH_CONG, THAT_BAI, CHUA_CO = "THANH_CONG", "THAT_BAI", "CHUA_CO_KET_QUA"
    HOAN_OK, HOAN_TU_CHOI, HOAN_KHONG_PHAN_HOI = "THANH_CONG", "TU_CHOI", "KHONG_PHAN_HOI"

    def __init__(self):
        self.dat_lai()

    def dat_lai(self):
        self.ket_qua, self.doi_soat_hoan = {}, {}
        self.hoan_mac_dinh = self.HOAN_OK

    def tao_yeu_cau(self, ma, so_tien):
        """UC08 thông điệp 8–11: trả url trang thanh toán của cổng."""
        self.ket_qua[ma] = self.CHUA_CO
        return f"{settings.BANSI_URL_CONG}?ma={ma}&soTien={int(so_tien)}"

    def truy_van_ket_qua(self, ma):
        """UC08 thông điệp 39–41 và đối soát: hỏi cổng kết quả của một mã giao dịch."""
        return self.ket_qua.get(ma, self.CHUA_CO)

    def yeu_cau_hoan_tien(self, ma_goc, ma_hoan, so_tien):
        """UC21 bước 6: THANH_CONG, TU_CHOI (A2) hoặc KHONG_PHAN_HOI (A3)."""
        return self.hoan_mac_dinh

    def truy_van_hoan(self, ma_hoan):
        """UC21 A3: đối soát giao dịch hoàn đang chờ; chỉ khi cổng xác nhận chưa hoàn (TU_CHOI) mới cho thử lại."""
        return self.doi_soat_hoan.get(ma_hoan, self.HOAN_KHONG_PHAN_HOI)


cong = CongThanhToanGiaLap()
