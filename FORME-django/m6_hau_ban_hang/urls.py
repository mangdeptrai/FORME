"""M6 Hậu bán hàng – UC10, UC14 (docs/03 mục 3.3)."""
from django.urls import path

from .views import FormAnhBangChung, FormXetDuyetYeuCau, FormYeuCauHuyTra

app_name = 'm6'
urlpatterns = [
    path('don-hang/<str:maDon>/yeu-cau', FormYeuCauHuyTra.as_view(), name='yeu_cau_huy_tra'),
    path('noi-bo/ban-hang/yeu-cau', FormXetDuyetYeuCau.as_view(), name='yeu_cau'),
    path('noi-bo/ban-hang/yeu-cau/<str:maYeuCau>', FormXetDuyetYeuCau.as_view(), name='chi_tiet_yeu_cau'),
    path('noi-bo/ban-hang/yeu-cau/<str:maYeuCau>/duyet', FormXetDuyetYeuCau.as_view(thao_tac='duyet'),
         name='duyet_yeu_cau'),
    path('noi-bo/ban-hang/yeu-cau/<str:maYeuCau>/tu-choi', FormXetDuyetYeuCau.as_view(thao_tac='tu_choi'),
         name='tu_choi_yeu_cau'),
    path('noi-bo/ban-hang/yeu-cau/<str:maYeuCau>/lap-de-nghi-hoan',
         FormXetDuyetYeuCau.as_view(thao_tac='lap_de_nghi_hoan'), name='lap_de_nghi_hoan_yeu_cau'),
    path('noi-bo/ban-hang/yeu-cau/<str:maYeuCau>/anh/<str:tenTep>', FormAnhBangChung.as_view(),
         name='anh_bang_chung'),
    path('noi-bo/ban-hang/yeu-cau/<str:maYeuCau>/dong-phan-thieu',
         FormXetDuyetYeuCau.as_view(thao_tac='dong_phan_thieu'), name='dong_phan_thieu_yeu_cau'),
    path('noi-bo/ban-hang/yeu-cau/<str:maYeuCau>/chuyen-sang-tra',
         FormXetDuyetYeuCau.as_view(thao_tac='chuyen_sang_tra'), name='chuyen_sang_tra_yeu_cau'),
    path('noi-bo/ban-hang/yeu-cau/<str:maYeuCau>/van-don-doi',
         FormXetDuyetYeuCau.as_view(thao_tac='tao_van_don_doi'), name='tao_van_don_doi'),
    path('noi-bo/ban-hang/yeu-cau/<str:maYeuCau>/ban-giao-doi',
         FormXetDuyetYeuCau.as_view(thao_tac='ban_giao_doi'), name='ban_giao_doi'),
]
