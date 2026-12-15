from django.urls import path
from django.views.generic import RedirectView
from .views import FormNhapKho, FormTraCuuTon, FormXuatKho, FormGiaoHang, FormNhanHangTra, FormKiemKe

app_name = 'm4'
urlpatterns = [
    path('noi-bo/ban-hang/giao-hang', FormGiaoHang.as_view(), name='giao_hang'),
    path('noi-bo/ban-hang/giao-hang/<int:donId>/tao-van-don', FormGiaoHang.as_view(thao_tac='tao_van_don'), name='tao_van_don'),
    path('noi-bo/ban-hang/giao-hang/<int:donId>/ban-giao', FormGiaoHang.as_view(thao_tac='ban_giao'), name='ban_giao'),
    path('noi-bo/ban-hang/giao-hang/<int:donId>/cap-nhat-thu-cong', FormGiaoHang.as_view(thao_tac='cap_nhat_thu_cong'), name='cap_nhat_thu_cong'),
    path('noi-bo/kho/xuat-kho', FormXuatKho.as_view(), name='xuat_kho'),
    path('noi-bo/kho/xuat-kho/<int:donId>', FormXuatKho.as_view(), name='chi_tiet_xuat'),
    path('noi-bo/kho/xuat-kho/<int:donId>/bat-dau', FormXuatKho.as_view(thao_tac='bat_dau'), name='bat_dau_xuat'),
    path('noi-bo/kho/xuat-kho/<int:donId>/quet', FormXuatKho.as_view(thao_tac='quet'), name='quet_xuat'),
    path('noi-bo/kho/xuat-kho/<int:donId>/xac-nhan', FormXuatKho.as_view(thao_tac='xac_nhan'), name='xac_nhan_xuat'),
    path('noi-bo/ton-kho', FormTraCuuTon.as_view(), name='tra_cuu_ton'),
    path('noi-bo/ton-kho/<str:sku>', FormTraCuuTon.as_view(), name='chi_tiet_ton'),
    path('noi-bo/kho/nhap-thanh-pham', FormNhapKho.as_view(), name='nhap_kho'),
    path('noi-bo/kho/nhap-thanh-pham/tao', FormNhapKho.as_view(thao_tac='tao'), name='tao_nhap'),
    path('noi-bo/kho/nhap-thanh-pham/<str:maPhieu>', FormNhapKho.as_view(), name='phieu_nhap'),
    path('noi-bo/kho/nhap-thanh-pham/<str:maPhieu>/xac-nhan', FormNhapKho.as_view(thao_tac='xac_nhan'), name='xac_nhan_nhap'),
    # UC17 (lát 5.2): NB-02 tab Nhận hàng trả/hoàn.
    path('noi-bo/kho/nhan-hang', FormNhanHangTra.as_view(), name='nhan_hang'),
    path('noi-bo/kho/nhan-hang/<str:maPhieu>', FormNhanHangTra.as_view(), name='nhan_hang_phieu'),
    # UC18 (lát 6.1): NB-02 tab Kiểm kê (NV kho); Kế toán xem, duyệt/từ chối ở khu vực tài chính.
    path('noi-bo/kho/kiem-ke', FormKiemKe.as_view(), name='kiem_ke'),
    path('noi-bo/kho/kiem-ke/<str:maPhieu>', FormKiemKe.as_view(), name='phieu_kiem_ke'),
    path('noi-bo/kho/kiem-ke/<str:maPhieu>/dem-lai', FormKiemKe.as_view(thao_tac='dem_lai'), name='dem_lai'),
    path('noi-bo/kho/kiem-ke/<str:maPhieu>/chot-dem', FormKiemKe.as_view(thao_tac='chot_dem'), name='chot_dem'),
    path('noi-bo/kho/kiem-ke/<str:maPhieu>/duyet', FormKiemKe.as_view(thao_tac='duyet'), name='duyet_kiem_ke'),
    path('noi-bo/kho/kiem-ke/<str:maPhieu>/tu-choi', FormKiemKe.as_view(thao_tac='tu_choi'), name='tu_choi_kiem_ke'),
    # Đường dẫn cũ của Kế toán (lượt 6.1) chuyển hướng 302 về tab Kiểm kê NB-02.
    path('noi-bo/tai-chinh/kiem-ke', RedirectView.as_view(url='/noi-bo/kho/kiem-ke', permanent=False)),
    path('noi-bo/tai-chinh/kiem-ke/<str:maPhieu>',
         RedirectView.as_view(url='/noi-bo/kho/kiem-ke/%(maPhieu)s', permanent=False)),
]
