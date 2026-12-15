"""Bản giả lập CongThanhToanAdapter (docs/06 mục 6.2). Không phải chức năng hệ thống, không thuộc 29 UC.

Phía "cổng" ghi nhớ các yêu cầu thanh toán (maGD -> soTien) trong cache riêng `gia_lap` (file, dùng chung
giữa tiến trình web và lệnh tac_vu_dinh_ky). Nút "Không gửi kết quả" đánh dấu khách đã trả nhưng kết quả không
được gửi về; tác vụ đối soát hỏi lại (hoiKetQua) sẽ nhận kết quả có chữ ký. Không ghi gì vào CSDL nghiệp vụ.
"""
from urllib.parse import urlencode

from django.core.cache import caches

from tich_hop.cong_thanh_toan import CongThanhToanAdapter

THOI_HAN = 7 * 24 * 3600
KHOA_CHE_DO_HOAN = 'cong_thanh_toan:che_do_hoan'
KHOA_DS_HOAN = 'cong_thanh_toan:ds_hoan'
# Ba kết quả hoàn tiền của trang giả lập (docs/06 mục 6.2): thành công, từ chối (A2), không phản hồi (A3, TC15).
CHE_DO_HOAN = (('THANH_CONG', 'Hoàn thành công'), ('TU_CHOI', 'Cổng từ chối hoàn'),
               ('KHONG_PHAN_HOI', 'Không phản hồi'))


def _khoa(maGD):
    return f'cong_thanh_toan:{maGD}'


class CongThanhToanGiaLap(CongThanhToanAdapter):
    @staticmethod
    def _kho():
        return caches['gia_lap']

    def yeuCauThanhToan(self, maGD, soTien):
        # Hình 3.12 tt9–10: cổng ghi nhận yêu cầu, trả URL trang thanh toán (docs/06 mục 6.2).
        so_tien = self.chuoiSoTien(soTien)
        self._kho().set(_khoa(maGD), {'so_tien': so_tien, 'da_tra': False}, THOI_HAN)
        return '/gia-lap/cong-thanh-toan?' + urlencode({'maGD': maGD, 'soTien': so_tien})

    @classmethod
    def layYeuCau(cls, maGD):
        return cls._kho().get(_khoa(maGD))

    @classmethod
    def danhDauDaTraKhongGuiKetQua(cls, maGD):
        # Nút "Không gửi kết quả" (UC08 A2): khách đã trả trên cổng, kết quả không về hệ thống.
        yeu_cau = cls.layYeuCau(maGD)
        if yeu_cau is None:
            return False
        cls._kho().set(_khoa(maGD), {**yeu_cau, 'da_tra': True}, THOI_HAN)
        return True

    def hoiKetQua(self, maThamChieu):
        yeu_cau = self.layYeuCau(maThamChieu)
        if yeu_cau is None:
            return None  # Cổng không biết giao dịch: giữ Chờ xác minh.
        ket_qua = 'THANH_CONG' if yeu_cau['da_tra'] else 'THAT_BAI'  # Hình 3.15: đã trả / chưa trả.
        return {'so_tien': yeu_cau['so_tien'], 'ket_qua': ket_qua,
                'chu_ky': self.kyDuLieu(maThamChieu, yeu_cau['so_tien'], ket_qua)}

    # ------------------------------------------------------------------ Hoàn tiền (UC21 b3)
    @classmethod
    def cheDoHoan(cls):
        return cls._kho().get(KHOA_CHE_DO_HOAN, 'THANH_CONG')

    @classmethod
    def datCheDoHoan(cls, cheDo):
        if cheDo not in dict(CHE_DO_HOAN):
            return False
        cls._kho().set(KHOA_CHE_DO_HOAN, cheDo, THOI_HAN)
        return True

    @classmethod
    def dsHoanChoXacMinh(cls):
        # Các yêu cầu hoàn "không phản hồi": cổng còn giữ, chưa biết đã hoàn hay chưa.
        return [(ma, cls.layYeuCau(ma)) for ma in cls._kho().get(KHOA_DS_HOAN, []) if cls.layYeuCau(ma)]

    @classmethod
    def danhDauDaHoan(cls, maGD):
        # Nút "Cổng đã hoàn": phía cổng thực ra đã chuyển tiền; đối soát (hoiKetQua) sẽ trả THANH_CONG.
        yeu_cau = cls.layYeuCau(maGD)
        if yeu_cau is None or yeu_cau.get('loai') != 'HOAN':
            return False
        cls._kho().set(_khoa(maGD), {**yeu_cau, 'da_tra': True}, THOI_HAN)
        return True

    def yeuCauHoanTien(self, maGD, maGDGoc, soTien):
        so_tien = self.chuoiSoTien(soTien)
        che_do = self.cheDoHoan()
        if che_do == 'KHONG_PHAN_HOI':
            # A3: cổng nhận yêu cầu nhưng hệ thống không nhận được kết quả; trạng thái thật mặc định "chưa hoàn".
            self._kho().set(_khoa(maGD), {'so_tien': so_tien, 'da_tra': False, 'loai': 'HOAN', 'goc': maGDGoc},
                            THOI_HAN)
            ds = self._kho().get(KHOA_DS_HOAN, [])
            self._kho().set(KHOA_DS_HOAN, (ds + [maGD])[-50:], THOI_HAN)
            return None
        ket_qua = 'THANH_CONG' if che_do == 'THANH_CONG' else 'THAT_BAI'
        self._kho().set(_khoa(maGD), {'so_tien': so_tien, 'da_tra': ket_qua == 'THANH_CONG', 'loai': 'HOAN',
                                      'goc': maGDGoc}, THOI_HAN)
        return {'so_tien': so_tien, 'ket_qua': ket_qua, 'chu_ky': self.kyDuLieu(maGD, so_tien, ket_qua)}
