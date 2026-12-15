from django.urls import path
from .views import FormDanhSachSanPham, FormChiTietSanPham, FormGioHang, FormDatHang, FormDonHang, FormDonNgoaiLe

app_name = 'm3'
urlpatterns = [
    path('don-hang',FormDonHang.as_view(),name='don_hang'),
    path('don-hang/<str:maDon>',FormDonHang.as_view(),name='chi_tiet_don'),
    path('dat-hang',FormDatHang.as_view(),name='dat_hang'),
    path('dat-hang/nhap',FormDatHang.as_view(thao_tac='nhap'),name='nhap_dat_hang'),
    path('dat-hang/xac-nhan',FormDatHang.as_view(thao_tac='xac_nhan'),name='xac_nhan_dat_hang'),
    path('dat-hang/chuyen-tra-truoc',FormDatHang.as_view(thao_tac='chuyen_tra_truoc'),name='chuyen_tra_truoc'),
    path('dat-hang/thanh-cong/<int:don_id>',FormDatHang.as_view(thao_tac='thanh_cong'),name='dat_hang_thanh_cong'),
    path('san-pham',FormDanhSachSanPham.as_view(),name='san_pham'),
    path('san-pham/<int:san_pham_id>',FormChiTietSanPham.as_view(),name='chi_tiet_san_pham'),
    path('gio-hang',FormGioHang.as_view(),name='gio_hang'),
    path('gio-hang/them',FormGioHang.as_view(thao_tac='them'),name='them_gio'),
    path('gio-hang/sua',FormGioHang.as_view(thao_tac='sua'),name='sua_gio'),
    path('gio-hang/xoa',FormGioHang.as_view(thao_tac='xoa'),name='xoa_gio'),
    # UC12, NB-01 (docs/03 mục 3.3).
    path('noi-bo/ban-hang/ngoai-le',FormDonNgoaiLe.as_view(),name='ngoai_le'),
    path('noi-bo/ban-hang/ngoai-le/<str:maDon>',FormDonNgoaiLe.as_view(),name='chi_tiet_ngoai_le'),
    path('noi-bo/ban-hang/ngoai-le/<str:maDon>/giu-lai',FormDonNgoaiLe.as_view(thao_tac='giu_lai'),name='giu_lai'),
    path('noi-bo/ban-hang/ngoai-le/<str:maDon>/huy',FormDonNgoaiLe.as_view(thao_tac='huy'),name='huy_ngoai_le'),
    path('noi-bo/ban-hang/ngoai-le/<str:maDon>/lap-de-nghi-hoan',FormDonNgoaiLe.as_view(thao_tac='lap_de_nghi_hoan'),
         name='lap_de_nghi_hoan'),
]
