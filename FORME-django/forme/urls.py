from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from apigateway.thong_bao import FormThongBao
from apigateway.views import FormTrangChu
from m1_tai_khoan.views import FormDangNhap, FormDangXuat, FormDangKy, FormDoiMatKhau, FormNguoiDung

urlpatterns = [path("", FormTrangChu.as_view(), name="trang_chu")]
urlpatterns += [
    path('', include('m3_ban_hang.urls')),
    path('', include('m4_kho_giao_hang.urls')),
    path('', include('m5_tai_chinh_cong_no.urls')),
    path('', include('m6_hau_ban_hang.urls')),
    path('', include('m7_bao_cao.urls')),
    path('', include('tich_hop.urls')),
    path('', include('gia_lap.urls')),
    path('noi-bo/quan-tri/nguoi-dung', FormNguoiDung.as_view(), name='nguoi_dung'),
    path('noi-bo/quan-tri/nguoi-dung/them', FormNguoiDung.as_view(thao_tac='them'), name='nguoi_dung_them'),
    path('noi-bo/quan-tri/nguoi-dung/<int:nguoi_dung_id>', FormNguoiDung.as_view(thao_tac='sua'), name='nguoi_dung_sua'),
    path('noi-bo/quan-tri/nguoi-dung/<int:nguoi_dung_id>/khoa', FormNguoiDung.as_view(thao_tac='khoa'), name='nguoi_dung_khoa'),
    path('noi-bo/quan-tri/', include('m2_san_pham_gia_si.urls')),
    path('thong-bao', FormThongBao.as_view(), name='thong_bao_nghiep_vu'),
    path('dang-nhap', FormDangNhap.as_view(), name='dang_nhap'),
    path('dang-ky', FormDangKy.as_view(), name='dang_ky'),
    path('doi-mat-khau', FormDoiMatKhau.as_view(), name='doi_mat_khau'),
    path('dang-xuat', FormDangXuat.as_view(), name='dang_xuat'),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
