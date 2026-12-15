from django.urls import path
from .views import TrangGiaLapCongThanhToan, TrangGiaLapHoanTien, TrangGiaLapVanChuyen

app_name = 'gia_lap'
urlpatterns = [
    path('gia-lap/van-chuyen', TrangGiaLapVanChuyen.as_view(), name='van_chuyen'),
    path('gia-lap/van-chuyen/loi-ket-noi', TrangGiaLapVanChuyen.as_view(thao_tac='loi_ket_noi'), name='loi_ket_noi'),
    path('gia-lap/cong-thanh-toan', TrangGiaLapCongThanhToan.as_view(), name='cong_thanh_toan'),
    path('gia-lap/cong-thanh-toan/khong-gui-ket-qua', TrangGiaLapCongThanhToan.as_view(thao_tac='khong_gui_ket_qua'),
         name='khong_gui_ket_qua'),
    path('gia-lap/cong-thanh-toan/hoan-tien', TrangGiaLapHoanTien.as_view(), name='hoan_tien'),
]
