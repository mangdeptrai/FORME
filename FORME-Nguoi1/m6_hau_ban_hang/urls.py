"""Đường dẫn M6 theo docs/03 mục 3.6."""
from django.urls import path

from .views import FormXetDuyetYeuCau, FormYeuCauHuyTra

app_name = 'm6'
urlpatterns = [
    path('don-hang/<str:ma_don>/yeu-cau', FormYeuCauHuyTra.as_view(), name='gui_yeu_cau'),
    path('noi-bo/ban-hang/yeu-cau', FormXetDuyetYeuCau.as_view(), name='yeu_cau'),
    path('noi-bo/ban-hang/yeu-cau/<str:ma_yeu_cau>', FormXetDuyetYeuCau.as_view(thao_tac='chi_tiet'), name='chi_tiet_yeu_cau'),
    path('noi-bo/ban-hang/yeu-cau/<str:ma_yeu_cau>/duyet', FormXetDuyetYeuCau.as_view(thao_tac='duyet'), name='duyet'),
    path('noi-bo/ban-hang/yeu-cau/<str:ma_yeu_cau>/tu-choi', FormXetDuyetYeuCau.as_view(thao_tac='tu_choi'), name='tu_choi'),
    path('noi-bo/ban-hang/yeu-cau/<str:ma_yeu_cau>/chuyen-sang-tra', FormXetDuyetYeuCau.as_view(thao_tac='chuyen_sang_tra'), name='chuyen_sang_tra'),
    path('noi-bo/ban-hang/yeu-cau/<str:ma_yeu_cau>/dong-phan-thieu', FormXetDuyetYeuCau.as_view(thao_tac='dong_phan_thieu'), name='dong_phan_thieu'),
    path('noi-bo/ban-hang/yeu-cau/<str:ma_yeu_cau>/chot', FormXetDuyetYeuCau.as_view(thao_tac='chot'), name='chot'),
    path('noi-bo/ban-hang/yeu-cau/<str:ma_yeu_cau>/lap-de-nghi-hoan', FormXetDuyetYeuCau.as_view(thao_tac='lap_de_nghi_hoan'), name='lap_de_nghi_hoan'),
]
