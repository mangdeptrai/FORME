"""Lát 2.1–2.2: UC04, UC05 (KH-02, KH-03), UC06 (KH-04). Kết quả mong đợi chép từ PLAN cột Bằng chứng."""
from decimal import Decimal

from django.core.exceptions import PermissionDenied
from django.test import TestCase

from m2_san_pham_gia_si.models import SanPham
from m3_ban_hang.dieu_khien import BanHangCtrl, LoiDuLieu, LoiNghiepVu
from m4_kho_giao_hang.models import TonKho
from .ho_tro_nguoi2 import bt, nap_mau, nguoi


class UC04UC05Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        nap_mau()

    def setUp(self):
        self.b = nguoi('cuahangb')
        self.client.force_login(self.b)

    def test_the_co_moq_va_gia_bac_thap_nhat(self):
        # 2.1: "Thẻ có MOQ và giá bậc thấp nhất".
        data = BanHangCtrl(self.b).timSanPham()
        the = {t['san_pham'].ma_san_pham: t for t in data['trang']}
        self.assertEqual((the['AO-A']['moq'], the['AO-A']['gia_thap_nhat']), (50, Decimal(100000)))
        self.assertEqual((the['QUAN-K']['moq'], the['QUAN-K']['gia_thap_nhat']), (30, Decimal(62120)))
        response = self.client.get('/san-pham')
        self.assertContains(response, 'MOQ 50 chiếc')
        self.assertContains(response, '100.000 đ')

    def test_loc_mau_tu_khoa_va_a1_khong_ket_qua(self):
        data = BanHangCtrl(self.b).timSanPham(mau='Be')
        self.assertEqual([t['san_pham'].ma_san_pham for t in data['trang']], ['QUAN-K'])
        data = BanHangCtrl(self.b).timSanPham(tu_khoa='không có')
        self.assertEqual(data['so_ket_qua'], 0)
        self.assertContains(self.client.get('/san-pham?tu_khoa=khongco'), 'bỏ bớt bộ lọc')

    def test_ngung_ban_khong_hien_va_a1_chi_tiet(self):
        SanPham.objects.filter(ma_san_pham='QUAN-K').update(trang_thai='NGUNG_BAN')
        data = BanHangCtrl(self.b).timSanPham()
        self.assertNotIn('QUAN-K', [t['san_pham'].ma_san_pham for t in data['trang']])
        sp = SanPham.objects.get(ma_san_pham='QUAN-K')
        with self.assertRaises(LoiNghiepVu):
            BanHangCtrl(self.b).xemChiTiet(sp.pk)
        self.assertRedirects(self.client.get(f'/san-pham/{sp.pk}'), '/san-pham')

    def test_chi_tiet_gia_sau_ck_bac_va_luoi_khong_hien_so_ton(self):
        # 2.1: giá sau chiết khấu theo hạng; lưới màu × kích thước Còn hàng/Sắp hết/Hết hàng, không số tồn.
        sp = SanPham.objects.get(ma_san_pham='AO-A')
        TonKho.objects.filter(bien_the=bt('AO-A-TRANG-L')).update(ton_thuc_te=98761, ton_da_giu=0)  # còn nhiều
        TonKho.objects.filter(bien_the=bt('AO-A-TRANG-M')).update(ton_thuc_te=30, ton_da_giu=0)   # < MOQ 50
        TonKho.objects.filter(bien_the=bt('AO-A-DEN-L')).update(ton_thuc_te=10, ton_da_giu=10)    # 0
        data = BanHangCtrl(self.b).xemChiTiet(sp.pk)
        self.assertEqual([r['gia_sau_ck'] for r in data['cac_bac']], [Decimal(116400), Decimal(106700), Decimal(97000)])
        nhan = {o['bien_the'].sku: o['nhan'] for hang in data['luoi'] for o in hang['cac_o'] if o}
        self.assertEqual(nhan['AO-A-TRANG-L'], 'Còn hàng')
        self.assertEqual(nhan['AO-A-TRANG-M'], 'Sắp hết')
        self.assertEqual(nhan['AO-A-DEN-L'], 'Hết hàng')
        response = self.client.get(f'/san-pham/{sp.pk}')
        self.assertContains(response, '116.400 đ')
        self.assertNotContains(response, '98761')
        response = self.client.post(f'/san-pham/{sp.pk}', {f'sl_{bt("AO-A-DEN-M").pk}': '50',
                                                            f'sl_{bt("AO-A-TRANG-M").pk}': '50'})
        self.assertEqual(response.context['tong'], 100)
        self.assertEqual(response.context['don_gia_ap_dung'], Decimal(110000))

    def test_nhan_vien_bi_chan_o_ctrl(self):
        with self.assertRaises(PermissionDenied):
            BanHangCtrl(nguoi('banhang')).timSanPham()


class UC06Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        nap_mau()

    def setUp(self):
        self.b = nguoi('cuahangb')
        self.ctrl = BanHangCtrl(self.b)

    def test_gio_luu_tung_sku_nhom_theo_sp_va_khong_giu_hang(self):
        truoc = {t.bien_the.sku: t.ton_da_giu for t in TonKho.objects.select_related('bien_the')}
        self.ctrl.themVaoGio({bt('AO-A-DEN-M').pk: '30', bt('AO-A-TRANG-M').pk: '50'})
        self.ctrl.themVaoGio({bt('AO-A-DEN-M').pk: '20'})  # b2 cộng dồn
        gio = self.ctrl.layGioHang()
        nhom = gio['cac_nhom'][0]
        self.assertEqual([(d['bien_the'].sku, d['dong'].so_luong) for d in nhom['cac_dong']],
                         [('AO-A-DEN-M', 50), ('AO-A-TRANG-M', 50)])
        self.assertEqual((nhom['tong'], nhom['moq'], nhom['don_gia'], nhom['thanh_tien']),
                         (100, 50, Decimal(110000), Decimal(11000000)))
        self.assertEqual(truoc, {t.bien_the.sku: t.ton_da_giu for t in TonKho.objects.select_related('bien_the')})

    def test_a2_chua_dat_moq_canh_bao_so_thieu_van_luu(self):
        self.ctrl.themVaoGio({bt('QUAN-K-BE-30').pk: '20'})
        nhom = self.ctrl.layGioHang()['cac_nhom'][0]
        self.assertEqual((nhom['dat_moq'], nhom['con_thieu']), (False, 10))
        self.client.force_login(self.b)
        self.assertContains(self.client.get('/gio-hang'), 'còn thiếu 10 chiếc')

    def test_a1_so_luong_khong_hop_le_va_sua_xoa(self):
        with self.assertRaises(LoiDuLieu):
            self.ctrl.themVaoGio({bt('AO-A-DEN-M').pk: '-3'})
        self.ctrl.themVaoGio({bt('AO-A-DEN-M').pk: '60'})
        with self.assertRaises(LoiDuLieu):
            self.ctrl.suaGio(bt('AO-A-DEN-M').pk, '0')
        self.ctrl.suaGio(bt('AO-A-DEN-M').pk, '70')
        self.assertEqual(self.ctrl.layGioHang()['cac_nhom'][0]['tong'], 70)
        self.ctrl.xoaKhoiGio(bt('AO-A-DEN-M').pk)
        self.assertEqual(self.ctrl.layGioHang()['so_dong'], 0)

    def test_a3_bien_the_ngung_ban_danh_dau(self):
        self.ctrl.themVaoGio({bt('AO-A-DEN-M').pk: '60'})
        bt('AO-A-DEN-M').__class__.objects.filter(sku='AO-A-DEN-M').update(trang_thai='NGUNG_BAN')
        gio = self.ctrl.layGioHang()
        self.assertTrue(gio['cac_nhom'][0]['cac_dong'][0]['ngung_ban'])
        self.assertFalse(gio['co_the_dat'])

    def test_http_post_csrf_va_menu_gio_hang(self):
        self.client.force_login(self.b)
        response = self.client.post('/gio-hang/them', {f'sl_{bt("AO-A-DEN-M").pk}': '5'})
        self.assertRedirects(response, '/gio-hang')
        self.assertContains(self.client.get('/gio-hang'), 'Giỏ hàng (1)')
        self.assertEqual(self.client.get('/gio-hang/them').status_code, 405)
