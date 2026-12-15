from django.urls import path
from .views import FormSanPham, FormBangGia, FormChinhSachHang

app_name = 'm2'
urlpatterns = [
    path('chinh-sach-hang', FormChinhSachHang.as_view(), name='chinh_sach_hang'),
    path('chinh-sach-hang/lich-su', FormChinhSachHang.as_view(thao_tac='lich_su'), name='lich_su_hang'),
    path('chinh-sach-hang/dieu-chinh-hang', FormChinhSachHang.as_view(thao_tac='dieu_chinh'), name='dieu_chinh_hang'),
    path('bang-gia', FormBangGia.as_view(), name='bang_gia_danh_sach'),
    path('bang-gia/<int:san_pham_id>', FormBangGia.as_view(), name='bang_gia'),
    path('san-pham', FormSanPham.as_view(), name='san_pham'),
    path('san-pham/them', FormSanPham.as_view(thao_tac='them'), name='them_san_pham'),
    path('san-pham/<int:san_pham_id>', FormSanPham.as_view(thao_tac='sua'), name='sua_san_pham'),
    path('danh-muc', FormSanPham.as_view(thao_tac='danh_muc'), name='them_danh_muc'),
    path('danh-muc/<int:danh_muc_id>', FormSanPham.as_view(thao_tac='danh_muc'), name='sua_danh_muc'),
    path('danh-muc/<int:danh_muc_id>/xoa', FormSanPham.as_view(thao_tac='xoa_danh_muc'), name='xoa_danh_muc'),
    path('san-pham/<int:san_pham_id>/xoa', FormSanPham.as_view(thao_tac='xoa_san_pham'), name='xoa_san_pham'),
    path('san-pham/<int:san_pham_id>/ngung-ban', FormSanPham.as_view(thao_tac='ngung_san_pham'), name='ngung_san_pham'),
    path('san-pham/<int:san_pham_id>/bien-the/<int:bien_the_id>/xoa', FormSanPham.as_view(thao_tac='xoa_bien_the'), name='xoa_bien_the'),
    path('san-pham/<int:san_pham_id>/bien-the/<int:bien_the_id>/ngung-ban', FormSanPham.as_view(thao_tac='ngung_bien_the'), name='ngung_bien_the'),
]
