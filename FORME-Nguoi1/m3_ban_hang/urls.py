"""Đường dẫn M3 theo docs/03 mục 3.3 (cổng khách hàng và NB-01)."""
from django.urls import path

from .views import (FormChiTietSanPham, FormDanhSachSanPham, FormDatHang, FormDonHang, FormDonNgoaiLe,
                    FormGioHang)

app_name = 'm3'
urlpatterns = [
    path('san-pham', FormDanhSachSanPham.as_view(), name='san_pham'),
    path('san-pham/<int:san_pham_id>', FormChiTietSanPham.as_view(), name='chi_tiet_san_pham'),
    path('gio-hang', FormGioHang.as_view(), name='gio_hang'),
    path('gio-hang/them', FormGioHang.as_view(thao_tac='them'), name='gio_hang_them'),
    path('gio-hang/sua', FormGioHang.as_view(thao_tac='sua'), name='gio_hang_sua'),
    path('gio-hang/xoa', FormGioHang.as_view(thao_tac='xoa'), name='gio_hang_xoa'),
    path('dat-hang', FormDatHang.as_view(), name='dat_hang'),
    path('dat-hang/nhap', FormDatHang.as_view(thao_tac='nhap'), name='dat_hang_nhap'),
    path('dat-hang/xac-nhan', FormDatHang.as_view(thao_tac='xac_nhan'), name='dat_hang_xac_nhan'),
    path('dat-hang/chuyen-tra-truoc', FormDatHang.as_view(thao_tac='chuyen_tra_truoc'), name='dat_hang_chuyen_tra_truoc'),
    path('don-hang', FormDonHang.as_view(), name='don_hang'),
    path('don-hang/<str:ma_don>', FormDonHang.as_view(), name='chi_tiet_don'),
    path('noi-bo/ban-hang/ngoai-le', FormDonNgoaiLe.as_view(), name='ngoai_le'),
    path('noi-bo/ban-hang/ngoai-le/<str:ma_don>', FormDonNgoaiLe.as_view(thao_tac='chi_tiet'), name='don_ngoai_le'),
    path('noi-bo/ban-hang/ngoai-le/<str:ma_don>/giu-lai', FormDonNgoaiLe.as_view(thao_tac='giu_lai'), name='giu_lai'),
    path('noi-bo/ban-hang/ngoai-le/<str:ma_don>/huy', FormDonNgoaiLe.as_view(thao_tac='huy'), name='huy_ngoai_le'),
    path('noi-bo/ban-hang/ngoai-le/<str:ma_don>/hen-kiem-tra', FormDonNgoaiLe.as_view(thao_tac='hen_kiem_tra'), name='hen_kiem_tra'),
    path('noi-bo/ban-hang/ngoai-le/<str:ma_don>/lap-de-nghi-hoan', FormDonNgoaiLe.as_view(thao_tac='lap_de_nghi_hoan'), name='lap_de_nghi_hoan_don'),
]
