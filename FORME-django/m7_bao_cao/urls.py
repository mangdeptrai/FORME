from django.urls import path

from .views import FormBaoCao

app_name = 'm7'
# UC23.1–UC23.4 (docs/03): trang Báo cáo chọn loại, kỳ hoặc ngày chốt, bộ lọc; xuất file ?dinhDang=xlsx|pdf.
urlpatterns = [
    path('noi-bo/dashboard', FormBaoCao.as_view(dashboard=True), name='dashboard'),  # UC24, NB-05 (lát 7.3).
    path('noi-bo/bao-cao/<str:loai>', FormBaoCao.as_view(), name='bao_cao'),
    path('noi-bo/bao-cao/<str:loai>/xuat', FormBaoCao.as_view(xuat=True), name='xuat_bao_cao'),
]
