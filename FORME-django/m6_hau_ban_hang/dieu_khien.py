"""M6 Hậu bán hàng – HauBanHangCtrl (RPN3 mục 3.1: FormYeuCauHuyTra/UC10, FormXetDuyetYeuCau/UC14).

Lát 5.1: yêu cầu hủy trước xuất (UC10, UC14 b3, b7; Hình 3.19). Lát 5.2: hủy sau xuất chưa bàn giao (UC14 b4).
Trả, đổi (UC14 b5, b6) ở lát 5.3, 5.4.
"""
import logging
from decimal import ROUND_HALF_UP, Decimal

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from apigateway.quyen import vai_tro_cua
from .models import DeNghiHoanTien, YeuCauHuyTra

log = logging.getLogger('forme')

# UC10 b1, BR15: đơn chưa bàn giao vận chuyển (chưa xuất: bốn trạng thái đầu; đã xuất chưa bàn giao: DA_XUAT).
TRANG_THAI_CHUA_XUAT = ('CHO_THANH_TOAN', 'SAN_SANG_XUAT', 'DANG_CHUAN_BI', 'CHO_XU_LY_NGOAI_LE')


class LoiHauBanHang(Exception):
    """UC10 A1, UC14 A1: lỗi nghiệp vụ; ném ra ngoài atomic để hoàn tác (docs/05 mục 5.3)."""


class HauBanHangCtrl:
    def __init__(self, nguoi_dung):
        self.nguoi_dung = nguoi_dung

    # ------------------------------------------------------------------ quyền
    def _khach(self):
        from m1_tai_khoan.models import KhachHang
        if vai_tro_cua(self.nguoi_dung) != 'KHACH_HANG':
            raise PermissionDenied  # UC10 tác nhân chính: Khách hàng.
        return KhachHang.objects.get(pk=self.nguoi_dung.pk)

    def _nvBanHang(self):
        from m1_tai_khoan.models import NhanVien
        if vai_tro_cua(self.nguoi_dung) != 'BAN_HANG':
            raise PermissionDenied  # UC14 tác nhân chính: NV bán hàng.
        return NhanVien.objects.get(pk=self.nguoi_dung.pk)

    # ------------------------------------------------------------------ điều kiện dùng chung
    @staticmethod
    def chuaBanGiao(order):
        # UC10 b1, BR15, BR12: hủy chỉ khi đơn chưa bàn giao vận chuyển (vận đơn chính chưa có ngày bàn giao).
        from m4_kho_giao_hang.models import VanDon
        if order.trang_thai not in TRANG_THAI_CHUA_XUAT + ('DA_XUAT',):
            return False
        van_don = VanDon.objects.filter(don_hang=order).first()
        return van_don is None or van_don.ngay_ban_giao is None

    @staticmethod
    def _maYeuCau():
        # Bảng 5.x yeu_cau_huy_tra.ma_yeu_cau VARCHAR(20) UNIQUE: YC-yymm-NNNN, cùng cách cấp mã đơn (UC07 b8).
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_advisory_xact_lock(%s)', [230010])
        tien_to = 'YC-' + timezone.localtime().strftime('%y%m') + '-'
        so = [int(ma[len(tien_to):]) for ma in YeuCauHuyTra.objects.filter(ma_yeu_cau__startswith=tien_to)
              .values_list('ma_yeu_cau', flat=True) if ma[len(tien_to):].isdigit()]
        return tien_to + f'{max(so, default=0) + 1:04d}'

    # ------------------------------------------------------------------ UC10 (khách)
    def _donCuaKhach(self, maDon, khoa=False):
        from m3_ban_hang.models import DonHang
        khach = self._khach()
        qs = DonHang.objects.select_for_update() if khoa else DonHang.objects
        order = qs.get(ma_don=maDon)
        if order.khach_hang_id != khach.pk:
            log.info('UC10 truy_cap_bi_tu_choi nguoi_dung_id=%s ma_don=%s', khach.pk, maDon)
            raise PermissionDenied  # UC10 tiên quyết: đơn của chính khách (như UC09 A1).
        return order

    def moFormYeuCau(self, maDon):
        # UC10 b1: chỉ hiện loại hợp lệ theo trạng thái đơn: Hủy khi chưa bàn giao; Trả, Đổi khi Hoàn thành và còn
        # trong 7 ngày kể từ giao thành công. Đổi: dòng chưa từng đổi (BR16 mỗi dòng chỉ đổi một lần), kèm các biến thể
        # mới cùng sản phẩm được chọn (UC10 b3).
        order = self._donCuaKhach(maDon)
        con_han = self.conHanTraDoi(order)
        cac_dong = self.dongDuocTra(order) if con_han else []
        return {'don': order, 'cho_huy': self.chuaBanGiao(order), 'cho_tra': con_han, 'cho_doi': con_han,
                'cac_dong_tra': cac_dong,
                'cac_dong_doi': [{**r, 'cac_bien_the_doi': self.bienTheDoiDuoc(r['dong'])} for r in cac_dong
                                 if not r['da_doi']],
                'yeu_cau_huy': YeuCauHuyTra.objects.filter(don_hang=order, loai='HUY').exclude(
                    trang_thai='TU_CHOI').first()}

    # ------------------------------------------------------------------ lát 5.3: trả hàng (UC10 b3–4, BR16)
    TRANG_THAI_DANG_XU_LY = ('CHO_DUYET', 'DA_DUYET', 'CHO_NHAN_HANG', 'DA_KIEM_HANG')  # Chưa chốt (Hình 3.19).

    @staticmethod
    def conHanTraDoi(order, thoiDiem=None):
        # UC10 b1, BR16: đơn Hoàn thành và thời điểm gửi trong 7 ngày kể từ ngày giao thành công.
        from datetime import timedelta
        now = thoiDiem or timezone.now()
        giao = order.ngay_giao_thanh_cong
        return order.trang_thai == 'HOAN_THANH' and giao is not None and giao <= now <= giao + timedelta(days=7)

    @classmethod
    def dongDuocTra(cls, order):
        # UC10 b4: mỗi dòng đơn: số đã xử lý trả/đổi trước đó (lượng chấp nhận của yêu cầu đã chốt), số còn được yêu cầu,
        # và yêu cầu khác đang xử lý cùng dòng (nếu có). Dẫn xuất, không lưu cột.
        from m3_ban_hang.models import ChiTietDonHang
        from .models import ChiTietYeuCau
        ket_qua = []
        for dong in ChiTietDonHang.objects.filter(don_hang=order).select_related('bien_the__san_pham').order_by('pk'):
            cac = ChiTietYeuCau.objects.filter(chi_tiet_don_hang=dong).exclude(
                yeu_cau_huy_tra__trang_thai='TU_CHOI').select_related('yeu_cau_huy_tra')
            dang = next((c.yeu_cau_huy_tra for c in cac if c.yeu_cau_huy_tra.trang_thai in cls.TRANG_THAI_DANG_XU_LY),
                        None)
            da_xu_ly = sum(c.soLuongChapNhan() for c in cac
                           if c.yeu_cau_huy_tra.trang_thai not in cls.TRANG_THAI_DANG_XU_LY)
            # BR16 "mỗi dòng chỉ được đổi một lần" (người soát chốt 5.4 câu 4): dòng đã có yêu cầu Đổi không bị Từ chối.
            da_doi = any(c.yeu_cau_huy_tra.loai == 'DOI' for c in cac)
            ket_qua.append({'dong': dong, 'da_xu_ly': da_xu_ly, 'con_duoc': dong.so_luong - da_xu_ly,
                            'dang_xu_ly': dang, 'da_doi': da_doi})
        return ket_qua

    @staticmethod
    def bienTheDoiDuoc(dong):
        # UC10 b3, BR16: biến thể mới cùng sản phẩm (cùng đơn giá theo bảng giá của sản phẩm), khác biến thể đã mua,
        # đang bán.
        from m2_san_pham_gia_si.models import BienThe
        return list(BienThe.objects.filter(san_pham_id=dong.bien_the.san_pham_id, trang_thai='DANG_BAN')
                    .exclude(pk=dong.bien_the_id).order_by('pk'))

    @staticmethod
    def _kiemAnhBangChung(cacAnh):
        # UC10 b3: ảnh bằng chứng JPEG, PNG, WebP; kiểm như ảnh sản phẩm (lát 1.3), mỗi ảnh tối đa 5 MiB.
        from m2_san_pham_gia_si.dieu_khien import LoiDuLieuSanPham, SanPhamGiaSiCtrl
        if not cacAnh:
            raise LoiHauBanHang('Chọn ít nhất một ảnh bằng chứng.')
        ket_qua = []
        for anh in cacAnh:
            try:
                ket_qua.append(SanPhamGiaSiCtrl._kiemAnh(anh))
            except LoiDuLieuSanPham as exc:
                raise LoiHauBanHang(' '.join(exc.loi.get('anh', ['Ảnh không hợp lệ. Chỉ nhận ảnh JPEG, PNG hoặc '
                                                                 'WebP.']))) from None
        return ket_qua

    def _guiYeuCauTra(self, maDon, lyDo, cacDong, cacAnh, loai='TRA', cacDoi=None):
        # UC10 b3–5 với Trả, Đổi: chọn dòng, số lượng, lý do, ảnh bằng chứng (Đổi: thêm biến thể mới cùng sản phẩm);
        # kiểm thời hạn, số lượng, dòng đang xử lý; Đổi: mỗi dòng chỉ đổi một lần (BR16).
        import shutil
        import uuid
        from django.conf import settings
        from .models import ChiTietYeuCau
        self._khach()  # UC10 tác nhân chính: Khách hàng (kiểm trước dữ liệu nhập).
        chu = 'trả' if loai == 'TRA' else 'đổi'
        ly_do = (lyDo or '').strip()
        chon = {int(k): int(v) for k, v in (cacDong or {}).items() if v}
        doi = {int(k): int(v) for k, v in (cacDoi or {}).items() if v} if loai == 'DOI' else {}
        if not ly_do:
            raise LoiHauBanHang(f'Nhập lý do {chu} hàng.')
        if not chon:
            raise LoiHauBanHang(f'Chọn ít nhất một dòng và số lượng {chu}.')
        if loai == 'DOI' and any(k not in doi for k in chon):
            raise LoiHauBanHang('Chọn biến thể mới cho từng dòng đổi (UC10 b3).')
        anh = self._kiemAnhBangChung(cacAnh)
        thu_muc = None
        try:
            with transaction.atomic():
                order = self._donCuaKhach(maDon, khoa=True)  # Khóa đơn: hai lần gửi đồng thời không tạo hai yêu cầu.
                now = timezone.now()
                cac_dong = {r['dong'].pk: r for r in self.dongDuocTra(order)}
                # UC10 A2: gửi lặp -> yêu cầu cùng loại đang xử lý có đúng các dòng, số lượng (Đổi: và biến thể mới)
                # này thì trả mã cũ.
                for yc_cu in YeuCauHuyTra.objects.filter(don_hang=order, loai=loai,
                                                         trang_thai__in=self.TRANG_THAI_DANG_XU_LY):
                    cu = list(yc_cu.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.all())
                    if ({c.chi_tiet_don_hang_id: c.so_luong_yeu_cau for c in cu} == chon
                            and (loai == 'TRA' or {c.chi_tiet_don_hang_id: c.bien_the_doi_id for c in cu} == doi)):
                        return yc_cu, True
                if not self.conHanTraDoi(order, now):
                    # UC10 A1, BR16: chưa giao thành công hoặc quá 7 ngày.
                    raise LoiHauBanHang('Đơn chưa giao thành công hoặc đã quá 7 ngày kể từ ngày giao thành công (BR16).')
                for dong_id, so in chon.items():
                    r = cac_dong.get(dong_id)
                    if r is None:
                        raise LoiHauBanHang('Dòng hàng không thuộc đơn.')
                    if r['dang_xu_ly'] is not None:
                        raise LoiHauBanHang(f"Dòng {r['dong'].bien_the.sku} đang có yêu cầu "
                                            f"{r['dang_xu_ly'].ma_yeu_cau} chưa xử lý xong.")
                    if loai == 'DOI' and r['da_doi']:
                        raise LoiHauBanHang(f"Dòng {r['dong'].bien_the.sku} đã được đổi; mỗi dòng chỉ được đổi một lần "
                                            f"(BR16).")
                    if loai == 'DOI' and doi[dong_id] not in {b.pk for b in self.bienTheDoiDuoc(r['dong'])}:
                        raise LoiHauBanHang(f"Biến thể mới của dòng {r['dong'].bien_the.sku} phải là biến thể khác của "
                                            f"cùng sản phẩm (BR16).")
                    if so <= 0 or so > r['con_duoc']:
                        raise LoiHauBanHang(f"Số lượng {chu} dòng {r['dong'].bien_the.sku} phải lớn hơn 0 và không vượt "
                                            f"{r['con_duoc']} (đã mua trừ đã trả, đổi).")
                ma = self._maYeuCau()
                thu_muc = settings.THU_MUC_ANH_BANG_CHUNG / ma
                thu_muc.mkdir(parents=True, exist_ok=False)
                for du_lieu, duoi in anh:
                    (thu_muc / f'{uuid.uuid4().hex}{duoi}').write_bytes(du_lieu)
                yc = YeuCauHuyTra.objects.create(ma_yeu_cau=ma, don_hang=order, loai=loai, ly_do=ly_do[:255],
                                                 trang_thai='CHO_DUYET',
                                                 duong_dan_anh_bang_chung=f'{settings.THU_MUC_ANH_BANG_CHUNG.name}/{ma}')
                for dong_id, so in sorted(chon.items()):
                    ChiTietYeuCau.objects.create(yeu_cau_huy_tra=yc, chi_tiet_don_hang_id=dong_id, so_luong_yeu_cau=so,
                                                 bien_the_doi_id=doi.get(dong_id))
                ma_don = order.ma_don
                transaction.on_commit(lambda: log.info('UC10 gui_yeu_cau ma_yeu_cau=%s ma_don=%s loai=%s '
                                                       'thong_bao_nv_ban_hang', ma, ma_don, loai))
        except BaseException:
            if thu_muc is not None:
                shutil.rmtree(thu_muc, ignore_errors=True)
            raise
        return yc, False

    def guiYeuCau(self, maDon, loai, lyDo, cacDong=None, cacAnh=(), cacDoi=None):
        # UC10 b2–5: lưu YeuCauHuyTra Chờ duyệt, báo NV bán hàng (log, Q4), trả mã yêu cầu. Trả (yêu cầu, lặp).
        ly_do = (lyDo or '').strip()
        if loai in ('TRA', 'DOI'):
            return self._guiYeuCauTra(maDon, lyDo, cacDong, cacAnh, loai, cacDoi)
        if loai != 'HUY':
            raise LoiHauBanHang('Loại yêu cầu không hợp lệ với trạng thái đơn.')
        if not ly_do:
            raise LoiHauBanHang('Nhập lý do hủy.')  # UC10 b3: với Hủy, khách nhập lý do.
        with transaction.atomic():
            order = self._donCuaKhach(maDon, khoa=True)  # Khóa đơn: hai lần gửi đồng thời không tạo hai yêu cầu.
            # UC10 A2: gửi lặp -> trả mã yêu cầu hủy đã có (chưa bị từ chối), không tạo thêm.
            cu = YeuCauHuyTra.objects.filter(don_hang=order, loai='HUY').exclude(trang_thai='TU_CHOI').first()
            if cu is not None:
                return cu, True
            if not self.chuaBanGiao(order):
                # UC10 A1, BR15: đơn đã bàn giao vận chuyển, đã hủy hoặc đã hoàn thành -> không tạo yêu cầu.
                raise LoiHauBanHang('Đơn đã bàn giao vận chuyển hoặc không còn được hủy (BR15).')
            yc = YeuCauHuyTra.objects.create(ma_yeu_cau=self._maYeuCau(), don_hang=order, loai='HUY',
                                             ly_do=ly_do[:255], trang_thai='CHO_DUYET')
            ma, ma_don = yc.ma_yeu_cau, order.ma_don
            transaction.on_commit(lambda: log.info('UC10 gui_yeu_cau ma_yeu_cau=%s ma_don=%s loai=HUY '
                                                   'thong_bao_nv_ban_hang', ma, ma_don))
        return yc, False

    # ------------------------------------------------------------------ UC14 (NV bán hàng)
    def layDanhSachYeuCau(self):
        # UC14 kích hoạt: NV mở danh sách; Chờ duyệt trước, rồi yêu cầu đang xử lý, cuối cùng đã kết thúc.
        self._nvBanHang()
        thu_tu = {'CHO_DUYET': 0, 'CHO_HOAN_TIEN': 1, 'CHO_NHAN_HANG': 1, 'DA_DUYET': 1, 'DA_KIEM_HANG': 1,
                  'DANG_GIAO_DOI': 1, 'HOAN_TAT': 2, 'TU_CHOI': 2}
        cac = list(YeuCauHuyTra.objects.select_related('don_hang__khach_hang', 'nguoi_xu_ly'))
        # Chờ duyệt: gửi trước xử lý trước; nhóm còn lại: mới nhất trước.
        cac.sort(key=lambda y: (thu_tu[y.trang_thai], (1 if thu_tu[y.trang_thai] == 0 else -1)
                                * y.created_at.timestamp(), y.pk))
        # Nút "Lập đề nghị hoàn" chỉ khi còn nghĩa vụ chưa được đề nghị (đề nghị tự lập khi chốt bị Từ chối, Hình
        # 3.19 vòng tự lặp ở Chờ hoàn tiền).
        con_de_nghi = {y.pk for y in cac if y.trang_thai == 'CHO_HOAN_TIEN' and self.conDuocDeNghi(y) > 0}
        # UC14 b6 (người soát chốt 5.4-chay-test câu 1): yêu cầu Đang giao hàng đổi chưa có vận đơn đổi -> nhãn "Chưa lập
        # vận đơn đổi" để NV không bỏ sót.
        from m4_kho_giao_hang.models import VanDon
        co_van_don = set(VanDon.objects.filter(yeu_cau_huy_tra__isnull=False).values_list('yeu_cau_huy_tra_id', flat=True))
        chua_van_don_doi = {y.pk for y in cac if y.trang_thai == 'DANG_GIAO_DOI' and y.pk not in co_van_don}
        return {'cac_yeu_cau': cac, 'so_cho_duyet': sum(1 for y in cac if y.trang_thai == 'CHO_DUYET'),
                'con_de_nghi': con_de_nghi, 'chua_van_don_doi': chua_van_don_doi, 'du_lieu_luc': timezone.now()}

    def xemYeuCau(self, maYeuCau):
        # UC14 b1: yêu cầu, trạng thái đơn, các dòng (Hủy không có dòng), số đã thu, đề nghị hoàn của yêu cầu.
        from m3_ban_hang.dieu_khien import DatHangCtrl
        self._nvBanHang()
        yc = YeuCauHuyTra.objects.select_related('don_hang__khach_hang', 'nguoi_xu_ly').get(ma_yeu_cau=maYeuCau)
        order = yc.don_hang
        cac_de_nghi = list(DeNghiHoanTien.objects.filter(yeu_cau_huy_tra=yc).select_related('nguoi_lap', 'nguoi_duyet')
                           .order_by('created_at', 'pk'))
        nghia_vu = self.nghiaVuHoan(yc) if yc.trang_thai in ('CHO_HOAN_TIEN', 'HOAN_TAT') else None
        con_de_nghi = self.conDuocDeNghi(yc) if yc.trang_thai == 'CHO_HOAN_TIEN' else 0
        from datetime import timedelta
        from m5_tai_chinh_cong_no.models import ButToanGhiNhan
        han_dong = self.mocDongPhanThieu(yc) if yc.loai != 'HUY' and yc.trang_thai == 'CHO_NHAN_HANG' else None
        from m3_ban_hang.models import GiuHang
        from m4_kho_giao_hang.models import PhieuNhap, PhieuXuat, VanDon
        tra_doi = {
            'cac_dong': list(yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.select_related('chi_tiet_don_hang__bien_the',
                                                                                    'bien_the_doi').order_by('pk')),
            # Lát 5.4: hàng thay thế đang giữ, phiếu xuất đổi, DOI_HANG, vận đơn đổi, lệnh thu hồi (UC14 b6, A4).
            'cac_giu_doi': list(GiuHang.objects.filter(yeu_cau_huy_tra=yc).select_related('bien_the').order_by('pk')),
            'phieu_xuat_doi': PhieuXuat.objects.filter(yeu_cau_huy_tra=yc, loai='DOI_HANG').first(),
            'but_toan_doi': ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='DOI_HANG').first(),
            'van_don_doi': VanDon.objects.filter(yeu_cau_huy_tra=yc).first(),
            'lenh_thu_hoi': list(PhieuNhap.objects.filter(yeu_cau_huy_tra=yc, loai='HOAN_NHAP').order_by('pk')),
            'han_tra_doi': order.ngay_giao_thanh_cong + timedelta(days=7) if order.ngay_giao_thanh_cong else None,
            'trong_han': yc.kiemTraThoiHan() if yc.loai != 'HUY' else None,
            'han_dong_thieu': han_dong, 'duoc_dong_thieu': han_dong is not None and timezone.now() >= han_dong,
            'but_toan_tra': ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='TRA_HANG').first(),
            'cac_anh': self.danhSachAnh(yc),
        }
        return {**tra_doi, 'yc': yc, 'don': order, 'da_thu': order.layDaThu(), 'chua_ban_giao': self.chuaBanGiao(order),
                'don_da_huy': order.trang_thai == 'DA_HUY',
                'cac_de_nghi': cac_de_nghi, 'nghia_vu_hoan': nghia_vu, 'con_duoc_de_nghi': con_de_nghi,
                'tien_cho_hoan_don': DatHangCtrl.tienChoHoan(order) if order.trang_thai == 'DA_HUY' else 0}

    def _khoaYeuCau(self, maYeuCau):
        # Bảng 4.37, docs/05: khóa đơn rồi yêu cầu (cùng thứ tự với UC12, UC21: đơn trước).
        from m3_ban_hang.models import DonHang
        don_id = YeuCauHuyTra.objects.values_list('don_hang_id', flat=True).get(ma_yeu_cau=maYeuCau)
        order = DonHang.objects.select_for_update().get(pk=don_id)
        return order, YeuCauHuyTra.objects.select_for_update().get(ma_yeu_cau=maYeuCau)

    def duyetYeuCau(self, maYeuCau, soLuongDuyet=None):
        # UC14 b2–4, b7; Hình 3.19 Chờ duyệt -> Đã duyệt -> (Hoàn tất | Chờ hoàn tiền | Chờ nhận hàng).
        # soLuongDuyet (chỉ Đổi, UC14 A3): {chi_tiet_yeu_cau_id: số duyệt}; thiếu dòng nào là duyệt đủ dòng đó.
        from m3_ban_hang.dieu_khien import DatHangCtrl
        nv = self._nvBanHang()
        with transaction.atomic():
            order, yc = self._khoaYeuCau(maYeuCau)
            if yc.trang_thai != 'CHO_DUYET':
                raise LoiHauBanHang('Yêu cầu không còn ở trạng thái Chờ duyệt (đã được xử lý).')
            if yc.loai in ('TRA', 'DOI'):
                ket_qua = self._duyetTraDoi(order, yc, nv, soLuongDuyet)
                ma, ma_don, trang_thai = yc.ma_yeu_cau, order.ma_don, yc.trang_thai
                transaction.on_commit(lambda: log.info('UC14 duyet ma_yeu_cau=%s ma_don=%s nguoi=%s trang_thai=%s '
                                                       'thong_bao_khach', ma, ma_don, nv.pk, trang_thai))
                return ket_qua
            if not self.chuaBanGiao(order):
                # UC14 A1: đơn đã bàn giao vận chuyển (hoặc đã hủy, hoàn thành) -> NV chọn Từ chối, nhập lý do.
                raise LoiHauBanHang('Đơn đã bàn giao vận chuyển hoặc không còn được hủy: chọn Từ chối và nhập lý do '
                                    '(UC14 A1).')
            yc.duyet(nv)
            if order.trang_thai in TRANG_THAI_CHUA_XUAT:
                # b3: hủy đơn chưa xuất kho – giải phóng hàng giữ; cam kết mua chịu là dẫn xuất (Bảng 5.14), tự hết khi
                # đơn Đã hủy. Đơn đã thu tiền: lập đề nghị cho phần chưa được đề nghị (UC21), yêu cầu Chờ hoàn tiền.
                DatHangCtrl.giaiPhongGiuHang(order)
                order.huy(f'Hủy theo yêu cầu {yc.ma_yeu_cau}: {yc.ly_do}'[:255], nv)  # BR15.
                ket_qua = self._sauHuyDon(order, yc, nv)
            else:
                ket_qua = self._taoLenhNhanHoanNhap(order, yc, nv)  # b4 (lát 5.2): đơn Đã xuất, chưa bàn giao.
            ma, ma_don, trang_thai = yc.ma_yeu_cau, order.ma_don, yc.trang_thai
            transaction.on_commit(lambda: log.info('UC14 duyet ma_yeu_cau=%s ma_don=%s nguoi=%s trang_thai=%s '
                                                   'thong_bao_khach', ma, ma_don, nv.pk, trang_thai))
        return ket_qua

    def _duyetTraDoi(self, order, yc, nv, soLuongDuyet=None):
        # UC14 b2, BR16: hạn 7 ngày xét tại thời điểm gửi (createdAt), không xét lại lúc duyệt (TC26). Gọi trong giao
        # dịch đã khóa đơn, yêu cầu.
        if order.trang_thai != 'HOAN_THANH' or not yc.kiemTraThoiHan():
            raise LoiHauBanHang(f"Yêu cầu không đúng điều kiện {'trả' if yc.loai == 'TRA' else 'đổi'} hàng: chọn Từ "
                                f"chối và nhập lý do (UC14 A1).")
        yc.duyet(nv)
        if yc.loai == 'DOI':
            self._duyetMotPhan(yc, soLuongDuyet, nv)  # A3: duyệt một phần.
            self._giuHangThayThe(yc)  # b6: giữ hàng thay thế (Hình 3.19 "[DOI] giữ hàng thay thế").
        return self._taoLenhNhanHangTra(order, yc)  # b5, b6: lệnh nhận hàng (UC17).

    @staticmethod
    def _duyetMotPhan(yc, soLuongDuyet, nv):
        # UC14 A3 "NV chỉ duyệt một phần số lượng đổi thì phần còn lại của lượng giữ được giải phóng ngay" (người soát
        # chốt 5.4 câu 2): giảm so_luong_yeu_cau về số duyệt trước khi giữ hàng thay thế, nên phần không duyệt không
        # bị giữ; phần đó coi như không đổi trong yêu cầu này. Giá trị cũ, người, thời điểm ghi nhật ký.
        for d in yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.select_related('chi_tiet_don_hang__bien_the').order_by('pk'):
            so = (soLuongDuyet or {}).get(d.pk)
            if so is None or so == d.so_luong_yeu_cau:
                continue
            if so <= 0 or so > d.so_luong_yeu_cau:
                raise LoiHauBanHang(f'Số lượng duyệt đổi dòng {d.chi_tiet_don_hang.bien_the.sku} phải từ 1 đến '
                                    f'{d.so_luong_yeu_cau}.')
            cu = d.so_luong_yeu_cau
            d.so_luong_yeu_cau = so
            d.save(update_fields=['so_luong_yeu_cau'])
            ma, pk, luc = yc.ma_yeu_cau, d.pk, timezone.now()
            transaction.on_commit(lambda ma=ma, pk=pk, cu=cu, so=so, luc=luc: log.info(
                'UC14 A3 duyet_mot_phan ma_yeu_cau=%s chi_tiet_yeu_cau=%s so_luong_cu=%s so_luong_duyet=%s nguoi=%s '
                'thoi_diem=%s', ma, pk, cu, so, nv.pk, luc.isoformat()))

    @staticmethod
    def _giuHangThayThe(yc):
        # UC14 b6: giữ hàng thay thế = GiuHang gắn yêu cầu, không có hạn giữ; một bản ghi mỗi biến thể mới (UNIQUE
        # yeu_cau_huy_tra_id, bien_the_id khi DANG_GIU). BR07, Bảng 5.13: khóa ton_kho theo bien_the_id tăng dần.
        # A3: biến thể mới không đủ tồn -> hoàn tác, NV đề nghị khách chuyển sang trả.
        from m3_ban_hang.models import GiuHang
        from m4_kho_giao_hang.models import TonKho
        can = {}
        for d in yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.select_related('bien_the_doi'):
            can[d.bien_the_doi_id] = can.get(d.bien_the_doi_id, 0) + d.so_luong_yeu_cau
        for bt in sorted(can):
            stock = TonKho.khoa(bt)
            kha_dung = stock.tonKhaDung() if stock else 0
            if kha_dung < can[bt]:
                from m2_san_pham_gia_si.models import BienThe
                raise LoiHauBanHang(f'Biến thể mới {BienThe.objects.get(pk=bt).sku} không đủ tồn để giữ (khả dụng '
                                    f'{kha_dung}, cần {can[bt]}): đề nghị khách chuyển sang trả hàng (UC14 A3).')
            stock.giu(can[bt])
            GiuHang.objects.create(yeu_cau_huy_tra=yc, bien_the_id=bt, so_luong=can[bt], trang_thai='DANG_GIU',
                                   het_han_luc=None)

    @staticmethod
    def _giaiPhongHangThayThe(yc):
        # UC14 A2, A3: giải phóng toàn bộ hàng thay thế Đang giữ của yêu cầu (khóa ton_kho theo bien_the_id tăng dần).
        from m3_ban_hang.models import GiuHang
        from m4_kho_giao_hang.models import TonKho
        for g in GiuHang.objects.filter(yeu_cau_huy_tra=yc, trang_thai='DANG_GIU').order_by('bien_the_id'):
            TonKho.khoa(g.bien_the_id).giaiPhong(g.so_luong)
            g.giaiPhong()

    def chuyenSangTra(self, maYeuCau):
        # UC14 A3 "khách đồng ý thì giải phóng phần hàng thay thế đã giữ (nếu có) và xử lý như bước 5" (người soát chốt
        # 5.4 câu 1): NV bán hàng ghi nhận trên NB-01 sau khi liên hệ khách; đổi loai của chính yêu cầu DOI -> TRA, không
        # tạo yêu cầu mới. Chờ duyệt: duyệt như trả (b5). Chờ nhận hàng: lệnh nhận HANG_TRA đã có, tiếp tục như trả.
        nv = self._nvBanHang()
        with transaction.atomic():
            order, yc = self._khoaYeuCau(maYeuCau)
            if yc.loai != 'DOI' or yc.trang_thai not in ('CHO_DUYET', 'CHO_NHAN_HANG'):
                raise LoiHauBanHang('Chỉ chuyển sang trả cho yêu cầu đổi đang Chờ duyệt hoặc Chờ nhận hàng (UC14 A3).')
            self._giaiPhongHangThayThe(yc)
            yc.loai = 'TRA'
            yc.save(update_fields=['loai'])
            if yc.trang_thai == 'CHO_DUYET':
                self._duyetTraDoi(order, yc, nv)
            ma, ma_don, luc, tt = yc.ma_yeu_cau, order.ma_don, timezone.now(), yc.trang_thai
            transaction.on_commit(lambda: log.info(
                'UC14 A3 chuyen_sang_tra ma_yeu_cau=%s ma_don=%s loai_cu=DOI loai_moi=TRA nguoi=%s thoi_diem=%s '
                'trang_thai=%s', ma, ma_don, nv.pk, luc.isoformat(), tt))
        return yc

    def _sauHuyDon(self, order, yc, nv):
        # UC14 b3 (và b4 sau khi kho xử lý đủ): đã thu -> DeNghiHoanTien HUY_DON gắn yêu cầu, nguoiLap = NV thao tác,
        # cho phần chưa được đề nghị; yêu cầu Chờ hoàn tiền. Chưa thu và không còn nghĩa vụ khác -> Hoàn tất.
        from m3_ban_hang.dieu_khien import DatHangCtrl
        con = DatHangCtrl.tienChoHoan(order)
        de_nghi = None
        if con > 0:
            de_nghi = DeNghiHoanTien.objects.create(don_hang=order, yeu_cau_huy_tra=yc, nguon_phat_sinh='HUY_DON',
                                                    so_tien=con, trang_thai='CHO_DUYET', nguoi_lap=nv)
            yc.chuyenTrangThai('CHO_HOAN_TIEN')
        else:
            yc.hoanTat()
        return {'yc': yc, 'don': order, 'de_nghi': de_nghi}

    def tuChoiYeuCau(self, maYeuCau, lyDo):
        # UC14 A1, Hình 3.19 Chờ duyệt -> Từ chối "ghi lý do từ chối". Bảng yeu_cau_huy_tra chỉ có cột ly_do của khách
        # (UC10 b3), nên lý do từ chối ghi nhật ký (như UC21 A5), không ghi đè lý do của khách.
        nv = self._nvBanHang()
        ly_do = (lyDo or '').strip()
        if not ly_do:
            raise LoiHauBanHang('Nhập lý do từ chối.')
        with transaction.atomic():
            order, yc = self._khoaYeuCau(maYeuCau)
            if yc.trang_thai != 'CHO_DUYET':
                raise LoiHauBanHang('Yêu cầu không còn ở trạng thái Chờ duyệt (đã được xử lý).')
            yc.tuChoi(ly_do, nv)
            ma, ma_don = yc.ma_yeu_cau, order.ma_don
            transaction.on_commit(lambda: log.info('UC14 A1 tu_choi ma_yeu_cau=%s ma_don=%s nguoi=%s ly_do=%s '
                                                   'thong_bao_khach', ma, ma_don, nv.pk, ly_do))
        return yc

    # ------------------------------------------------------------------ lát 5.3: trả hàng (UC14 b5, A2, A5; UC17)
    def _taoLenhNhanHangTra(self, order, yc):
        # UC14 b5, Hình 3.19 Đã duyệt -> Chờ nhận hàng: lệnh nhận hàng = PhieuNhap Nháp HANG_TRA gắn phiếu xuất gốc của
        # đơn và yêu cầu; nhân viên trên phiếu = nhân viên phiếu xuất gốc (như HOAN_NHAP, docs/07 7.6). Giá vốn gốc chép
        # từ dòng phiếu xuất của SKU vào ChiTietYeuCau (Bảng 4.33).
        from m4_kho_giao_hang.dieu_khien.kho import KhoCtrl
        from m4_kho_giao_hang.models import ChiTietPhieuXuat, PhieuNhap, PhieuXuat
        phieu_xuat = PhieuXuat.objects.get(don_hang=order, loai='BAN_HANG')
        gia_von = dict(ChiTietPhieuXuat.objects.filter(phieu_xuat=phieu_xuat).values_list('bien_the_id',
                                                                                        'gia_von_don_vi'))
        for d in yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.select_related('chi_tiet_don_hang'):
            d.gia_von_don_vi = gia_von[d.chi_tiet_don_hang.bien_the_id]
            d.save(update_fields=['gia_von_don_vi'])
        lenh = PhieuNhap.objects.create(ma_phieu=KhoCtrl._maPhieu(PhieuNhap, 'PN'), loai='HANG_TRA',
                                        ngay_nhap=timezone.now(), nhan_vien=phieu_xuat.nhan_vien, yeu_cau_huy_tra=yc,
                                        phieu_xuat_goc=phieu_xuat, trang_thai='NHAP')
        yc.chuyenTrangThai('CHO_NHAN_HANG')
        ma, ma_don = lenh.ma_phieu, order.ma_don
        transaction.on_commit(lambda: log.info('UC14 b5 lenh_nhan_hang phieu=%s ma_don=%s thong_bao_kho', ma, ma_don))
        return {'yc': yc, 'don': order, 'de_nghi': None, 'lenh_nhan': lenh}

    @staticmethod
    def _thuMucAnh(yc):
        # Thư mục ảnh bằng chứng của yêu cầu (UC10 b3); chỉ nằm trong THU_MUC_ANH_BANG_CHUNG.
        from django.conf import settings
        if not yc.duong_dan_anh_bang_chung:
            return None
        goc = settings.THU_MUC_ANH_BANG_CHUNG.resolve()
        thu_muc = (goc / yc.ma_yeu_cau).resolve()
        return thu_muc if thu_muc.parent == goc and thu_muc.is_dir() else None

    @classmethod
    def danhSachAnh(cls, yc):
        thu_muc = cls._thuMucAnh(yc)
        return sorted(p.name for p in thu_muc.iterdir() if p.is_file()) if thu_muc else []

    def layAnhBangChung(self, maYeuCau, tenTep):
        # UC14 b1: NV bán hàng xem ảnh bằng chứng của yêu cầu. Trả đường dẫn tệp hoặc None.
        self._nvBanHang()
        yc = YeuCauHuyTra.objects.get(ma_yeu_cau=maYeuCau)
        return (self._thuMucAnh(yc) / tenTep) if tenTep in self.danhSachAnh(yc) else None

    @staticmethod
    def mocDongPhanThieu(yc):
        # UC14 A5 "khách không gửi tiếp trong 7 ngày": mốc = lần xác nhận phiếu HANG_TRA gần nhất của yêu cầu, chưa có
        # thì lúc lập lệnh nhận đầu tiên (lúc duyệt). Cho phép Đóng phần thiếu từ mốc + 7 ngày (docs/07 7.6).
        from datetime import timedelta
        from django.db.models import Max, Min
        from m4_kho_giao_hang.models import PhieuNhap
        qs = PhieuNhap.objects.filter(yeu_cau_huy_tra=yc, loai='HANG_TRA')
        moc = qs.aggregate(m=Max('ngay_xac_nhan'))['m'] or qs.aggregate(m=Min('ngay_nhap'))['m']
        return moc + timedelta(days=7) if moc else None

    def dongPhanThieu(self, maYeuCau):
        # UC14 A5, Hình 3.18b (kích hoạt bởi NV bán hàng chọn Đóng phần thiếu): phần chưa nhận coi như không trả, không
        # được chấp nhận trong yêu cầu này nữa; chốt một lần trên phần đã kiểm nhận được chấp nhận.
        nv = self._nvBanHang()
        with transaction.atomic():
            order, yc = self._khoaYeuCau(maYeuCau)
            if yc.loai not in ('TRA', 'DOI') or yc.trang_thai != 'CHO_NHAN_HANG':
                # A5 không áp dụng cho hủy sau xuất, thu hồi vận đơn đổi thất bại.
                raise LoiHauBanHang('Chỉ đóng phần thiếu cho yêu cầu trả, đổi hàng đang Chờ nhận hàng (UC14 A5).')
            han = self.mocDongPhanThieu(yc)
            if han is None or timezone.now() < han:
                raise LoiHauBanHang(f'Chưa đủ 7 ngày khách không gửi tiếp: được đóng phần thiếu từ '
                                    f'{timezone.localtime(han):%H:%M %d/%m/%Y} (UC14 A5).')
            if yc.loai == 'DOI':
                ket_qua = self.chotDoiHang(order, yc, nv, dongThieu=True)
            else:
                ket_qua = self.chotTraHang(order, yc, nv, dongThieu=True)
            ma = yc.ma_yeu_cau
            transaction.on_commit(lambda: log.info('UC14 A5 dong_phan_thieu ma_yeu_cau=%s nguoi=%s', ma, nv.pk))
        return ket_qua

    @staticmethod
    def daNhanDu(yc):
        # UC14 b5: đã nhận đủ = mọi dòng đã kiểm nhận lũy kế bằng số lượng yêu cầu.
        return all(d.soLuongDaKiem() >= d.so_luong_yeu_cau for d in yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.all())

    @classmethod
    def chotTraHang(cls, order, yc, nv, dongThieu=False):
        # UC14 b5, A2; Hình 3.18b tt7–18, critical: gọi trong giao dịch đã khóa đơn và yêu cầu (từ KhoCtrl khi nhận đủ
        # hoặc từ dongPhanThieu). Chốt một lần trên số lượng chấp nhận lũy kế (Đạt + Lỗi SX); tồn phần Đạt và HANG_HONG
        # đã ghi theo từng phiếu ở UC17, không ghi lại.
        from m5_tai_chinh_cong_no.models import ButToanGhiNhan
        cu = ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='TRA_HANG').first()
        if cu is not None or yc.trang_thai not in ('CHO_NHAN_HANG', 'DA_KIEM_HANG'):
            return {'yc': yc, 'don': order, 'but_toan': cu, 'lap_lai': True}  # break [Yêu cầu đã chốt].
        if not dongThieu and not cls.daNhanDu(yc):
            return {'yc': yc, 'don': order, 'but_toan': None, 'lap_lai': False}  # tt8: giữ CHO_NHAN_HANG.
        yc.chuyenTrangThai('DA_KIEM_HANG')
        cac_dong = list(yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.select_related('chi_tiet_don_hang'))
        if sum(d.soLuongChapNhan() for d in cac_dong) == 0:
            # A2, tt10: toàn bộ Không chấp nhận (hoặc không nhận được gì) -> Từ chối; hàng gửi trả lại khách.
            yc.tuChoi('Kho phân loại toàn bộ là không chấp nhận (UC14 A2).')
            ma = yc.ma_yeu_cau
            transaction.on_commit(lambda: log.info('UC14 A2 tu_choi ma_yeu_cau=%s tra_lai_hang_khach thong_bao_khach',
                                                   ma))
            return {'yc': yc, 'don': order, 'but_toan': None, 'lap_lai': False}
        gia_tri = yc.tinhGiaTriTra()  # tt9.
        gia_von = sum((d.giaTriGiaVonDao() for d in cac_dong), Decimal(0)).quantize(Decimal(1),
                                                                                    rounding=ROUND_HALF_UP)
        # tt15–16: nguoiLap = NV bán hàng đã duyệt yêu cầu; chốt do NV bấm Đóng phần thiếu thì là NV đó (người soát
        # chốt 5.3-dong câu 2).
        bt, giam_no, so_tien_hoan = cls._ghiTraHang(order, yc, gia_tri, gia_von, nv if dongThieu else yc.nguoi_xu_ly)
        ma, ma_don = yc.ma_yeu_cau, order.ma_don
        transaction.on_commit(lambda: log.info(
            'UC14 b5 chot_tra_hang ma_yeu_cau=%s ma_don=%s gia_tri=%s gia_von_dao=%s giam_no=%s hoan=%s dong_thieu=%s '
            'nguoi=%s thong_bao_khach', ma, ma_don, gia_tri, gia_von, giam_no, so_tien_hoan, dongThieu, nv.pk))
        return {'yc': yc, 'don': order, 'but_toan': bt, 'lap_lai': False}

    @classmethod
    def _ghiTraHang(cls, order, yc, giaTri, giaVon, nguoiLap):
        # Hình 3.18b tt11–17 (UC14 b5; A4 thu hồi hàng đổi "ghi TRA_HANG một lần"): gọi trong giao dịch đã khóa đơn,
        # yêu cầu. Trả (ButToanGhiNhan, giảm nợ, số tiền hoàn).
        from m5_tai_chinh_cong_no.models import ButToanGhiNhan, KhoanPhaiThu
        giam_no = Decimal(0)
        if order.hinh_thuc_tt == 'MUA_CHIU':
            # tt12–13: khóa khoản phải thu, đọc số dư trước; giảm đúng min(giá trị trả, số dư trước điều chỉnh).
            khoan = KhoanPhaiThu.objects.select_for_update().filter(don_hang=order).first()
            if khoan is not None:
                giam_no = min(giaTri, khoan.laySoDu())
                if giam_no > 0:
                    khoan.dieuChinhGiam(giam_no)
        # tt11: TRA_HANG một lần theo yêu cầu (UNIQUE yeu_cau_huy_tra_id, loai).
        bt = ButToanGhiNhan.tao('TRA_HANG', 0, 0, -giaVon, don_hang=order, ngay_ghi_nhan=timezone.localdate(),
                                yeu_cau_huy_tra=yc, hangTraLai=giaTri, giamCongNo=giam_no)
        so_tien_hoan = giaTri - giam_no
        if so_tien_hoan > 0:
            # tt15–16: lập đề nghị đang hiệu lực trong cùng giao dịch, rồi Chờ hoàn tiền.
            cls._tuLapDeNghi(order, yc, so_tien_hoan, nguoiLap)
            yc.chuyenTrangThai('CHO_HOAN_TIEN')
        else:
            yc.hoanTat()  # tt17.
        return bt, giam_no, so_tien_hoan

    # ------------------------------------------------------------------ lát 5.4: đổi hàng (UC14 b6, A2, A4, A5)
    @classmethod
    def chotDoiHang(cls, order, yc, nv, dongThieu=False):
        # UC14 b6, Hình 3.19 Đã kiểm hàng -> Đang giao hàng đổi "[DOI; chấp nhận > 0] / xuất đổi, ghi DOI_HANG; lập vận
        # đơn đổi". Gọi trong giao dịch đã khóa đơn, yêu cầu (từ KhoCtrl khi nhận đủ hoặc từ dongPhanThieu). Chốt một
        # lần trên lượng chấp nhận lũy kế (Đạt + Lỗi SX); tồn, chi phí hàng cũ đã ghi theo từng phiếu (UC17).
        from m3_ban_hang.models import GiuHang
        from m4_kho_giao_hang.dieu_khien.kho import KhoCtrl
        from m4_kho_giao_hang.models import PhieuXuat, TonKho
        from m5_tai_chinh_cong_no.models import ButToanGhiNhan
        cu = ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='DOI_HANG').first()
        if cu is not None or yc.trang_thai not in ('CHO_NHAN_HANG', 'DA_KIEM_HANG'):
            return {'yc': yc, 'don': order, 'but_toan': cu, 'lap_lai': True}  # Kiểm tra chưa có DOI_HANG.
        if not dongThieu and not cls.daNhanDu(yc):
            return {'yc': yc, 'don': order, 'but_toan': None, 'lap_lai': False}  # A5: giữ Chờ nhận hàng.
        yc.chuyenTrangThai('DA_KIEM_HANG')
        cac_dong = list(yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.select_related('chi_tiet_don_hang'))
        if sum(d.soLuongChapNhan() for d in cac_dong) == 0:
            # A2: toàn bộ Không chấp nhận -> Từ chối, giải phóng toàn bộ hàng thay thế, hàng gửi trả lại khách.
            cls._giaiPhongHangThayThe(yc)
            yc.tuChoi('Kho phân loại toàn bộ là không chấp nhận (UC14 A2).')
            ma = yc.ma_yeu_cau
            transaction.on_commit(lambda: log.info('UC14 A2 tu_choi ma_yeu_cau=%s loai=DOI giai_phong_hang_giu_doi '
                                                   'tra_lai_hang_khach thong_bao_khach', ma))
            return {'yc': yc, 'don': order, 'but_toan': None, 'lap_lai': False}
        can = {}
        for d in cac_dong:
            can[d.bien_the_doi_id] = can.get(d.bien_the_doi_id, 0) + d.soLuongChapNhan()
        # Phiếu xuất đổi: nhân viên = NV kho xác nhận đợt cuối; đóng thiếu do NV bán hàng -> NV phiếu xuất gốc (như
        # lệnh nhận, docs/07 7.6).
        nv_xuat = nv if not dongThieu else PhieuXuat.objects.get(don_hang=order, loai='BAN_HANG').nhan_vien
        now = timezone.now()
        phieu = PhieuXuat.objects.create(ma_phieu=KhoCtrl._maPhieu(PhieuXuat, 'PX'), loai='DOI_HANG', don_hang=order,
                                         yeu_cau_huy_tra=yc, ngay_xuat=now, tong_gia_von=0, nhan_vien=nv_xuat,
                                         trang_thai='DA_XAC_NHAN', ngay_xac_nhan=now)
        tong_moi = Decimal(0)
        cac_giu = list(GiuHang.objects.filter(yeu_cau_huy_tra=yc, trang_thai='DANG_GIU').order_by('bien_the_id'))
        for g in cac_giu:
            TonKho.khoa(g.bien_the_id)
        # BR11 (lát 6.1): hàng mới đang trong lượt đếm kiểm kê thì xuất đổi phải chờ chốt số đếm.
        from m4_kho_giao_hang.dieu_khien.kho import LoiKho
        try:
            KhoCtrl._kiemTraLuotDem([g.bien_the_id for g in cac_giu])
        except LoiKho as exc:
            if dongThieu:
                raise LoiHauBanHang(str(exc)) from None
            raise
        for g in cac_giu:
            stock = TonKho.khoa(g.bien_the_id)  # BR07: theo bien_the_id tăng dần.
            sl = can.get(g.bien_the_id, 0)
            if sl < g.so_luong:
                # Không chấp nhận, thiếu đã đóng: giải phóng hàng thay thế tương ứng (UC14 b6).
                stock.giaiPhong(g.so_luong - sl)
                if sl == 0:
                    g.giaiPhong()
                    continue
                cu_giu, ma_yc = g.so_luong, yc.ma_yeu_cau
                g.so_luong = sl  # Phần còn giữ đúng bằng lượng xuất đổi (docs/07 7.6); lượng cũ ghi nhật ký.
                g.save(update_fields=['so_luong'])
                transaction.on_commit(lambda cu_giu=cu_giu, sl=sl, bt=g.bien_the_id: log.info(
                    'UC14 b6 giai_phong_phan_giu_thua ma_yeu_cau=%s bien_the=%s so_luong_giu_cu=%s so_luong_xuat=%s',
                    ma_yc, bt, cu_giu, sl))
            gia_von_moi = stock.xuat(sl)  # Giá vốn bình quân hiện tại của hàng mới.
            g.xacNhanXuat()
            phieu.themDong(g.bien_the, sl, gia_von_moi)
            tong_moi += sl * gia_von_moi
        phieu.tong_gia_von = tong_moi.quantize(Decimal(1), rounding=ROUND_HALF_UP)
        phieu.save(update_fields=['tong_gia_von'])
        gia_von_goc = sum((d.giaTriGiaVonDao() for d in cac_dong), Decimal(0))
        # BR16, Bảng 5.12: DOI_HANG chỉ có gia_von = Σ (giá vốn mới − giá vốn gốc), cho cả hàng cũ Đạt và Lỗi SX.
        chenh = (tong_moi - gia_von_goc).quantize(Decimal(1), rounding=ROUND_HALF_UP)
        bt = ButToanGhiNhan.tao('DOI_HANG', 0, 0, chenh, don_hang=order, ngay_ghi_nhan=timezone.localdate(now),
                                yeu_cau_huy_tra=yc)
        yc.chuyenTrangThai('DANG_GIAO_DOI')  # Vận đơn đổi: NV bán hàng lập trên NB-01 (GiaoHangCtrl.taoVanDonDoi).
        ma, ma_don, ma_px = yc.ma_yeu_cau, order.ma_don, phieu.ma_phieu
        transaction.on_commit(lambda: log.info(
            'UC14 b6 chot_doi_hang ma_yeu_cau=%s ma_don=%s phieu_xuat_doi=%s gia_von_moi=%s gia_von_goc=%s doi_hang=%s '
            'dong_thieu=%s nguoi=%s thong_bao_khach', ma, ma_don, ma_px, tong_moi, gia_von_goc, chenh, dongThieu, nv.pk))
        return {'yc': yc, 'don': order, 'but_toan': bt, 'phieu_xuat': phieu, 'lap_lai': False}

    @classmethod
    def chotThuHoiDoi(cls, order, yc, nv):
        # UC14 A4, Hình 3.19 "Kho xác nhận thu hồi [giao đổi thất bại; khách không nhận; đã kiểm nhận, xử lý đủ hàng
        # đổi] / TRA_HANG, giảm công nợ; tính tiền phải hoàn". Gọi từ KhoCtrl khi lệnh HOAN_NHAP theo phiếu xuất đổi
        # đã xử lý đủ (đơn, yêu cầu đã khóa). Hàng trả lại = giá trị lượng đổi theo BR16 (đơn giá dòng gốc × (1 − chiết
        # khấu), người soát chốt 5.4 câu 5); giá vốn đảo = − giá vốn trên phiếu xuất đổi.
        from m4_kho_giao_hang.models import PhieuXuat
        from m5_tai_chinh_cong_no.models import ButToanGhiNhan
        cu = ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='TRA_HANG').first()
        if cu is not None or yc.trang_thai != 'DANG_GIAO_DOI':
            return {'yc': yc, 'don': order, 'but_toan': cu, 'lap_lai': True}
        phieu = PhieuXuat.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG')
        gia_tri = yc.tinhGiaTriTra()  # Lượng đổi = lượng chấp nhận của các dòng (Đạt + Lỗi SX).
        bt, giam_no, so_tien_hoan = cls._ghiTraHang(order, yc, gia_tri, phieu.tong_gia_von, yc.nguoi_xu_ly)
        ma, ma_don = yc.ma_yeu_cau, order.ma_don
        transaction.on_commit(lambda: log.info(
            'UC14 A4 thu_hoi_doi ma_yeu_cau=%s ma_don=%s gia_tri=%s gia_von_dao=%s giam_no=%s hoan=%s nguoi=%s '
            'thong_bao_khach', ma, ma_don, gia_tri, phieu.tong_gia_von, giam_no, so_tien_hoan, nv.pk))
        return {'yc': yc, 'don': order, 'but_toan': bt, 'lap_lai': False}

    @staticmethod
    def sauGiaoDoiThanhCong(order, yc):
        # UC14 b7 (d), Hình 3.19 Đang giao hàng đổi -> Hoàn tất "Giao đổi thành công [các nghĩa vụ khác đã xong]": hàng
        # cũ đã xử lý (a), DOI_HANG đã ghi (b), không có nghĩa vụ hoàn (c). Không ghi TRA_HANG (TC32).
        if yc.trang_thai == 'DANG_GIAO_DOI':
            yc.hoanTat()
            ma = yc.ma_yeu_cau
            transaction.on_commit(lambda: log.info('UC14 b7 hoan_tat ma_yeu_cau=%s giao_doi_thanh_cong thong_bao_khach',
                                                   ma))
        return yc

    # ------------------------------------------------------------------ nghĩa vụ hoàn (UC14 b3, b5, b7c; UC21 b2)
    @staticmethod
    def nghiaVuHoan(yc):
        if yc.loai in ('TRA', 'DOI'):
            # DOI: chỉ có nghĩa vụ khi thu hồi hàng đổi thất bại đã ghi TRA_HANG (A4).
            # UC14 b5, Hình 3.18b: soTienHoan = giaTriTra − giamNo, chốt một lần trên bút toán TRA_HANG của yêu cầu.
            from m5_tai_chinh_cong_no.models import ButToanGhiNhan
            bt = ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='TRA_HANG').first()
            return bt.hang_tra_lai - bt.giam_cong_no if bt else 0
        return HauBanHangCtrl._nghiaVuHoanHuy(yc)

    @staticmethod
    def _nghiaVuHoanHuy(yc):
        # Nghĩa vụ hoàn đã chốt của yêu cầu hủy (người soát chốt 5.1-5.2 câu 3) = Σ THU Thành công của đơn có
        # thoi_diem trước lúc đơn sang Đã hủy, trừ HOAN Thành công của các khoản thu đó không thuộc yêu cầu này (BR15
        # "số đã thu trừ số đã hoàn"). Khoản thu sau thời điểm hủy đi nguồn THU_SAU_HUY (Q2), không thuộc yêu cầu.
        # Giới hạn (docs/07 7.6): bảng giao_dich_thanh_toan chỉ có thoi_diem, THU ghi lùi ngày được tính như THU
        # trước hủy; tiền không vượt vì UC21 b2 chặn tổng đề nghị của đơn <= tổng THU. Dẫn xuất, không lưu cột.
        from m3_ban_hang.models import LichSuTrangThaiDon
        from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
        huy = LichSuTrangThaiDon.objects.filter(don_hang_id=yc.don_hang_id, trang_thai_moi='DA_HUY').order_by(
            '-thoi_diem', '-pk').first()
        if huy is None:
            return 0
        thu = GiaoDichThanhToan.objects.filter(don_hang_id=yc.don_hang_id, loai='THU', trang_thai='THANH_CONG',
                                               thoi_diem__lt=huy.thoi_diem)
        da_thu = thu.aggregate(t=Sum('so_tien'))['t'] or 0
        da_hoan = (GiaoDichThanhToan.objects.filter(loai='HOAN', trang_thai='THANH_CONG', giao_dich_goc__in=thu)
                   .exclude(de_nghi_hoan_tien__yeu_cau_huy_tra=yc).aggregate(t=Sum('so_tien'))['t'] or 0)
        return max(0, da_thu - da_hoan)

    @classmethod
    def _tuLapDeNghi(cls, order, yc, soTienHoan, nguoiLap):
        # Hình 3.18b tt15 "Lập đề nghị đang hiệu lực, không tạo trùng nghĩa vụ hoàn", Hình 3.19 "[còn tiền phải hoàn] /
        # lập đề nghị": số tiền = soTienHoan − tổng đề nghị Chờ duyệt/Đã duyệt/Đã hoàn của yêu cầu. Gọi trong giao
        # dịch chốt đã khóa đơn và yêu cầu.
        so_tien = soTienHoan - cls.tongDeNghi(yc)
        if so_tien <= 0:
            return None
        nguon = {'HUY': 'HUY_DON', 'TRA': 'TRA_HANG', 'DOI': 'DOI_HANG'}[yc.loai]
        de_nghi = DeNghiHoanTien.objects.create(don_hang=order, yeu_cau_huy_tra=yc, nguon_phat_sinh=nguon,
                                                so_tien=so_tien, trang_thai='CHO_DUYET', nguoi_lap=nguoiLap)
        ma, pk = yc.ma_yeu_cau, de_nghi.pk
        transaction.on_commit(lambda: log.info('UC14 tu_lap_de_nghi_hoan ma_yeu_cau=%s de_nghi=%s so_tien=%s nguoi_lap=%s',
                                               ma, pk, so_tien, nguoiLap.pk))
        return de_nghi

    @staticmethod
    def tongDeNghi(yc):
        # Σ đề nghị Chờ duyệt, Đã duyệt, Đã hoàn thuộc yêu cầu (đề nghị Từ chối giữ làm lịch sử, không tính).
        return DeNghiHoanTien.objects.filter(yeu_cau_huy_tra=yc, trang_thai__in=['CHO_DUYET', 'DA_DUYET', 'DA_HOAN']
                                             ).aggregate(t=Sum('so_tien'))['t'] or 0

    @classmethod
    def conDuocDeNghi(cls, yc):
        return max(0, cls.nghiaVuHoan(yc) - cls.tongDeNghi(yc))

    @classmethod
    def vuotNghiaVuYeuCau(cls, yc):
        # UC21 b2, Bảng 4.37 "đề nghị mới không được vượt nghĩa vụ còn lại": tổng đề nghị của yêu cầu > nghĩa vụ.
        return cls.tongDeNghi(yc) > cls.nghiaVuHoan(yc)

    def lapDeNghiHoanTien(self, maYeuCau, soTien):
        # Hình 3.19 Chờ hoàn tiền -> Chờ hoàn tiền "đề nghị từ chối / lập đề nghị mới"; Bảng 6.3 NB-01 tab Yêu cầu hộp
        # thoại "Lập đề nghị hoàn". Số tiền không vượt nghĩa vụ còn lại (Bảng 4.37).
        nv = self._nvBanHang()
        with transaction.atomic():
            order, yc = self._khoaYeuCau(maYeuCau)
            if yc.trang_thai != 'CHO_HOAN_TIEN':
                raise LoiHauBanHang('Chỉ lập đề nghị hoàn cho yêu cầu đang Chờ hoàn tiền.')
            con = self.conDuocDeNghi(yc)
            if soTien is None or soTien <= 0 or soTien > con:
                raise LoiHauBanHang(f'Số tiền phải lớn hơn 0 và không vượt nghĩa vụ hoàn còn lại {con:,.0f} đ.'
                                    .replace(',', '.'))
            nguon = {'HUY': 'HUY_DON', 'TRA': 'TRA_HANG', 'DOI': 'DOI_HANG'}[yc.loai]
            de_nghi = DeNghiHoanTien.objects.create(don_hang=order, yeu_cau_huy_tra=yc, nguon_phat_sinh=nguon,
                                                    so_tien=soTien, trang_thai='CHO_DUYET', nguoi_lap=nv)
            ma = yc.ma_yeu_cau
            transaction.on_commit(lambda: log.info('UC14 lap_de_nghi_hoan ma_yeu_cau=%s de_nghi=%s so_tien=%s',
                                                   ma, de_nghi.pk, soTien))
        return de_nghi

    @classmethod
    def kiemTraHoanTat(cls, yeuCauId):
        # UC14 b7 (c), UC21 b5: gọi trong giao dịch hoàn thành công (đơn, đề nghị đã khóa). Yêu cầu Chờ hoàn tiền
        # chuyển Hoàn tất khi Σ HOAN Thành công của các đề nghị thuộc yêu cầu bằng nghĩa vụ hoàn đã chốt; các điều
        # kiện (a), (b), (d) đã xong trước khi yêu cầu vào Chờ hoàn tiền (Hình 3.19).
        from m5_tai_chinh_cong_no.models import GiaoDichThanhToan
        yc = YeuCauHuyTra.objects.select_for_update().get(pk=yeuCauId)
        if yc.trang_thai != 'CHO_HOAN_TIEN':
            return False
        da_hoan = GiaoDichThanhToan.objects.filter(loai='HOAN', trang_thai='THANH_CONG',
                                                   de_nghi_hoan_tien__yeu_cau_huy_tra=yc).aggregate(
            t=Sum('so_tien'))['t'] or 0
        if da_hoan < cls.nghiaVuHoan(yc):
            return False
        yc.hoanTat()
        ma = yc.ma_yeu_cau
        transaction.on_commit(lambda: log.info('UC14 b7 hoan_tat ma_yeu_cau=%s thong_bao_khach', ma))
        return True

    # ------------------------------------------------------------------ lát 5.2: hủy sau xuất chưa bàn giao (UC14 b4)
    def _taoLenhNhanHoanNhap(self, order, yc, nv):
        # UC14 b4, Hình 3.19 Đã duyệt -> Chờ nhận hàng: lệnh nhận hàng = PhieuNhap Nháp HOAN_NHAP gắn phiếu xuất của
        # đơn và yêu cầu; nhân viên trên phiếu = nhân viên phiếu xuất gốc (docs/07 7.6, như UC13 A3). Đơn giữ Đã xuất
        # tới khi kho xử lý đủ (BR15).
        from m4_kho_giao_hang.dieu_khien.kho import KhoCtrl
        from m4_kho_giao_hang.models import PhieuNhap, PhieuXuat
        phieu_xuat = PhieuXuat.objects.get(don_hang=order, loai='BAN_HANG')
        lenh = PhieuNhap.objects.create(ma_phieu=KhoCtrl._maPhieu(PhieuNhap, 'PN'), loai='HOAN_NHAP',
                                        ngay_nhap=timezone.now(), nhan_vien=phieu_xuat.nhan_vien, yeu_cau_huy_tra=yc,
                                        phieu_xuat_goc=phieu_xuat, trang_thai='NHAP')
        yc.chuyenTrangThai('CHO_NHAN_HANG')
        ma, ma_don = lenh.ma_phieu, order.ma_don
        transaction.on_commit(lambda: log.info('UC14 b4 lenh_nhan_hang phieu=%s ma_don=%s thong_bao_kho', ma, ma_don))
        return {'yc': yc, 'don': order, 'de_nghi': None, 'lenh_nhan': lenh}

    @staticmethod
    def dangChoHoanNhap(order):
        # UC14 b4: đơn Đã xuất có yêu cầu hủy đã duyệt đang Chờ nhận hàng -> không tạo vận đơn, không bàn giao (BR15).
        return YeuCauHuyTra.objects.filter(don_hang=order, loai='HUY', trang_thai='CHO_NHAN_HANG').exists()

    @classmethod
    def sauNhanDuHuySauXuat(cls, order, yc, nv):
        # UC17 b6 -> UC14 b4, Hình 3.19 Chờ nhận hàng -> Đã kiểm hàng [HUY: đã nhận, xử lý đủ lượng xuất] -> chốt một
        # lần: hủy đơn, giải phóng cam kết (dẫn xuất, tự hết khi đơn Đã hủy). Gọi trong giao dịch của
        # KhoCtrl.xacNhanPhanLoai (đơn, yêu cầu đã khóa). Đơn đã thu tiền: cùng giao dịch tự lập đề nghị HUY_DON
        # (UC14 b4 "như bước 3"; nguoiLap = NV bán hàng đã duyệt yêu cầu, không phải NV kho – người soát chốt
        # 5.3-dong câu 2) rồi Chờ hoàn tiền; chưa thu: Hoàn tất.
        from m3_ban_hang.dieu_khien import DatHangCtrl
        if yc.trang_thai != 'CHO_NHAN_HANG':
            return yc
        yc.chuyenTrangThai('DA_KIEM_HANG')
        order.huy(f'Hủy theo yêu cầu {yc.ma_yeu_cau} sau khi kho hoàn nhập đủ (UC14 b4, BR15).'[:255], nv)
        con = DatHangCtrl.tienChoHoan(order)
        if con > 0:
            cls._tuLapDeNghi(order, yc, con, yc.nguoi_xu_ly)
            yc.chuyenTrangThai('CHO_HOAN_TIEN')
        else:
            yc.hoanTat()
        ma, ma_don, trang_thai = yc.ma_yeu_cau, order.ma_don, yc.trang_thai
        transaction.on_commit(lambda: log.info('UC14 b4 huy_sau_hoan_nhap ma_yeu_cau=%s ma_don=%s trang_thai=%s '
                                               'thong_bao_nv_ban_hang_khach', ma, ma_don, trang_thai))
        return yc
