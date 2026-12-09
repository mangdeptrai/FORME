from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from apigateway.views import FormTrangChu
from apigateway.views import FormTrangTam
from m1_tai_khoan.views import FormDangNhap, FormDangXuat, FormDangKy, FormDoiMatKhau, FormNguoiDung

urlpatterns = [path("", FormTrangChu.as_view(), name="trang_chu")]
urlpatterns += [
    path('noi-bo/quan-tri/nguoi-dung', FormNguoiDung.as_view(), name='nguoi_dung'),
    path('noi-bo/quan-tri/nguoi-dung/them', FormNguoiDung.as_view(thao_tac='them'), name='nguoi_dung_them'),
    path('noi-bo/quan-tri/nguoi-dung/<int:nguoi_dung_id>', FormNguoiDung.as_view(thao_tac='sua'), name='nguoi_dung_sua'),
    path('noi-bo/quan-tri/nguoi-dung/<int:nguoi_dung_id>/khoa', FormNguoiDung.as_view(thao_tac='khoa'), name='nguoi_dung_khoa'),
    path('noi-bo/quan-tri/', include('m2_san_pham_gia_si.urls')),
    path('dang-nhap', FormDangNhap.as_view(), name='dang_nhap'),
    path('dang-ky', FormDangKy.as_view(), name='dang_ky'),
    path('doi-mat-khau', FormDoiMatKhau.as_view(), name='doi_mat_khau'),
    path('dang-xuat', FormDangXuat.as_view(), name='dang_xuat'),
    # Người 2: KH-02..KH-05 (lát 2.1–2.6), NB-01 Đơn ngoại lệ (4.4), UC10/UC14 (5.1–5.4).
    path('', include('m3_ban_hang.urls')),
    path('', include('m6_hau_ban_hang.urls')),
    path('noi-bo/kho/xuat-kho', FormTrangTam.as_view(vai_tro=('KHO',), extra_context={'man_hinh': 'NB-02 – làm ở lát 3.3'})),
    path('noi-bo/tai-chinh/cong-no', FormTrangTam.as_view(vai_tro=('KE_TOAN',), extra_context={'man_hinh': 'NB-03 – làm ở lát 4.3'})),
    path('noi-bo/dashboard', FormTrangTam.as_view(vai_tro=('KE_TOAN', 'QUAN_TRI'), extra_context={'man_hinh': 'NB-05 – làm ở lát 7.3'})),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
