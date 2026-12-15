from django.urls import path
from .views import ketQuaCongThanhToan, webhookVanChuyen

app_name = 'tich_hop'
urlpatterns = [
    path('tich-hop/van-chuyen/webhook', webhookVanChuyen, name='webhook_van_chuyen'),
    path('tich-hop/cong-thanh-toan/ket-qua', ketQuaCongThanhToan, name='ket_qua_cong_thanh_toan'),
]
