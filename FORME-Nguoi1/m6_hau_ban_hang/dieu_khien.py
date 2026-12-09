"""Module M6 – Hậu bán hàng (Người 2): UC10, UC14 (Hình 3.18b, 3.19).

HauBanHangCtrl: guiYeuCau (UC10), duyetYeuCau, tuChoiYeuCau, dongPhanThieu, chotYeuCau,
lapDeNghiHoanTien (UC14) – tên bổ sung theo docs/03 3.6.

Điểm nối với các phần của người khác (gọi trong giao dịch của họ, không kiểm vai trò):
- ketQuaKiemNhan(phieu_nhap_id): KhoCtrl gọi sau khi xác nhận một phiếu nhập HANG_TRA/HOAN_NHAP
  của yêu cầu (UC17 b6 "trả kết quả về UC14").
- ketQuaGiaoDoi(yeu_cau_id, thanh_cong): GiaoHangCtrl gọi khi vận đơn đổi giao thành công hoặc
  khách không nhận (UC14 b6, A4).
- kiemTraHoanTat(yeu_cau_id): ThanhToanCtrl gọi sau khi một HOAN của đề nghị thuộc yêu cầu thành công (UC21).
"""
import logging
import uuid
from decimal import Decimal
from io import BytesIO
from pathlib import Path

from PIL import Image, UnidentifiedImageError
from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from apigateway.quyen import vai_tro_cua
from m1_tai_khoan.models import KhachHang
from m2_san_pham_gia_si.models import BienThe
from m3_ban_hang.dieu_khien import (LoiDuLieu, LoiNghiepVu, LoiThieuTon, giaiPhongGiuHangCuaDon, khoaTon,
                                    lamTron, tongDeNghiConHieuLuc, tongThuCuaDon)
from m3_ban_hang.ma_chung_tu import capMa
from m3_ban_hang.models import ChiTietDonHang, DonHang, GiuHang
from m4_kho_giao_hang.models import ChiTietPhieuNhap, ChiTietPhieuXuat, PhieuNhap, PhieuXuat, VanDon
from m5_tai_chinh_cong_no.models import ButToanGhiNhan, GiaoDichThanhToan, KhoanPhaiThu
from .models import ChiTietYeuCau, DeNghiHoanTien, YeuCauHuyTra

nhat_ky = logging.getLogger('forme')
CHUA_BAN_GIAO = ('CHO_THANH_TOAN', 'SAN_SANG_XUAT', 'DANG_CHUAN_BI', 'CHO_XU_LY_NGOAI_LE', 'DA_XUAT')
DINH_DANG_ANH = {'JPEG': '.jpg', 'PNG': '.png', 'WEBP': '.webp'}


class HauBanHangCtrl:
    def __init__(self, nguoi_dung=None):
        self.nguoi_dung = nguoi_dung

    # ------------------------------------------------------------ quyền
    def _khach(self):
        if vai_tro_cua(self.nguoi_dung) != 'KHACH_HANG':
            raise PermissionDenied
        return KhachHang.objects.get(pk=self.nguoi_dung.pk)

    def _nhanVien(self):
        if vai_tro_cua(self.nguoi_dung) != 'BAN_HANG':
            raise PermissionDenied
        return self.nguoi_dung.nhan_vien

    def _donCuaKhach(self, khach, ma_don, khoa=False):
        qs = DonHang.objects.select_for_update() if khoa else DonHang.objects
        don = qs.get(ma_don=ma_don)
        if don.khach_hang_id != khach.pk:  # UC09 A1 áp dụng cho UC10
            nhat_ky.warning('UC10 từ chối: khach_hang_id=%s gửi yêu cầu cho đơn %s', khach.pk, ma_don)
            raise PermissionDenied
        return don

    # ------------------------------------------------------------ UC10 b1
    @staticmethod
    def loaiHopLe(don, luc=None):
        """UC10 b1: Hủy khi chưa bàn giao vận chuyển; Trả, Đổi khi Hoàn thành và còn trong 7 ngày (BR15, BR16)."""
        luc = luc or timezone.now()
        if don.trang_thai in CHUA_BAN_GIAO:
            return ['HUY']
        if (don.trang_thai == 'HOAN_THANH' and don.ngay_giao_thanh_cong
                and luc <= don.ngay_giao_thanh_cong + settings.BANSI['THOI_HAN_DOI_TRA']):
            return ['TRA', 'DOI']
        return []

    @staticmethod
    def _dongDaXuLy(dong):
        """Số lượng của dòng đã được xử lý trả/đổi (yêu cầu Hoàn tất, lượng chấp nhận) và yêu cầu đang mở."""
        da_xu_ly, dang_mo, da_doi = 0, False, False
        for ct in ChiTietYeuCau.objects.filter(chi_tiet_don_hang=dong).select_related('yeu_cau_huy_tra'):
            yc = ct.yeu_cau_huy_tra
            if yc.trang_thai in YeuCauHuyTra.DANG_XU_LY:
                dang_mo = True
            elif yc.trang_thai == 'HOAN_TAT':
                da_xu_ly += ct.soLuongChapNhan()
                da_doi = da_doi or (yc.loai == 'DOI' and ct.soLuongChapNhan() > 0)
        return da_xu_ly, dang_mo, da_doi

    def layFormYeuCau(self, ma_don):
        khach = self._khach()
        don = self._donCuaKhach(khach, ma_don)
        dong = []
        for ct in ChiTietDonHang.objects.filter(don_hang=don).select_related('bien_the', 'bien_the__san_pham').order_by('bien_the_id'):
            da_xu_ly, dang_mo, da_doi = self._dongDaXuLy(ct)
            thay_the = list(BienThe.objects.filter(san_pham=ct.bien_the.san_pham, trang_thai='DANG_BAN').exclude(
                pk=ct.bien_the_id).order_by('pk'))
            dong.append({'dong': ct, 'toi_da': max(ct.so_luong - da_xu_ly, 0), 'dang_mo': dang_mo,
                         'da_doi': da_doi, 'cac_bien_the_doi': thay_the})
        return {'don': don, 'loai_hop_le': self.loaiHopLe(don), 'cac_dong': dong}

    # ------------------------------------------------------------ UC10 b2–5
    @staticmethod
    def _kiemAnh(cac_anh):
        # UC10 b3: ảnh bằng chứng; kiểm nội dung bằng Pillow như UC25 (5 MiB mỗi ảnh, JPEG/PNG/WebP).
        da_kiem = []
        for anh in cac_anh:
            if anh.size > settings.GIOI_HAN_ANH_YEU_CAU:
                raise LoiDuLieu({'anh': ['Mỗi ảnh tối đa 5 MiB.']})
            du_lieu = anh.read()
            try:
                with Image.open(BytesIO(du_lieu)) as img:
                    dinh_dang = img.format
                    img.verify()
            except (UnidentifiedImageError, OSError, SyntaxError):
                raise LoiDuLieu({'anh': ['Tệp không phải ảnh JPEG, PNG hoặc WebP hợp lệ.']}) from None
            if dinh_dang not in DINH_DANG_ANH:
                raise LoiDuLieu({'anh': ['Chỉ nhận ảnh JPEG, PNG hoặc WebP.']})
            da_kiem.append((du_lieu, DINH_DANG_ANH[dinh_dang]))
        return da_kiem

    def guiYeuCau(self, ma_don, loai, ly_do, cac_dong=None, cac_anh=None):
        """UC10. cac_dong: [{'chi_tiet_id', 'so_luong', 'bien_the_doi_id'}]; khách lấy từ phiên."""
        khach = self._khach()
        ly_do = (ly_do or '').strip()
        if not ly_do:
            raise LoiDuLieu({'ly_do': ['Nhập lý do.']})
        cac_dong = [d for d in (cac_dong or []) if d.get('so_luong')]
        anh = self._kiemAnh(cac_anh or []) if loai in ('TRA', 'DOI') else []
        if loai in ('TRA', 'DOI') and not anh:
            raise LoiDuLieu({'anh': ['Đính kèm ít nhất một ảnh bằng chứng.']})
        thu_muc_moi = None
        try:
            with transaction.atomic():
                don = self._donCuaKhach(khach, ma_don, khoa=True)  # khóa đơn: kiểm số lượng còn lại tuần tự
                # b4 / A1: trạng thái đơn và thời hạn tại thời điểm gửi (TC26).
                if loai not in self.loaiHopLe(don):
                    raise LoiNghiepVu('Đơn không đủ điều kiện cho loại yêu cầu này '
                                      '(hủy chỉ trước bàn giao vận chuyển; trả, đổi trong 7 ngày kể từ giao thành công).')
                dang_mo = YeuCauHuyTra.objects.filter(don_hang=don, loai=loai, trang_thai__in=YeuCauHuyTra.DANG_XU_LY)
                if loai == 'HUY':
                    cu = dang_mo.first()
                    if cu:
                        return cu, True  # A2: gửi lặp trả mã yêu cầu đã có
                    yc = YeuCauHuyTra.objects.create(ma_yeu_cau=capMa(YeuCauHuyTra, 'ma_yeu_cau', 'YC'),
                                                     don_hang=don, loai='HUY', ly_do=ly_do[:255], trang_thai='CHO_DUYET')
                else:
                    if not cac_dong:
                        raise LoiDuLieu({'__all__': ['Chọn ít nhất một dòng hàng và số lượng.']})
                    yeu_cau_dong, loi = [], {}
                    for d in cac_dong:
                        ct = ChiTietDonHang.objects.select_related('bien_the').get(pk=d['chi_tiet_id'])
                        khoa = f"dong-{ct.pk}"
                        if ct.don_hang_id != don.pk:
                            raise PermissionDenied  # hàng không thuộc đơn
                        try:
                            so_luong = int(str(d['so_luong']).strip())
                        except ValueError:
                            so_luong = 0
                        da_xu_ly, mo, da_doi = self._dongDaXuLy(ct)
                        if so_luong <= 0:
                            loi[khoa] = ['Số lượng phải lớn hơn 0.']
                        elif mo:
                            # A2 trước: cùng dòng, cùng loại, cùng số lượng đang chờ → trả mã đã có.
                            cu = ChiTietYeuCau.objects.filter(chi_tiet_don_hang=ct, so_luong_yeu_cau=so_luong,
                                                              yeu_cau_huy_tra__in=dang_mo).first()
                            if cu and len(cac_dong) == cu.yeu_cau_huy_tra.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.count():
                                return cu.yeu_cau_huy_tra, True
                            loi[khoa] = ['Dòng này đang có yêu cầu khác chưa xử lý xong.']
                        elif so_luong > ct.so_luong - da_xu_ly:
                            loi[khoa] = [f'Tối đa {ct.so_luong - da_xu_ly} (đã mua trừ đã trả, đổi).']
                        bt_doi = None
                        if loai == 'DOI' and khoa not in loi:
                            if da_doi:
                                loi[khoa] = ['Dòng này đã đổi một lần, không đổi tiếp (BR16).']
                            else:
                                bt_doi = BienThe.objects.filter(pk=d.get('bien_the_doi_id') or 0,
                                                                san_pham_id=ct.bien_the.san_pham_id,
                                                                trang_thai='DANG_BAN').exclude(pk=ct.bien_the_id).first()
                                if bt_doi is None:
                                    loi[khoa] = ['Chọn biến thể mới cùng sản phẩm, đang bán.']
                        yeu_cau_dong.append((ct, so_luong, bt_doi))
                    if loi:
                        raise LoiDuLieu(loi)
                    yc = YeuCauHuyTra.objects.create(ma_yeu_cau=capMa(YeuCauHuyTra, 'ma_yeu_cau', 'YC'),
                                                     don_hang=don, loai=loai, ly_do=ly_do[:255], trang_thai='CHO_DUYET')
                    for ct, so_luong, bt_doi in yeu_cau_dong:
                        ChiTietYeuCau.objects.create(yeu_cau_huy_tra=yc, chi_tiet_don_hang=ct,
                                                     so_luong_yeu_cau=so_luong, bien_the_doi=bt_doi)
                    if anh:  # ảnh lưu trên đĩa, CSDL lưu đường dẫn thư mục (Bảng 5.2)
                        tuong_doi = f'yeu_cau/{yc.ma_yeu_cau}-{uuid.uuid4().hex[:8]}'
                        thu_muc_moi = Path(settings.MEDIA_ROOT) / tuong_doi
                        thu_muc_moi.mkdir(parents=True, exist_ok=False)
                        for du_lieu, duoi in anh:
                            (thu_muc_moi / f'{uuid.uuid4().hex}{duoi}').write_bytes(du_lieu)
                        yc.duong_dan_anh_bang_chung = tuong_doi
                        yc.save(update_fields=['duong_dan_anh_bang_chung'])
        except Exception:
            if thu_muc_moi is not None and thu_muc_moi.exists():
                for tep in thu_muc_moi.iterdir():
                    tep.unlink()
                thu_muc_moi.rmdir()
            raise
        nhat_ky.info('UC10 gửi yêu cầu: khach_hang_id=%s ma_don=%s ma_yeu_cau=%s loai=%s', khach.pk, ma_don,
                     yc.ma_yeu_cau, loai)
        return yc, False

    # ------------------------------------------------------------ UC14 – danh sách, chi tiết
    def layDanhSachYeuCau(self, trang_thai=None):
        self._nhanVien()
        qs = YeuCauHuyTra.objects.select_related('don_hang', 'don_hang__khach_hang').order_by('-created_at')
        if trang_thai:
            qs = qs.filter(trang_thai=trang_thai)
        return {'cac_yeu_cau': list(qs),
                'dem': {ma: YeuCauHuyTra.objects.filter(trang_thai=ma).count()
                        for ma in ('CHO_DUYET', 'CHO_NHAN_HANG', 'CHO_HOAN_TIEN')}}

    def xemYeuCau(self, ma_yeu_cau):
        # UC14 b1: yêu cầu, trạng thái đơn, các dòng, hạn đổi trả còn lại.
        self._nhanVien()
        yc = YeuCauHuyTra.objects.select_related('don_hang', 'don_hang__khach_hang', 'nguoi_xu_ly').get(ma_yeu_cau=ma_yeu_cau)
        don = yc.don_hang
        han = (don.ngay_giao_thanh_cong + settings.BANSI['THOI_HAN_DOI_TRA']) if don.ngay_giao_thanh_cong else None
        cac_dong = list(yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.select_related(
            'chi_tiet_don_hang__bien_the__san_pham', 'bien_the_doi').order_by('pk'))
        for ct in cac_dong:
            ct.da_nhan = ct.so_luong_dat + ct.so_luong_loi_sx + ct.so_luong_khong_nhan
        anh = []
        if yc.duong_dan_anh_bang_chung:
            thu_muc = Path(settings.MEDIA_ROOT) / yc.duong_dan_anh_bang_chung
            if thu_muc.is_dir():
                anh = [settings.MEDIA_URL + p.relative_to(Path(settings.MEDIA_ROOT)).as_posix()
                       for p in sorted(thu_muc.iterdir()) if p.is_file()]
        bt = ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc).order_by('pk')
        return {'yeu_cau': yc, 'don': don, 'cac_dong': cac_dong, 'han_doi_tra': han,
                'gui_trong_han': yc.kiemTraThoiHan() if yc.loai != 'HUY' else None,
                'anh': anh, 'cac_but_toan': list(bt),
                'cac_phieu_nhap': list(PhieuNhap.objects.filter(yeu_cau_huy_tra=yc).order_by('pk')),
                'cac_de_nghi': list(DeNghiHoanTien.objects.filter(yeu_cau_huy_tra=yc).order_by('-created_at')),
                'nghia_vu_hoan': self.nghiaVuHoan(yc), 'con_phai_de_nghi': self.conPhaiDeNghi(yc)}

    # ------------------------------------------------------------ nghĩa vụ hoàn (dẫn xuất, không lưu cột)
    @staticmethod
    def nghiaVuHoan(yc):
        """Nghĩa vụ hoàn đã chốt của yêu cầu: HUY = đã thu − đề nghị còn hiệu lực ngoài yêu cầu;
        TRA (và thu hồi hàng đổi) = hàng trả lại − giảm công nợ của bút toán TRA_HANG."""
        if yc.loai == 'HUY':
            if yc.don_hang.trang_thai != 'DA_HUY':
                return Decimal(0)
            return max(tongThuCuaDon(yc.don_hang) - tongDeNghiConHieuLuc(yc.don_hang, tru_yeu_cau=yc), Decimal(0))
        bt = ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='TRA_HANG').first()
        return (bt.hang_tra_lai - bt.giam_cong_no) if bt else Decimal(0)

    @classmethod
    def conPhaiDeNghi(cls, yc):
        # Phần nghĩa vụ chưa được bao phủ bởi đề nghị còn hiệu lực; không vượt Σ THU của đơn (Bảng 4.37).
        theo_yc = cls.nghiaVuHoan(yc) - tongDeNghiConHieuLuc(yc.don_hang, chi_yeu_cau=yc)
        theo_don = tongThuCuaDon(yc.don_hang) - tongDeNghiConHieuLuc(yc.don_hang)
        return max(min(theo_yc, theo_don), Decimal(0))

    @staticmethod
    def daHoan(yc):
        return GiaoDichThanhToan.objects.filter(loai='HOAN', trang_thai='THANH_CONG',
                                                de_nghi_hoan_tien__yeu_cau_huy_tra=yc).aggregate(
            s=Sum('so_tien'))['s'] or Decimal(0)

    def _lapDeNghi(self, yc, nguon, nguoi_lap):
        """Hình 3.18b tt 15: lập đề nghị cho phần chưa được đề nghị, không tạo trùng nghĩa vụ."""
        so_tien = self.conPhaiDeNghi(yc)
        if so_tien > 0 and nguoi_lap is not None:
            return DeNghiHoanTien.tao(so_tien, nguon, nguoi_lap, yc.don_hang, yc)
        return None

    def _sauChot(self, yc, nguon, nguoi_lap):
        # Hình 3.18b tt 15–17: còn nghĩa vụ → CHO_HOAN_TIEN; không → HOAN_TAT.
        if self.nghiaVuHoan(yc) > 0:
            self._lapDeNghi(yc, nguon, nguoi_lap)
            yc.chuyenTrangThai('CHO_HOAN_TIEN')
        else:
            yc.hoanTat()

    # ------------------------------------------------------------ chứng từ kho do UC14 lập
    @staticmethod
    def _phieuXuatBan(don):
        px = PhieuXuat.objects.filter(don_hang=don, loai='BAN_HANG', trang_thai='DA_XAC_NHAN').first()
        if px is None:
            raise LoiNghiepVu('Không tìm thấy phiếu xuất bán đã xác nhận của đơn.')
        return px

    @staticmethod
    def _taoLenhNhan(yc, loai, phieu_xuat_goc, nv):
        # UC14 b4, b5, A4: lệnh nhận hàng = PhieuNhap Nháp gắn phiếu xuất gốc cho kho (UC17).
        # Lượng trên lệnh: HANG_TRA lấy ChiTietYeuCau.so_luong_yeu_cau; HOAN_NHAP lấy ChiTietPhieuXuat gốc.
        return PhieuNhap.objects.create(ma_phieu=capMa(PhieuNhap, 'ma_phieu', 'PN'), loai=loai,
                                        ngay_nhap=timezone.now(), nhan_vien=nv, yeu_cau_huy_tra=yc,
                                        phieu_xuat_goc=phieu_xuat_goc, trang_thai='NHAP')

    # ------------------------------------------------------------ UC14 b2–6
    def duyetYeuCau(self, ma_yeu_cau, so_luong_duyet=None):
        """UC14 b2. so_luong_duyet: {chi_tiet_yeu_cau_id: số} chỉ dùng cho Đổi duyệt một phần (A3)."""
        nv = self._nhanVien()
        with transaction.atomic():
            yc = YeuCauHuyTra.objects.select_for_update().get(ma_yeu_cau=ma_yeu_cau)
            don = DonHang.objects.select_for_update().get(pk=yc.don_hang_id)
            if yc.trang_thai != 'CHO_DUYET':
                raise LoiNghiepVu('Yêu cầu không còn ở trạng thái Chờ duyệt.')
            if yc.loai == 'HUY':
                if don.trang_thai not in CHUA_BAN_GIAO:
                    raise LoiNghiepVu('Đơn đã bàn giao vận chuyển: không hủy được, hãy chọn Từ chối (UC14 A1, BR15).')
                yc.duyet(nv)
                if don.trang_thai == 'DA_XUAT':
                    # b4: hủy sau xuất, chưa bàn giao – kho hoàn nhập trước rồi mới hủy đơn.
                    self._taoLenhNhan(yc, 'HOAN_NHAP', self._phieuXuatBan(don), nv)
                    yc.chuyenTrangThai('CHO_NHAN_HANG')
                else:
                    # b3: hủy chưa xuất – một giao dịch: giải phóng giữ hàng và cam kết, đơn → Đã hủy.
                    giaiPhongGiuHangCuaDon(don)
                    don.huy(f'UC14 b3: duyệt yêu cầu hủy {yc.ma_yeu_cau}', nv)
                    self._sauChot(yc, 'HUY_DON', nv)  # đã thu → đề nghị, Chờ hoàn tiền (TC11)
            else:
                # b5, b6: không xét lại hạn 7 ngày khi duyệt (TC26).
                if not yc.kiemTraThoiHan():
                    raise LoiNghiepVu('Yêu cầu được gửi sau hạn đổi trả.')
                px = self._phieuXuatBan(don)
                gia_von_goc = {c.bien_the_id: c.gia_von_don_vi for c in ChiTietPhieuXuat.objects.filter(phieu_xuat=px)}
                cac_dong = list(yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.select_for_update().select_related(
                    'chi_tiet_don_hang').order_by('pk'))
                for ct in cac_dong:  # giá vốn gốc cố định từ phiếu xuất gốc (BR10, docs/05 5.6)
                    ct.gia_von_don_vi = gia_von_goc[ct.chi_tiet_don_hang.bien_the_id]
                    if yc.loai == 'DOI' and so_luong_duyet and ct.pk in so_luong_duyet:
                        sl = so_luong_duyet[ct.pk]
                        if not 0 < sl <= ct.so_luong_yeu_cau:
                            raise LoiDuLieu({f'duyet-{ct.pk}': [f'Từ 1 đến {ct.so_luong_yeu_cau}.']})
                        ct.so_luong_yeu_cau = sl  # A3: duyệt một phần, phần còn lại không giữ hàng thay thế
                    ct.save(update_fields=['gia_von_don_vi', 'so_luong_yeu_cau'])
                if yc.loai == 'DOI':
                    self._giuHangThayThe(yc, cac_dong)  # b6: GiuHang gắn yêu cầu, không hạn giữ
                yc.duyet(nv)
                self._taoLenhNhan(yc, 'HANG_TRA', px, nv)
                yc.chuyenTrangThai('CHO_NHAN_HANG')
        nhat_ky.info('UC14 duyệt: nhan_vien_id=%s ma_yeu_cau=%s -> %s', nv.pk, ma_yeu_cau, yc.trang_thai)
        return yc

    @staticmethod
    def _giuHangThayThe(yc, cac_dong):
        can = {}
        for ct in cac_dong:
            if ct.so_luong_yeu_cau > 0:
                can[ct.bien_the_doi_id] = can.get(ct.bien_the_doi_id, 0) + ct.so_luong_yeu_cau
        ton = khoaTon(sorted(can))
        thieu = []
        for bt_id, sl in sorted(can.items()):
            t = ton.get(bt_id)
            if t is None or not t.giu(sl):
                thieu.append((BienThe.objects.get(pk=bt_id).sku, t.tonKhaDung() if t else 0, sl))
                continue
            GiuHang.objects.create(yeu_cau_huy_tra=yc, bien_the_id=bt_id, so_luong=sl, trang_thai='DANG_GIU',
                                   het_han_luc=None)
        if thieu:
            # A3: không đủ tồn để giữ → NV đề nghị khách chuyển sang trả hàng hoặc duyệt một phần.
            exc = LoiThieuTon(thieu)
            exc.args = (str(exc) + ' Hãy đề nghị khách chuyển sang trả hàng hoặc duyệt một phần (UC14 A3).',)
            raise exc

    @staticmethod
    def _giaiPhongHangThayThe(yc):
        cac_giu = list(GiuHang.objects.select_for_update().filter(yeu_cau_huy_tra=yc, trang_thai='DANG_GIU').order_by('bien_the_id'))
        ton = khoaTon([g.bien_the_id for g in cac_giu])
        for g in cac_giu:
            ton[g.bien_the_id].giaiPhong(g.so_luong)
            g.giaiPhong()

    def tuChoiYeuCau(self, ma_yeu_cau, ly_do):
        # UC14 A1. Không có cột lý do từ chối (Bảng 5.x): ghi vào lịch sử đơn và nhật ký (docs/07 7.6).
        nv = self._nhanVien()
        if not (ly_do or '').strip():
            raise LoiDuLieu({'ly_do': ['Nhập lý do từ chối.']})
        with transaction.atomic():
            yc = YeuCauHuyTra.objects.select_for_update().get(ma_yeu_cau=ma_yeu_cau)
            if yc.trang_thai != 'CHO_DUYET':
                raise LoiNghiepVu('Chỉ từ chối yêu cầu đang Chờ duyệt.')
            yc.nguoi_xu_ly = nv
            yc.save(update_fields=['nguoi_xu_ly'])
            yc.tuChoi(ly_do)
            yc.don_hang.ghiGhiChuNgoaiLe(f'UC14 A1: từ chối yêu cầu {yc.ma_yeu_cau} – {ly_do.strip()}', nv)
        nhat_ky.info('UC14 từ chối: nhan_vien_id=%s ma_yeu_cau=%s', nv.pk, ma_yeu_cau)
        return yc

    def chuyenSangTra(self, ma_yeu_cau):
        # UC14 A3: khách đồng ý chuyển đổi → trả; giải phóng hàng thay thế đã giữ rồi xử lý như b5.
        nv = self._nhanVien()
        with transaction.atomic():
            yc = YeuCauHuyTra.objects.select_for_update().get(ma_yeu_cau=ma_yeu_cau)
            if yc.loai != 'DOI' or yc.trang_thai not in ('CHO_DUYET', 'CHO_NHAN_HANG', 'DA_KIEM_HANG'):
                raise LoiNghiepVu('Chỉ chuyển yêu cầu Đổi chưa chốt sang Trả.')
            if ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='DOI_HANG').exists():
                raise LoiNghiepVu('Yêu cầu đổi đã chốt, không chuyển được.')
            self._giaiPhongHangThayThe(yc)
            yc.loai = 'TRA'
            yc.save(update_fields=['loai'])
            yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.update(bien_the_doi=None)
            if yc.trang_thai == 'DA_KIEM_HANG':
                self._chot(yc, nv)
        nhat_ky.info('UC14 A3 chuyển sang trả: nhan_vien_id=%s ma_yeu_cau=%s', nv.pk, ma_yeu_cau)
        return yc

    def dongPhanThieu(self, ma_yeu_cau):
        # UC14 A5: khách không gửi tiếp trong 7 ngày → phần chưa nhận coi như không trả/đổi; chốt phần đã kiểm.
        nv = self._nhanVien()
        with transaction.atomic():
            yc = YeuCauHuyTra.objects.select_for_update().get(ma_yeu_cau=ma_yeu_cau)
            if yc.loai not in ('TRA', 'DOI') or yc.trang_thai != 'CHO_NHAN_HANG':
                raise LoiNghiepVu('Đóng phần thiếu chỉ áp dụng cho yêu cầu trả, đổi đang Chờ nhận hàng.')
            moc = PhieuNhap.objects.filter(yeu_cau_huy_tra=yc, trang_thai='DA_XAC_NHAN').order_by(
                '-ngay_xac_nhan').values_list('ngay_xac_nhan', flat=True).first() or yc.created_at
            if timezone.now() < moc + settings.BANSI['THOI_HAN_DOI_TRA']:
                han = timezone.localtime(moc + settings.BANSI['THOI_HAN_DOI_TRA'])
                raise LoiNghiepVu(f'Chưa đủ 7 ngày khách không gửi tiếp (được đóng từ {han:%H:%M %d/%m/%Y}).')
            yc.chuyenTrangThai('DA_KIEM_HANG')
            ket_qua = self._chot(yc, nv)
        nhat_ky.info('UC14 A5 đóng phần thiếu: nhan_vien_id=%s ma_yeu_cau=%s', nv.pk, ma_yeu_cau)
        return ket_qua

    def chotYeuCau(self, ma_yeu_cau):
        # Hình 3.18b: NV bấm chốt (hoặc chốt lại) – lặp lại trả kết quả đã lưu (TC31).
        nv = self._nhanVien()
        with transaction.atomic():
            yc = YeuCauHuyTra.objects.select_for_update().get(ma_yeu_cau=ma_yeu_cau)
            return self._chot(yc, nv)

    # ------------------------------------------------------------ điểm nối từ KhoCtrl (UC17 b6)
    def ketQuaKiemNhan(self, phieu_nhap_id):
        with transaction.atomic():
            pn = PhieuNhap.objects.select_for_update().get(pk=phieu_nhap_id)
            if pn.yeu_cau_huy_tra_id is None or pn.trang_thai != 'DA_XAC_NHAN':
                return None  # hàng hoàn giao thất bại (UC13 A3) không có yêu cầu
            yc = YeuCauHuyTra.objects.select_for_update().get(pk=pn.yeu_cau_huy_tra_id)
            nguoi = yc.nguoi_xu_ly
            if yc.loai == 'HUY' and yc.trang_thai == 'CHO_NHAN_HANG':
                if self._daNhanDuTheoPhieuXuat(yc, pn.phieu_xuat_goc):
                    yc.chuyenTrangThai('DA_KIEM_HANG')
                    return self._chot(yc, nguoi)
            elif yc.trang_thai == 'DANG_GIAO_DOI' and pn.loai == 'HOAN_NHAP':
                if self._daNhanDuTheoPhieuXuat(yc, pn.phieu_xuat_goc):
                    return self._chotThuHoiDoi(yc, pn.phieu_xuat_goc, nguoi)
            elif yc.loai in ('TRA', 'DOI') and yc.trang_thai == 'CHO_NHAN_HANG':
                if all(ct.so_luong_dat + ct.so_luong_loi_sx + ct.so_luong_khong_nhan >= ct.so_luong_yeu_cau
                       for ct in yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.all()):
                    yc.chuyenTrangThai('DA_KIEM_HANG')
                    return self._chot(yc, nguoi)
            return {'yeu_cau': yc, 'da_chot': False}  # A5: nhận một phần, chưa chốt (TC31 đợt đầu)

    @staticmethod
    def _daNhanDuTheoPhieuXuat(yc, phieu_xuat_goc):
        # Hủy sau xuất, thu hồi hàng đổi: phải xử lý TOÀN BỘ lượng đã xuất (UC14 b7a), không đóng thiếu.
        can = dict(ChiTietPhieuXuat.objects.filter(phieu_xuat=phieu_xuat_goc).values_list('bien_the_id').annotate(
            s=Sum('so_luong')))
        da = {}
        for c in ChiTietPhieuNhap.objects.filter(phieu_nhap__yeu_cau_huy_tra=yc, phieu_nhap__phieu_xuat_goc=phieu_xuat_goc,
                                                 phieu_nhap__trang_thai='DA_XAC_NHAN'):
            da[c.bien_the_id] = da.get(c.bien_the_id, 0) + c.so_luong + c.so_luong_loi + c.so_luong_khong_nhan
        return all(da.get(bt, 0) >= sl for bt, sl in can.items())

    # ------------------------------------------------------------ chốt một lần (Hình 3.18b)
    def _chot(self, yc, nguoi):
        """Đã khóa yc trong transaction của caller. Trả dict kết quả; lặp lại trả kết quả đã lưu."""
        don = DonHang.objects.select_for_update().get(pk=yc.don_hang_id)
        if yc.trang_thai != 'DA_KIEM_HANG':
            return {'yeu_cau': yc, 'da_chot': yc.trang_thai not in ('CHO_NHAN_HANG', 'CHO_DUYET', 'DA_DUYET')}
        if yc.loai == 'HUY':
            # b4: kho đã hoàn nhập toàn bộ → giải phóng cam kết (dẫn xuất), đơn DA_XUAT → DA_HUY.
            don.huy(f'UC14 b4: kho đã hoàn nhập, duyệt hủy {yc.ma_yeu_cau}', nguoi)
            self._sauChot(yc, 'HUY_DON', nguoi)
            return {'yeu_cau': yc, 'da_chot': True}
        cac_dong = list(yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.select_related('chi_tiet_don_hang').order_by('pk'))
        if any(ct.gia_von_don_vi is None for ct in cac_dong):
            raise LoiNghiepVu('Thiếu giá vốn gốc trên dòng yêu cầu (docs/05 5.6).')
        if sum(ct.soLuongChapNhan() for ct in cac_dong) == 0:
            # A2 / tt 10: toàn bộ không chấp nhận → Từ chối, hàng gửi trả khách; đổi: giải phóng hàng thay thế.
            self._giaiPhongHangThayThe(yc)
            yc.tuChoi()
            return {'yeu_cau': yc, 'da_chot': True}
        if yc.loai == 'TRA':
            return self._chotTra(yc, don, cac_dong, nguoi)
        return self._chotDoi(yc, don, cac_dong, nguoi)

    @staticmethod
    def _giamCongNo(don, gia_tri):
        # Hình 3.18b tt 12–14: mua chịu giảm min(giá trị trả, số dư trước); trả trước giảm 0.
        if don.hinh_thuc_tt != 'MUA_CHIU':
            return Decimal(0)
        kpt = KhoanPhaiThu.objects.select_for_update().filter(don_hang=don).first()
        if kpt is None:
            return Decimal(0)
        giam = min(gia_tri, kpt.so_du)
        kpt.so_du -= giam
        if kpt.so_du == 0:
            kpt.trang_thai = 'TAT_TOAN'  # Hình 3.16: [số dư = 0]
        kpt.save(update_fields=['so_du', 'trang_thai'])
        return giam

    def _chotTra(self, yc, don, cac_dong, nguoi):
        # UC14 b5, BR16 bước (1): TRA_HANG đảo doanh thu và giá vốn cho cả Đạt và Lỗi SX (lũy kế).
        if ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='TRA_HANG').exists():
            return {'yeu_cau': yc, 'da_chot': True}  # break [đã chốt]
        gia_tri = yc.tinhGiaTriTra(cac_dong)
        gia_von_dao = sum((ct.giaTriGiaVonDao() for ct in cac_dong), Decimal(0))
        giam = self._giamCongNo(don, gia_tri)
        ButToanGhiNhan.objects.create(don_hang=don, yeu_cau_huy_tra=yc, loai='TRA_HANG',
                                      ngay_ghi_nhan=timezone.localdate(), doanh_thu=0, chiet_khau=0,
                                      hang_tra_lai=gia_tri, gia_von=-gia_von_dao, giam_cong_no=giam)
        # Tồn phần Đạt và HANG_HONG phần Lỗi SX đã ghi theo từng phiếu ở UC17 – không ghi lại.
        self._sauChot(yc, 'TRA_HANG', nguoi)
        nhat_ky.info('UC14 chốt TRA_HANG: ma_yeu_cau=%s gia_tri=%s giam_no=%s', yc.ma_yeu_cau, gia_tri, giam)
        return {'yeu_cau': yc, 'da_chot': True, 'gia_tri_tra': gia_tri, 'giam_cong_no': giam,
                'nghia_vu_hoan': gia_tri - giam}

    def _chotDoi(self, yc, don, cac_dong, nguoi):
        # UC14 b6, Bảng 5.12: xuất đổi theo giá vốn bình quân hiện tại, DOI_HANG = Σ(giá vốn mới − giá vốn gốc).
        if ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='DOI_HANG').exists():
            return {'yeu_cau': yc, 'da_chot': True}
        can = {}
        for ct in cac_dong:
            if ct.soLuongChapNhan() > 0:
                can[ct.bien_the_doi_id] = can.get(ct.bien_the_doi_id, 0) + ct.soLuongChapNhan()
        # Phần không chấp nhận / thiếu đã đóng không được đổi: giải phóng giữ cũ rồi giữ đúng lượng chấp nhận (bản ghi mới).
        self._giaiPhongHangThayThe(yc)
        ton = khoaTon(sorted(can))
        px = PhieuXuat.objects.create(ma_phieu=capMa(PhieuXuat, 'ma_phieu', 'PX'), loai='DOI_HANG',
                                      yeu_cau_huy_tra=yc, ngay_xuat=timezone.now(), tong_gia_von=0,
                                      nhan_vien=nguoi, trang_thai='DA_XAC_NHAN', ngay_xac_nhan=timezone.now())
        gia_von_moi, tong = {}, Decimal(0)
        for bt_id, sl in sorted(can.items()):
            t = ton.get(bt_id)
            if t is None or not t.giu(sl):
                raise LoiThieuTon([(BienThe.objects.get(pk=bt_id).sku, t.tonKhaDung() if t else 0, sl)])
            giu = GiuHang.objects.create(yeu_cau_huy_tra=yc, bien_the_id=bt_id, so_luong=sl,
                                         trang_thai='DANG_GIU', het_han_luc=None)
            gia_von_moi[bt_id] = t.xuat(sl)  # Bảng 4.14: giảm tồn thực tế, tồn đã giữ; trả giá vốn
            giu.xacNhanXuat()
            ChiTietPhieuXuat.objects.create(phieu_xuat=px, bien_the_id=bt_id, so_luong=sl,
                                            gia_von_don_vi=gia_von_moi[bt_id])
            tong += gia_von_moi[bt_id] * sl
        px.tong_gia_von = lamTron(tong)
        px.save(update_fields=['tong_gia_von'])
        chenh = sum((ct.soLuongChapNhan() * (gia_von_moi[ct.bien_the_doi_id] - ct.gia_von_don_vi)
                     for ct in cac_dong if ct.soLuongChapNhan() > 0), Decimal(0))
        ButToanGhiNhan.objects.create(don_hang=don, yeu_cau_huy_tra=yc, loai='DOI_HANG',
                                      ngay_ghi_nhan=timezone.localdate(), doanh_thu=0, chiet_khau=0,
                                      hang_tra_lai=0, gia_von=lamTron(chenh), giam_cong_no=0)
        # Lập vận đơn đổi (BR12: gắn yêu cầu, không phải vận đơn chính); bàn giao/giao do GiaoHangCtrl (UC13).
        VanDon.objects.create(ma_van_don=capMa(VanDon, 'ma_van_don', 'VD'), yeu_cau_huy_tra=yc,
                              don_vi_van_chuyen='Vận chuyển giả lập', trang_thai='DA_TAO')
        yc.chuyenTrangThai('DANG_GIAO_DOI')
        nhat_ky.info('UC14 chốt DOI_HANG: ma_yeu_cau=%s gia_von=%s', yc.ma_yeu_cau, lamTron(chenh))
        return {'yeu_cau': yc, 'da_chot': True, 'phieu_xuat': px, 'gia_von_doi': lamTron(chenh)}

    # ------------------------------------------------------------ điểm nối từ GiaoHangCtrl (UC14 b6, A4)
    def ketQuaGiaoDoi(self, yeu_cau_id, thanh_cong):
        with transaction.atomic():
            yc = YeuCauHuyTra.objects.select_for_update().get(pk=yeu_cau_id)
            if yc.trang_thai != 'DANG_GIAO_DOI':
                return yc
            px = PhieuXuat.objects.get(yeu_cau_huy_tra=yc, loai='DOI_HANG')
            if thanh_cong:
                yc.hoanTat()  # TC32: giao đổi thành công không ghi TRA_HANG
            elif not PhieuNhap.objects.filter(yeu_cau_huy_tra=yc, loai='HOAN_NHAP', phieu_xuat_goc=px).exists():
                # A4 khách không nhận: lệnh HOAN_NHAP theo phiếu xuất đổi; giữ Đang giao hàng đổi chờ thu hồi.
                self._taoLenhNhan(yc, 'HOAN_NHAP', px, yc.nguoi_xu_ly)
        return yc

    def _chotThuHoiDoi(self, yc, px_doi, nguoi):
        # UC14 A4, Bảng 5.12 dòng 3–4: TRA_HANG một lần; hàng trả lại = giá trị lượng đổi; giá vốn đảo = −giá vốn xuất đổi.
        if ButToanGhiNhan.objects.filter(yeu_cau_huy_tra=yc, loai='TRA_HANG').exists():
            return {'yeu_cau': yc, 'da_chot': True}
        don = DonHang.objects.select_for_update().get(pk=yc.don_hang_id)
        cac_dong = list(yc.ref_chi_tiet_yeu_cau_yeu_cau_huy_tra.select_related('chi_tiet_don_hang').order_by('pk'))
        gia_tri = yc.tinhGiaTriTra(cac_dong)
        gia_von_dao = lamTron(sum((c.so_luong * c.gia_von_don_vi
                                   for c in ChiTietPhieuXuat.objects.filter(phieu_xuat=px_doi)), Decimal(0)))
        giam = self._giamCongNo(don, gia_tri)
        ButToanGhiNhan.objects.create(don_hang=don, yeu_cau_huy_tra=yc, loai='TRA_HANG',
                                      ngay_ghi_nhan=timezone.localdate(), doanh_thu=0, chiet_khau=0,
                                      hang_tra_lai=gia_tri, gia_von=-gia_von_dao, giam_cong_no=giam)
        self._sauChot(yc, 'DOI_HANG', nguoi)
        return {'yeu_cau': yc, 'da_chot': True, 'gia_tri_tra': gia_tri, 'giam_cong_no': giam}

    # ------------------------------------------------------------ đề nghị hoàn và hoàn tất
    def lapDeNghiHoanTien(self, ma_yeu_cau, so_tien):
        # UC14 b7: đề nghị trước bị Từ chối → lập lại, không tạo thêm nghĩa vụ hoàn (BR16).
        nv = self._nhanVien()
        with transaction.atomic():
            yc = YeuCauHuyTra.objects.select_for_update().get(ma_yeu_cau=ma_yeu_cau)
            DonHang.objects.select_for_update().get(pk=yc.don_hang_id)  # khóa đơn khi lập đề nghị (Bảng 4.37)
            if yc.trang_thai != 'CHO_HOAN_TIEN':
                raise LoiNghiepVu('Chỉ lập đề nghị cho yêu cầu đang Chờ hoàn tiền.')
            con = self.conPhaiDeNghi(yc)
            if so_tien is None or so_tien <= 0:
                raise LoiDuLieu({'so_tien': ['Số tiền phải lớn hơn 0.']})
            if so_tien > con:
                raise LoiDuLieu({'so_tien': [f'Vượt phần nghĩa vụ chưa được đề nghị ({con:,.0f} đ).'.replace(',', '.')]})
            nguon = {'HUY': 'HUY_DON', 'TRA': 'TRA_HANG', 'DOI': 'DOI_HANG'}[yc.loai]
            dn = DeNghiHoanTien.tao(so_tien, nguon, nv, yc.don_hang, yc)
        return dn

    def kiemTraHoanTat(self, yeu_cau_id):
        """UC14 b7 (c): Σ HOAN Thành công của đề nghị thuộc yêu cầu = nghĩa vụ đã chốt → Hoàn tất."""
        with transaction.atomic():
            yc = YeuCauHuyTra.objects.select_for_update().get(pk=yeu_cau_id)
            if yc.trang_thai == 'CHO_HOAN_TIEN' and self.daHoan(yc) >= self.nghiaVuHoan(yc):
                yc.hoanTat()
        return yc
