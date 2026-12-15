from django.urls import path
from .views import FormChiPhi, FormCongNo, FormCongNoCaNhan, FormDoiSoat, FormGhiThu, FormHoanTien, FormThanhToan

app_name = 'm5'
urlpatterns = [
    path('thanh-toan/don/<str:maDon>', FormThanhToan.as_view(thao_tac='don'), name='thanh_toan_don'),
    path('thanh-toan/khoan-phai-thu/<int:khoanId>', FormThanhToan.as_view(thao_tac='tra_no'), name='tra_no'),
    path('thanh-toan/quay-ve', FormThanhToan.as_view(thao_tac='ket_qua'), name='ket_qua_thanh_toan'),
    path('noi-bo/tai-chinh/ghi-thu', FormGhiThu.as_view(), name='ghi_thu'),
    path('cong-no', FormCongNoCaNhan.as_view(), name='cong_no_ca_nhan'),
    # Lát 4.8: giao dịch Cần đối soát (Q3, Hình 3.15).
    path('noi-bo/tai-chinh/doi-soat/<int:gdId>/xac-nhan', FormDoiSoat.as_view(thao_tac='xac_nhan'),
         name='xac_nhan_doi_soat'),
    path('noi-bo/tai-chinh/doi-soat/<int:gdId>/tu-choi', FormDoiSoat.as_view(thao_tac='tu_choi'),
         name='tu_choi_doi_soat'),
    path('noi-bo/tai-chinh/cong-no', FormCongNo.as_view(), name='cong_no'),
    path('noi-bo/tai-chinh/cong-no/<int:khachId>', FormCongNo.as_view(), name='cong_no_khach'),
    path('noi-bo/tai-chinh/cong-no/<int:khachId>/nhac-no', FormCongNo.as_view(thao_tac='nhac_no'), name='nhac_no'),
    # UC21 (docs/03 mục 3.5).
    path('noi-bo/tai-chinh/hoan-tien', FormHoanTien.as_view(), name='hoan_tien'),
    path('noi-bo/tai-chinh/hoan-tien/<int:deNghiId>', FormHoanTien.as_view(), name='chi_tiet_hoan_tien'),
    path('noi-bo/tai-chinh/hoan-tien/<int:deNghiId>/duyet', FormHoanTien.as_view(thao_tac='duyet'), name='duyet_hoan'),
    path('noi-bo/tai-chinh/hoan-tien/<int:deNghiId>/tu-choi', FormHoanTien.as_view(thao_tac='tu_choi'),
         name='tu_choi_hoan'),
    path('noi-bo/tai-chinh/hoan-tien/<int:deNghiId>/thuc-hien', FormHoanTien.as_view(thao_tac='thuc_hien'),
         name='thuc_hien_hoan'),
    # UC22 (docs/03 mục 3.5).
    path('noi-bo/tai-chinh/chi-phi', FormChiPhi.as_view(), name='chi_phi'),
    path('noi-bo/tai-chinh/chi-phi/<int:chiPhiId>/sua', FormChiPhi.as_view(thao_tac='sua'), name='sua_chi_phi'),
    path('noi-bo/tai-chinh/chi-phi/<int:chiPhiId>/huy', FormChiPhi.as_view(thao_tac='huy'), name='huy_chi_phi'),
]
