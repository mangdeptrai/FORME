"""BaoCaoCtrl: UC23.1–UC23.4 (M7) – chỉ đọc dữ liệu, không ghi bảng nào (Bảng 1.3 M7).

Tên phương thức theo Hình 3.21 (UC23.4): lapBaoCao (tt2) -> xuLyLapBaoCao (tt3) -> layDuLieuBaoCao (tt4–7)
-> kiemTraDuLieu (tt8) -> tinhDoanhThuVaLoiNhuan (tt9); xuatBaoCao (tt17) -> taoFileBaoCao (tt18). Ba báo cáo UC23.1–23.3
dùng cùng khung lapBaoCao/xuatBaoCao (Bảng 2.29 b1, b5, b6).
"""
from calendar import monthrange
from datetime import date, datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.core.exceptions import PermissionDenied
from django.db.models import Count as models_count, Q, Sum
from django.utils import timezone

from apigateway.quyen import vai_tro_cua

LOAI_BAO_CAO = {
    'doanh-thu': 'Báo cáo doanh thu',
    'cong-no': 'Báo cáo công nợ',
    'ton-kho': 'Báo cáo tồn kho',
    'ket-qua-kinh-doanh': 'Báo cáo kết quả kinh doanh',
}
NHOM_DOANH_THU = {'ngay': 'Ngày', 'thang': 'Tháng', 'hang': 'Hạng khách', 'san_pham': 'Sản phẩm',
                  'danh_muc': 'Danh mục'}
GHI_CHU_TOAN_DN = 'chỉ tính cho toàn doanh nghiệp'
# Người soát chốt 7.1-7.2-dong câu 1: chiết khấu theo dòng, không phân bổ phần lệch làm tròn.
GHI_CHU_THEO_DONG = ('Chiết khấu tính theo từng dòng (UC23.1); tổng có thể lệch vài đồng do làm tròn so với báo cáo '
                     'theo ngày/tháng lấy từ sổ ghi nhận')


class LoiBaoCao(Exception):
    pass


def _dong(*cac_o):
    # Một dòng bảng: danh sách ô {'v': giá trị, 'k': kiểu} (chu, so, tien, ngay) – dùng chung màn hình và tệp xuất.
    return [{'v': v, 'k': k} for v, k in cac_o]


def _lam_tron(so):
    return Decimal(so).quantize(Decimal(1), rounding=ROUND_HALF_UP)


def _dau_ngay(ngay):
    return timezone.make_aware(datetime.combine(ngay, time.min))


class BaoCaoCtrl:
    def __init__(self, nguoi_dung):
        self.nguoi_dung = nguoi_dung

    def _quyen(self):
        # UC23, UC23.4 tác nhân: Kế toán; Quản trị viên được xem (docs/03 phân quyền M7).
        if vai_tro_cua(self.nguoi_dung) not in ('KE_TOAN', 'QUAN_TRI'):
            raise PermissionDenied

    # ------------------------------------------------------------------ Hình 3.21 tt2–12
    def lapBaoCao(self, loai, thamSo):
        # UC23 b1, Hình 3.21 tt2 lapBaoCao(tuNgay, denNgay): người dùng chọn loại, kỳ hoặc ngày chốt và bộ lọc.
        self._quyen()
        if loai not in LOAI_BAO_CAO:
            raise LoiBaoCao('Loại báo cáo không hợp lệ.')
        return self.xuLyLapBaoCao(loai, thamSo)

    def xuLyLapBaoCao(self, loai, thamSo):
        # Hình 3.21 tt3–9: lấy dữ liệu, kiểm tra (A2), tính chỉ tiêu.
        du_lieu = self.layDuLieuBaoCao(loai, thamSo)
        self.kiemTraDuLieu(du_lieu)
        if loai == 'ket-qua-kinh-doanh':
            self.tinhDoanhThuVaLoiNhuan(du_lieu)
        du_lieu.update(loai=loai, tieu_de=LOAI_BAO_CAO[loai], lap_luc=timezone.now())
        return du_lieu

    def layDuLieuBaoCao(self, loai, t):
        # Hình 3.21 tt4–7: truy vấn chỉ đọc theo nguồn RPN3 chỉ định cho từng báo cáo.
        if loai == 'doanh-thu':
            return self._doanhThu(t['tu_ngay'], t['den_ngay'], t.get('nhom') or 'ngay', t.get('danh_muc'))
        if loai == 'cong-no':
            return self._congNo(t['ngay_chot'], t.get('khach_hang'))
        if loai == 'ton-kho':
            return self._tonKho(t['ngay_chot'], t.get('danh_muc'))
        return self._ketQuaKinhDoanh(t['loai_ky'], t['nam'], t.get('so_ky'), t.get('khach_hang'), t.get('danh_muc'))

    def kiemTraDuLieu(self, du_lieu):
        # Hình 3.21 tt8: UC23 A2 (công nợ cần đối soát), UC23.4 A2 (đơn Hoàn thành thiếu phiếu xuất) – các cảnh báo
        # đã gắn khi lấy dữ liệu; A1: không có dữ liệu thì các chỉ tiêu bằng 0 (không coi là lỗi).
        du_lieu.setdefault('canh_bao', [])
        return not du_lieu['canh_bao']

    # ------------------------------------------------------------------ UC23.1 Doanh thu
    @staticmethod
    def _butToanTrongKy(tu, den):
        from m5_tai_chinh_cong_no.models import ButToanGhiNhan
        return ButToanGhiNhan.objects.filter(ngay_ghi_nhan__gte=tu, ngay_ghi_nhan__lte=den)

    @classmethod
    def _theoDong(cls, tu, den, danh_muc=None):
        # UC23.1 b2 theo sản phẩm/danh mục: dòng của các đơn có bút toán BAN_HANG trong kỳ (doanh thu = số lượng ×
        # đơn giá, chiết khấu = doanh thu dòng × tỷ lệ chiết khấu của đơn), giá vốn từ ChiTietPhieuXuat của đơn,
        # hàng trả từ ChiTietYeuCau của yêu cầu có bút toán TRA_HANG trong kỳ; không cộng tổng cả đơn cho từng SP.
        from m3_ban_hang.models import ChiTietDonHang
        from m4_kho_giao_hang.models import ChiTietPhieuXuat
        from m6_hau_ban_hang.models import ChiTietYeuCau
        bt = cls._butToanTrongKy(tu, den)
        don_ids = list(bt.filter(loai='BAN_HANG').values_list('don_hang_id', flat=True))
        yc_ids = list(bt.filter(loai='TRA_HANG').values_list('yeu_cau_huy_tra_id', flat=True))
        ket_qua = {}

        def muc(sp):
            return ket_qua.setdefault(sp.pk, {'san_pham': sp, 'doanh_thu': Decimal(0), 'chiet_khau': Decimal(0),
                                              'hang_tra_lai': Decimal(0), 'gia_von': Decimal(0)})
        loc = Q(bien_the__san_pham__danh_muc_id=danh_muc) if danh_muc else Q()
        for d in (ChiTietDonHang.objects.filter(loc, don_hang_id__in=don_ids)
                  .select_related('don_hang', 'bien_the__san_pham__danh_muc')):
            m = muc(d.bien_the.san_pham)
            m['doanh_thu'] += d.so_luong * d.don_gia_si
            m['chiet_khau'] += _lam_tron(d.so_luong * d.don_gia_si * d.don_hang.ty_le_chiet_khau / 100)
        for x in (ChiTietPhieuXuat.objects.filter(loc, phieu_xuat__don_hang_id__in=don_ids,
                                                 phieu_xuat__loai='BAN_HANG', phieu_xuat__trang_thai='DA_XAC_NHAN')
                  .select_related('bien_the__san_pham__danh_muc')):
            muc(x.bien_the.san_pham)['gia_von'] += x.so_luong * x.gia_von_don_vi
        loc_yc = (Q(chi_tiet_don_hang__bien_the__san_pham__danh_muc_id=danh_muc) if danh_muc else Q())
        for c in (ChiTietYeuCau.objects.filter(loc_yc, yeu_cau_huy_tra_id__in=yc_ids)
                  .select_related('chi_tiet_don_hang__don_hang', 'chi_tiet_don_hang__bien_the__san_pham__danh_muc')):
            dong = c.chi_tiet_don_hang
            muc(dong.bien_the.san_pham)['hang_tra_lai'] += _lam_tron(
                c.soLuongChapNhan() * dong.don_gia_si * (100 - dong.don_hang.ty_le_chiet_khau) / 100)
        for m in ket_qua.values():
            m['gia_von'] = _lam_tron(m['gia_von'])
            m['doanh_thu_thuan'] = m['doanh_thu'] - m['chiet_khau'] - m['hang_tra_lai']
        return list(ket_qua.values())

    def _doanhThu(self, tu, den, nhom, danh_muc=None):
        if tu > den:
            raise LoiBaoCao('Từ ngày phải trước hoặc bằng đến ngày.')
        tong = {'doanh_thu': Decimal(0), 'chiet_khau': Decimal(0), 'hang_tra_lai': Decimal(0),
                'doanh_thu_thuan': Decimal(0), 'gia_von': Decimal(0)}
        theo_dong = nhom in ('san_pham', 'danh_muc')
        nhom_lai = {}
        if theo_dong:
            for m in self._theoDong(tu, den, danh_muc):
                sp = m['san_pham']
                khoa = sp.danh_muc.ten_danh_muc if nhom == 'danh_muc' else f'{sp.ma_san_pham} – {sp.ten_san_pham}'
                g = nhom_lai.setdefault(khoa, dict.fromkeys(tong, Decimal(0)))
                for k in tong:
                    g[k] += m[k]
        else:
            # UC23.1 b2 theo ngày, tháng, hạng khách: lấy từ ButToanGhiNhan.
            for b in self._butToanTrongKy(tu, den).select_related('don_hang'):
                khoa = (b.ngay_ghi_nhan if nhom == 'ngay' else f'{b.ngay_ghi_nhan:%m/%Y}' if nhom == 'thang'
                        else b.don_hang.ma_hang_ap_dung)
                g = nhom_lai.setdefault(khoa, dict.fromkeys(tong, Decimal(0)))
                g['doanh_thu'] += b.doanh_thu
                g['chiet_khau'] += b.chiet_khau
                g['hang_tra_lai'] += b.hang_tra_lai
                g['gia_von'] += b.gia_von
                g['doanh_thu_thuan'] += b.doanh_thu - b.chiet_khau - b.hang_tra_lai
        cot = [NHOM_DOANH_THU[nhom], 'Doanh thu', 'Chiết khấu', 'Hàng bán bị trả lại', 'Doanh thu thuần']
        cot.append('Giá vốn xuất bán' if theo_dong else 'Giá vốn')
        dong, bieu_do = [], []
        for khoa in sorted(nhom_lai, key=str):
            g = nhom_lai[khoa]
            for k in tong:
                tong[k] += g[k]
            dong.append(_dong((khoa, 'ngay' if nhom == 'ngay' else 'chu'), (g['doanh_thu'], 'tien'),
                              (g['chiet_khau'], 'tien'), (g['hang_tra_lai'], 'tien'),
                              (g['doanh_thu_thuan'], 'tien'), (g['gia_von'], 'tien')))
            bieu_do.append((str(khoa) if nhom != 'ngay' else f'{khoa:%d/%m/%Y}', g['doanh_thu_thuan']))
        return {'tham_so_mo_ta': f'Kỳ {tu:%d/%m/%Y} – {den:%d/%m/%Y}, theo {NHOM_DOANH_THU[nhom].lower()}',
                'cot': cot, 'dong': dong,
                'tong': _dong(('Tổng cộng', 'chu'), (tong['doanh_thu'], 'tien'), (tong['chiet_khau'], 'tien'),
                              (tong['hang_tra_lai'], 'tien'), (tong['doanh_thu_thuan'], 'tien'),
                              (tong['gia_von'], 'tien')),
                'so_lieu': tong, 'bieu_do': self._bieuDo(bieu_do, 'Doanh thu thuần'),
                'ghi_chu': [GHI_CHU_THEO_DONG] if theo_dong else [], 'canh_bao': []}

    @staticmethod
    def _bieuDo(cap, nhan):
        # UC23 b5 "bảng, biểu đồ": thanh ngang do máy chủ tính tỉ lệ (không dùng JavaScript, docs/08).
        lon = max((abs(v) for _, v in cap), default=0)
        return {'nhan': nhan, 'cot': [{'nhan': k, 'v': v, 'ty_le': int(abs(v) * 100 / lon) if lon else 0}
                                      for k, v in cap]}

    # ------------------------------------------------------------------ UC23.2 Công nợ tại ngày chốt D
    def _congNo(self, d, khach=None):
        from m5_tai_chinh_cong_no.models import ButToanGhiNhan, GiaoDichThanhToan, KhoanPhaiThu
        het_d = _dau_ngay(d + timedelta(days=1))
        cac_khoan = (KhoanPhaiThu.objects.filter(ngay_ghi_nhan__lte=d).select_related('khach_hang', 'don_hang')
                     .order_by('khach_hang__ten_cua_hang', 'ngay_den_han', 'pk'))
        if khach:
            cac_khoan = cac_khoan.filter(khach_hang_id=khach)
        dong, theo_khach, tong, qua_han = [], {}, Decimal(0), Decimal(0)
        for k in cac_khoan:
            # Bảng 5.14 / UC23.2 b3: số dư(D) = gốc − Σ THU Thành công có thời điểm ≤ D của chính khoản −
            # Σ giam_cong_no của TRA_HANG của đúng đơn sinh ra khoản, có ngày ≤ D; không âm.
            thu = (GiaoDichThanhToan.objects.filter(khoan_phai_thu=k, loai='THU', trang_thai='THANH_CONG',
                                                    thoi_diem__lt=het_d).aggregate(t=Sum('so_tien'))['t'] or 0)
            giam = (ButToanGhiNhan.objects.filter(don_hang_id=k.don_hang_id, loai='TRA_HANG', ngay_ghi_nhan__lte=d)
                    .aggregate(t=Sum('giam_cong_no'))['t'] or 0)
            so_du = max(Decimal(0), k.so_tien_goc - thu - giam)
            tuoi = (d - k.ngay_den_han).days  # Tuổi nợ theo ngày đến hạn so với D.
            tong += so_du
            if tuoi > 0:
                qua_han += so_du  # Cùng điều kiện cột "Quá hạn N ngày" (UC24 b2 nợ quá hạn).
            g = theo_khach.setdefault(k.khach_hang_id, {'khach': k.khach_hang, 'so_du': Decimal(0),
                                                        'so_du_luu': Decimal(0)})
            g['so_du'] += so_du
            g['so_du_luu'] += k.so_du
            dong.append(_dong((k.khach_hang.ten_cua_hang, 'chu'), (k.don_hang.ma_don, 'chu'),
                              (k.ngay_ghi_nhan, 'ngay'), (k.ngay_den_han, 'ngay'), (k.so_tien_goc, 'tien'),
                              (thu, 'tien'), (giam, 'tien'), (so_du, 'tien'),
                              (f'Quá hạn {tuoi} ngày' if tuoi > 0 and so_du > 0 else
                               'Chưa đến hạn' if so_du > 0 else '', 'chu')))
        canh_bao = []
        if d >= timezone.localdate():
            # UC23 A2: tổng công nợ theo khách không khớp tổng khoản phải thu (số dư đang lưu) -> cần đối soát.
            lech = [g['khach'].ten_cua_hang for g in theo_khach.values() if g['so_du'] != g['so_du_luu']]
            if lech:
                canh_bao.append('Báo cáo cần đối soát: tổng công nợ theo khách không khớp tổng khoản phải thu ('
                                + ', '.join(lech) + ').')
        return {'tham_so_mo_ta': f'Ngày chốt {d:%d/%m/%Y}',
                'cot': ['Khách hàng', 'Mã đơn', 'Ngày ghi nhận', 'Đến hạn', 'Số tiền gốc', 'Đã thu đến D',
                        'Giảm nợ do trả hàng', 'Số dư tại D', 'Tuổi nợ'],
                'dong': dong,
                'tong': _dong(('Tổng cộng', 'chu'), ('', 'chu'), ('', 'chu'), ('', 'chu'), ('', 'chu'), ('', 'chu'),
                              ('', 'chu'), (tong, 'tien'), ('', 'chu')),
                'so_lieu': {'tong_cong_no': tong, 'no_qua_han': qua_han, 'theo_khach': {g['khach'].pk: g['so_du'] for g in theo_khach.values()}},
                'bieu_do': self._bieuDo([(g['khach'].ten_cua_hang, g['so_du']) for g in theo_khach.values()],
                                        'Công nợ theo khách'),
                'ghi_chu': [], 'canh_bao': canh_bao}

    # ------------------------------------------------------------------ UC23.3 Tồn kho tại ngày chốt D
    def _tonKho(self, d, danh_muc=None):
        from m4_kho_giao_hang.models import ChiTietPhieuNhap, ChiTietPhieuXuat, TonKho
        het_d = _dau_ngay(d + timedelta(days=1))
        hom_nay = d == timezone.localdate()
        cac_ton = TonKho.objects.select_related('bien_the__san_pham').order_by('bien_the__sku')
        if danh_muc:
            cac_ton = cac_ton.filter(bien_the__san_pham__danh_muc_id=danh_muc)
        dong, bieu_do, tong_sl, tong_gt = [], [], 0, Decimal(0)
        for t in cac_ton:
            # UC23.3 b4: số lượng = tồn thực tế hiện tại − Σ dòng phiếu nhập xác nhận sau D + Σ dòng phiếu xuất xác
            # nhận sau D; giá vốn = gia_von_binh_quan_sau của dòng nhập (đã xác nhận) cuối cùng có ngày ≤ D (TC28).
            nhap_sau = (ChiTietPhieuNhap.objects.filter(bien_the_id=t.bien_the_id, phieu_nhap__trang_thai='DA_XAC_NHAN',
                                                        phieu_nhap__ngay_xac_nhan__gte=het_d)
                        .aggregate(s=Sum('so_luong'))['s'] or 0)
            xuat_sau = (ChiTietPhieuXuat.objects.filter(bien_the_id=t.bien_the_id, phieu_xuat__trang_thai='DA_XAC_NHAN',
                                                        phieu_xuat__ngay_xac_nhan__gte=het_d)
                        .aggregate(s=Sum('so_luong'))['s'] or 0)
            so_luong = t.ton_thuc_te - nhap_sau + xuat_sau
            cuoi = (ChiTietPhieuNhap.objects.filter(bien_the_id=t.bien_the_id, phieu_nhap__trang_thai='DA_XAC_NHAN',
                                                    phieu_nhap__ngay_xac_nhan__lt=het_d)
                    .order_by('-phieu_nhap__ngay_xac_nhan', '-pk').first())
            gia_von = cuoi.gia_von_binh_quan_sau if cuoi else Decimal(0)
            gia_tri = _lam_tron(so_luong * gia_von)
            tong_sl += so_luong
            tong_gt += gia_tri
            bt = t.bien_the
            o = [(bt.sku, 'chu'), (f'{bt.san_pham.ten_san_pham} · {bt.mau_sac} · {bt.kich_thuoc}', 'chu'),
                 (so_luong, 'so'), (gia_von, 'tien'), (gia_tri, 'tien')]
            if hom_nay:
                o += [(t.ton_da_giu, 'so'), (t.tonKhaDung(), 'so')]  # Ngày chốt là hôm nay: thêm giữ, khả dụng.
            dong.append(_dong(*o))
            bieu_do.append((bt.sku, gia_tri))
        cot = ['SKU', 'Biến thể', 'Số lượng tồn', 'Giá vốn đơn vị', 'Giá trị tồn']
        tong = [('Tổng cộng', 'chu'), ('', 'chu'), (tong_sl, 'so'), ('', 'chu'), (tong_gt, 'tien')]
        if hom_nay:
            cot += ['Tồn đã giữ', 'Tồn khả dụng']
            tong += [('', 'chu'), ('', 'chu')]
        return {'tham_so_mo_ta': f'Ngày chốt {d:%d/%m/%Y}', 'cot': cot, 'dong': dong, 'tong': _dong(*tong),
                'so_lieu': {'tong_so_luong': tong_sl, 'tong_gia_tri': tong_gt},
                'bieu_do': self._bieuDo(bieu_do, 'Giá trị tồn theo SKU'), 'ghi_chu': [], 'canh_bao': []}

    # ------------------------------------------------------------------ UC23.4 Kết quả kinh doanh (lát 7.2)
    @staticmethod
    def kyBaoCao(loaiKy, nam, soKy=None):
        # UC23.4 b1: kỳ tháng, quý, năm -> (từ ngày, đến ngày, nhãn); kỳ trước cùng độ dài để so sánh (b4).
        if loaiKy == 'thang':
            if not soKy or not 1 <= soKy <= 12:
                raise LoiBaoCao('Chọn tháng từ 1 đến 12.')
            return date(nam, soKy, 1), date(nam, soKy, monthrange(nam, soKy)[1]), f'Tháng {soKy:02d}/{nam}'
        if loaiKy == 'quy':
            if not soKy or not 1 <= soKy <= 4:
                raise LoiBaoCao('Chọn quý từ 1 đến 4.')
            dau = 3 * soKy - 2
            return date(nam, dau, 1), date(nam, dau + 2, monthrange(nam, dau + 2)[1]), f'Quý {soKy}/{nam}'
        if loaiKy == 'nam':
            return date(nam, 1, 1), date(nam, 12, 31), f'Năm {nam}'
        raise LoiBaoCao('Kỳ báo cáo không hợp lệ.')

    @classmethod
    def kyTruoc(cls, loaiKy, nam, soKy=None):
        if loaiKy == 'thang':
            return cls.kyBaoCao('thang', nam - 1, 12) if soKy == 1 else cls.kyBaoCao('thang', nam, soKy - 1)
        if loaiKy == 'quy':
            return cls.kyBaoCao('quy', nam - 1, 4) if soKy == 1 else cls.kyBaoCao('quy', nam, soKy - 1)
        return cls.kyBaoCao('nam', nam - 1)

    def _soLieuKy(self, tu, den, khach=None, danh_muc=None):
        # UC23.4 b2–3: tổng hợp ButToanGhiNhan trong kỳ (doanh thu, chiết khấu, hàng trả, giá vốn) và ChiPhi.
        from m5_tai_chinh_cong_no.models import ChiPhi
        if danh_muc:
            # Lọc danh mục: bút toán ghi theo đơn nên tổng hợp theo dòng như UC23.1 (b1: bộ lọc chỉ áp dụng cho
            # doanh thu thuần và lợi nhuận gộp).
            cac = self._theoDong(tu, den, danh_muc)
            s = {k: sum((m[k] for m in cac), Decimal(0)) for k in ('doanh_thu', 'chiet_khau', 'hang_tra_lai', 'gia_von')}
        else:
            bt = self._butToanTrongKy(tu, den)
            if khach:
                bt = bt.filter(don_hang__khach_hang_id=khach)
            a = bt.aggregate(doanh_thu=Sum('doanh_thu'), chiet_khau=Sum('chiet_khau'),
                             hang_tra_lai=Sum('hang_tra_lai'), gia_von=Sum('gia_von'))
            s = {k: v or Decimal(0) for k, v in a.items()}
        chi_phi = {r['loai_chi_phi']: r['t'] for r in ChiPhi.objects.filter(
            ngay_phat_sinh__gte=tu, ngay_phat_sinh__lte=den).values('loai_chi_phi').annotate(t=Sum('so_tien'))}
        s['chi_phi_theo_loai'] = chi_phi
        s['chi_phi'] = sum(chi_phi.values(), Decimal(0))
        return s

    def _ketQuaKinhDoanh(self, loai_ky, nam, so_ky, khach=None, danh_muc=None):
        from m3_ban_hang.models import DonHang
        if khach and danh_muc:
            raise LoiBaoCao('Chọn lọc theo khách hàng hoặc theo danh mục, không chọn cả hai.')
        tu, den, nhan = self.kyBaoCao(loai_ky, nam, so_ky)
        tu_truoc, den_truoc, nhan_truoc = self.kyTruoc(loai_ky, nam, so_ky)
        canh_bao = []
        # UC23.4 A2: đơn Hoàn thành có bút toán bán hàng trong kỳ mà thiếu phiếu xuất -> báo cáo chưa đầy đủ.
        thieu = list(DonHang.objects.filter(
            trang_thai='HOAN_THANH', ref_but_toan_ghi_nhan_don_hang__loai='BAN_HANG',
            ref_but_toan_ghi_nhan_don_hang__ngay_ghi_nhan__gte=tu, ref_but_toan_ghi_nhan_don_hang__ngay_ghi_nhan__lte=den)
            .exclude(ref_phieu_xuat_don_hang__loai='BAN_HANG').values_list('ma_don', flat=True).distinct())
        if thieu:
            canh_bao.append('Báo cáo chưa đầy đủ: đơn Hoàn thành thiếu phiếu xuất ' + ', '.join(sorted(thieu)) + '.')
        loc = None
        if khach:
            from m1_tai_khoan.models import KhachHang
            loc = f'khách hàng {KhachHang.objects.get(pk=khach).ten_cua_hang}'
        elif danh_muc:
            from m2_san_pham_gia_si.models import DanhMuc
            loc = f'danh mục {DanhMuc.objects.get(pk=danh_muc).ten_danh_muc}'
        return {'tham_so_mo_ta': nhan + (f', lọc theo {loc}' if loc else ''), 'ky': (tu, den), 'nhan_ky': nhan,
                'nhan_ky_truoc': nhan_truoc, 'co_loc': bool(loc),
                'ky_nay': self._soLieuKy(tu, den, khach, danh_muc),
                'ky_truoc': self._soLieuKy(tu_truoc, den_truoc, khach, danh_muc),
                'ghi_chu': [], 'canh_bao': canh_bao}

    def tinhDoanhThuVaLoiNhuan(self, du_lieu):
        # Hình 3.21 tt9, UC23.4 b4: Doanh thu thuần = Doanh thu − Chiết khấu − Hàng trả; Lợi nhuận gộp = Doanh thu
        # thuần − Giá vốn; Kết quả kinh doanh = Lợi nhuận gộp − Chi phí (chỉ toàn doanh nghiệp, A3).
        from m5_tai_chinh_cong_no.choices import LoaiChiPhi
        for s in (du_lieu['ky_nay'], du_lieu['ky_truoc']):
            s['doanh_thu_thuan'] = s['doanh_thu'] - s['chiet_khau'] - s['hang_tra_lai']
            s['loi_nhuan_gop'] = s['doanh_thu_thuan'] - s['gia_von']
            s['ket_qua'] = None if du_lieu['co_loc'] else s['loi_nhuan_gop'] - s['chi_phi']
        a, b, loc = du_lieu['ky_nay'], du_lieu['ky_truoc'], du_lieu['co_loc']
        trong = (None, 'tien')
        dong = [_dong(('Doanh thu bán hàng', 'chu'), (a['doanh_thu'], 'tien'), (b['doanh_thu'], 'tien')),
                _dong(('Chiết khấu', 'chu'), (a['chiet_khau'], 'tien'), (b['chiet_khau'], 'tien')),
                _dong(('Hàng bán bị trả lại', 'chu'), (a['hang_tra_lai'], 'tien'), (b['hang_tra_lai'], 'tien')),
                _dong(('Doanh thu thuần', 'chu'), (a['doanh_thu_thuan'], 'tien'), (b['doanh_thu_thuan'], 'tien')),
                _dong(('Giá vốn hàng bán', 'chu'), (a['gia_von'], 'tien'), (b['gia_von'], 'tien')),
                _dong(('Lợi nhuận gộp', 'chu'), (a['loi_nhuan_gop'], 'tien'), (b['loi_nhuan_gop'], 'tien'))]
        if loc:
            # UC23.4 A3: lọc theo khách hoặc danh mục -> dòng Chi phí và Kết quả kinh doanh để trống kèm ghi chú.
            dong += [_dong(('Chi phí kinh doanh', 'chu'), trong, trong),
                     _dong(('Kết quả kinh doanh', 'chu'), trong, trong)]
            du_lieu['ghi_chu'].append(f'Chi phí và kết quả kinh doanh: {GHI_CHU_TOAN_DN}.')
        else:
            for ma, ten in LoaiChiPhi.choices:  # b3: gồm chi phí hao hụt và hàng hỏng.
                if a['chi_phi_theo_loai'].get(ma) or b['chi_phi_theo_loai'].get(ma):
                    dong.append(_dong((f'  Chi phí {ten.lower()}', 'chu'), (a['chi_phi_theo_loai'].get(ma, 0), 'tien'),
                                      (b['chi_phi_theo_loai'].get(ma, 0), 'tien')))
            dong += [_dong(('Chi phí kinh doanh', 'chu'), (a['chi_phi'], 'tien'), (b['chi_phi'], 'tien')),
                     _dong(('Kết quả kinh doanh', 'chu'), (a['ket_qua'], 'tien'), (b['ket_qua'], 'tien'))]
        du_lieu.update(cot=['Chỉ tiêu', du_lieu['nhan_ky'], f"Kỳ trước ({du_lieu['nhan_ky_truoc']})"], dong=dong,
                       tong=None, so_lieu=a,
                       bieu_do=self._bieuDo([('Doanh thu thuần', a['doanh_thu_thuan']),
                                             ('Lợi nhuận gộp', a['loi_nhuan_gop'])]
                                            + ([] if loc else [('Kết quả kinh doanh', a['ket_qua'])]), du_lieu['nhan_ky']))
        return du_lieu

    # ------------------------------------------------------------------ UC24 Dashboard (lát 7.3, NB-05)
    def dashboardTheoKy(self, loai_ky, nam, so_ky):
        """UC24 A1: giữ bản tổng hợp thành công gần nhất cho từng kỳ."""
        from hashlib import sha256

        from django.core.cache import caches
        from django.db import OperationalError, connection, transaction

        self._quyen()
        database = connection.settings_dict
        ky = (database['HOST'], database['PORT'], database['NAME'], loai_ky, nam, so_ky)
        ma = sha256(repr(ky).encode()).digest()
        khoa = 'dashboard-v1-' + ma.hex()
        cache = caches['dashboard']
        try:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute('SELECT pg_try_advisory_xact_lock(%s)',
                                   [int.from_bytes(ma[:8], 'big', signed=True)])
                    dang_tinh = not cursor.fetchone()[0]
                if not dang_tinh:
                    chi_so = self.layChiSoDashboard(loai_ky, nam, so_ky)
                    cache.set(khoa, chi_so, timeout=None)
                    return chi_so, None
            thong_bao = 'Dashboard đang được tính lại.'
        except (LoiBaoCao, OperationalError):
            thong_bao = 'Tạm thời chưa thể cập nhật Dashboard.'
        chi_so = cache.get(khoa)
        if chi_so is None:
            return None, thong_bao + ' Kỳ này chưa có số liệu đã tổng hợp.'
        return chi_so, thong_bao + ' Đang hiển thị số liệu lần tổng hợp trước.'

    def layChiSoDashboard(self, loaiKy, nam, soKy=None):
        # UC24 b1–3: thẻ chỉ số và biểu đồ lấy bằng chính lapBaoCao của UC23 (TC29: khớp báo cáo cùng kỳ từng đồng),
        # không có công thức thứ hai. Ngày chốt công nợ, tồn = cuối kỳ, hoặc hôm nay nếu kỳ chưa kết thúc.
        from m3_ban_hang.choices import TrangThaiDonHang
        from m3_ban_hang.models import DonHang
        self._quyen()
        tu, den, nhan = self.kyBaoCao(loaiKy, nam, soKy)
        ngay_chot = min(den, timezone.localdate())
        kq = self.lapBaoCao('ket-qua-kinh-doanh', {'loai_ky': loaiKy, 'nam': nam, 'so_ky': soKy})
        cn = self.lapBaoCao('cong-no', {'ngay_chot': ngay_chot})
        tk = self.lapBaoCao('ton-kho', {'ngay_chot': ngay_chot})
        # NB-05 "biểu đồ doanh thu 6 tháng": báo cáo doanh thu UC23.1 theo tháng, 6 tháng kết thúc ở tháng của ngày chốt.
        cuoi = ngay_chot.replace(day=1)
        cac_thang = [date(cuoi.year + (cuoi.month - 1 - i) // 12, (cuoi.month - 1 - i) % 12 + 1, 1) for i in range(5, -1, -1)]
        dt = self.lapBaoCao('doanh-thu', {'tu_ngay': cac_thang[0],
                                          'den_ngay': date(cuoi.year, cuoi.month, monthrange(cuoi.year, cuoi.month)[1]),
                                          'nhom': 'thang'})
        theo_thang = {r[0]['v']: r[4]['v'] for r in dt['dong']}
        bieu_do = self._bieuDo([(f'T{t.month}', theo_thang.get(f'{t:%m/%Y}', Decimal(0))) for t in cac_thang],
                               'Doanh thu thuần 6 tháng (triệu đồng)')
        # UC24 b2 "top sản phẩm": báo cáo doanh thu UC23.1 theo sản phẩm của kỳ, 5 dòng doanh thu thuần lớn nhất.
        sp = self.lapBaoCao('doanh-thu', {'tu_ngay': tu, 'den_ngay': den, 'nhom': 'san_pham'})
        top = sorted(sp['dong'], key=lambda r: r[4]['v'], reverse=True)[:5]
        # NB-05 "số đơn theo trạng thái": đủ 9 trạng thái DonHang (Bảng 4.36), kể cả trạng thái 0 đơn. Hoàn thành đếm
        # đơn giao thành công trong kỳ (Hình 6.10 "Hoàn thành (tháng)"); trạng thái khác là số đơn đang ở trạng thái đó.
        dem = dict(DonHang.objects.exclude(trang_thai='HOAN_THANH').values_list('trang_thai')
                   .annotate(n=models_count('id')))
        dem['HOAN_THANH'] = DonHang.objects.filter(trang_thai='HOAN_THANH', ngay_giao_thanh_cong__date__gte=tu,
                                                   ngay_giao_thanh_cong__date__lte=den).count()
        trang_thai = [{'ma': ma, 'ten': ten, 'so_don': dem.get(ma, 0)} for ma, ten in TrangThaiDonHang.choices]
        a = kq['so_lieu']
        return {'nhan_ky': nhan, 'ky': (tu, den), 'ngay_chot': ngay_chot, 'lap_luc': timezone.now(),
                'doanh_thu_thuan': a['doanh_thu_thuan'], 'loi_nhuan_gop': a['loi_nhuan_gop'], 'ket_qua': a['ket_qua'],
                'tong_du_no': cn['so_lieu']['tong_cong_no'], 'no_qua_han': cn['so_lieu']['no_qua_han'],
                'gia_tri_ton': tk['so_lieu']['tong_gia_tri'], 'bieu_do': bieu_do, 'trang_thai': trang_thai,
                'top_san_pham': [{'ten': r[0]['v'], 'doanh_thu_thuan': r[4]['v']} for r in top],
                'canh_bao': kq['canh_bao'] + cn['canh_bao']}

    # ------------------------------------------------------------------ Hình 3.21 tt16–21: xuất file
    def xuatBaoCao(self, loai, thamSo, dinhDang):
        # UC23 b6, UC23.4 b5, Hình 3.21 tt17 xuatBaoCao(dinhDang): chỉ xuất báo cáo hợp lệ (opt [baoCaoHopLe]).
        bao_cao = self.lapBaoCao(loai, thamSo)
        return self.taoFileBaoCao(bao_cao, dinhDang)

    def taoFileBaoCao(self, baoCao, dinhDang):
        # Hình 3.21 tt18–19: tạo tệp Excel (openpyxl) hoặc PDF (ReportLab) cùng con số với màn hình.
        from .xuat_file import taoExcel, taoPdf, timFontPdf
        ten = f"{baoCao['loai']}-{timezone.localtime(baoCao['lap_luc']):%Y%m%d-%H%M}"
        if dinhDang == 'xlsx':
            return taoExcel(baoCao), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', ten + '.xlsx'
        if dinhDang == 'pdf':
            if not timFontPdf():
                # Người soát chốt câu 6: không ra PDF lỗi dấu.
                raise LoiBaoCao('Không tìm thấy font tiếng Việt, đặt BANSI_FONT_PDF')
            return taoPdf(baoCao), 'application/pdf', ten + '.pdf'
        raise LoiBaoCao('Định dạng xuất phải là xlsx hoặc pdf.')
