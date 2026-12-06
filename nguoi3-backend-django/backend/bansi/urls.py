"""Đường dẫn của phần Người 3. Mỗi dòng: đường dẫn, tên, hàm (người dùng, body, query, **url), phương thức."""
from datetime import date

from django.urls import path

from . import views as v
from .dieu_khien.giao_hang import GiaoHangCtrl
from .dieu_khien.kho import KhoCtrl
from .dieu_khien.thanh_toan import DON, KHOAN, ThanhToanCtrl

kho, giao, tt = KhoCtrl(), GiaoHangCtrl(), ThanhToanCtrl()
POST, GET = ("POST",), ("GET",)


def r(duong_dan, ten, ham, cho_phep=POST):
    return path(duong_dan, v.api(cho_phep)(ham), name=ten)


urlpatterns = [
    path("api/dang-nhap", v.dang_nhap_view, name="dang_nhap"),
    path("api/dang-xuat", v.dang_xuat_view, name="dang_xuat"),
    path("api/toi", v.toi_la_ai, name="toi"),
    # UC29 tra cứu tồn kho
    r("api/kho/ton", "kho_ton", lambda u, b, q: kho.tra_cuu_ton(q.get("tu_khoa", ""), u), GET),
    r("api/kho/ton/<str:sku>", "kho_ton_chi_tiet", lambda u, b, q, sku: kho.chi_tiet_ton(sku, u), GET),
    # UC15 nhập kho thành phẩm
    r("api/kho/nhap", "kho_nhap_tao", lambda u, b, q: kho.tao_phieu_nhap(u)),
    r("api/kho/nhap/<int:pid>/dong", "kho_nhap_dong", lambda u, b, q, pid: kho.them_dong_nhap(pid, b["sku"], int(b["so_luong"]), b["gia_von"])),
    r("api/kho/nhap/<int:pid>/xac-nhan", "kho_nhap_xac_nhan", lambda u, b, q, pid: kho.xac_nhan_nhap_kho(pid, u)),
    # UC16 xuất kho theo đơn
    r("api/kho/xuat/<int:don_id>/chuan-bi", "kho_xuat_chuan_bi", lambda u, b, q, don_id: kho.bat_dau_chuan_bi(don_id, u)),
    r("api/kho/xuat/<int:don_id>/xac-nhan", "kho_xuat_xac_nhan", lambda u, b, q, don_id: kho.xac_nhan_xuat(don_id, b.get("ds_quet", []), u)),
    # UC17 nhận hàng trả, hàng hoàn
    r("api/kho/nhan-hang/<int:pid>", "kho_nhan_hang", lambda u, b, q, pid: kho.mo_lenh_nhan_hang(pid, u), GET),
    r("api/kho/nhan-hang/<int:pid>/xac-nhan", "kho_nhan_hang_xac_nhan", lambda u, b, q, pid: kho.xac_nhan_phan_loai(pid, b["ds_kiem_nhan"], u, b.get("bien_ban"))),
    # UC18 kiểm kê
    r("api/kho/kiem-ke", "kho_kk_lap", lambda u, b, q: kho.lap_phieu_kiem_ke(u, b["ds_bien_the_id"])),
    r("api/kho/kiem-ke/<int:pid>/bat-dau-dem", "kho_kk_bat_dau", lambda u, b, q, pid: {"ton_so_sach": kho.bat_dau_dem(pid, b["bien_the_id"], u)}),
    r("api/kho/kiem-ke/<int:pid>/chot-dem", "kho_kk_chot", lambda u, b, q, pid: kho.chot_dem(pid, b["bien_the_id"], int(b["ton_thuc_dem"]), u)),
    r("api/kho/kiem-ke/<int:pid>/gui-duyet", "kho_kk_gui", lambda u, b, q, pid: kho.gui_duyet(pid, u)),
    r("api/kho/kiem-ke/<int:pid>/duyet", "kho_kk_duyet", lambda u, b, q, pid: kho.duyet_kiem_ke(pid, u)),
    r("api/kho/kiem-ke/<int:pid>/tu-choi", "kho_kk_tu_choi", lambda u, b, q, pid: kho.tu_choi_kiem_ke(pid, u, b.get("ly_do"))),
    # UC13 giao hàng
    r("api/giao-hang", "giao_ds", lambda u, b, q: giao.danh_sach_don_giao_hang(u), GET),
    r("api/giao-hang/<int:don_id>/van-don", "giao_van_don", lambda u, b, q, don_id: giao.tao_van_don(don_id, int(b.get("so_kien", 1)), u)),
    r("api/giao-hang/<int:don_id>/van-don-thu-cong", "giao_van_don_tc", lambda u, b, q, don_id: giao.tao_van_don_thu_cong(don_id, b["ma_van_don"], b["don_vi_van_chuyen"], u)),
    r("api/giao-hang/<int:don_id>/ban-giao", "giao_ban_giao", lambda u, b, q, don_id: giao.ban_giao(don_id, u)),
    r("api/giao-hang/cap-nhat-thu-cong", "giao_cap_nhat_tc", lambda u, b, q: giao.cap_nhat_thu_cong(b["ma_van_don"], b["trang_thai"], b.get("ly_do"), b.get("chung_tu"), u)),
    # UC08 thanh toán trực tuyến (khách hàng)
    r("api/thanh-toan/don/<int:don_id>", "tt_don", lambda u, b, q, don_id: tt.tao_thanh_toan((DON, don_id), None, u)),
    r("api/thanh-toan/khoan/<int:khoan_id>", "tt_khoan", lambda u, b, q, khoan_id: tt.tao_thanh_toan((KHOAN, khoan_id), int(b["so_tien"]), u)),
    r("api/thanh-toan/ket-qua/<str:ma>", "tt_ket_qua", lambda u, b, q, ma: tt.lay_ket_qua(ma, u), GET),
    # UC19 ghi nhận thanh toán thủ công, UC21 hoàn tiền (kế toán)
    r("api/thanh-toan/ghi-thu", "tt_ghi_thu", lambda u, b, q: tt.ghi_thu((b["loai"], b["id"]), b["so_tien"], b["phuong_thuc"], date.fromisoformat(b["ngay_thu"]), b["ma_tham_chieu"], b.get("chung_tu"), u)),
    r("api/thanh-toan/tien-cho-hoan", "tt_tien_cho_hoan", lambda u, b, q: tt.danh_sach_tien_cho_hoan(u), GET),
    r("api/thanh-toan/doi-soat/<int:gid>", "tt_doi_soat", lambda u, b, q, gid: tt.quyet_dinh_doi_soat(gid, bool(b["hop_le"]), u)),
    r("api/hoan-tien", "hoan_ds", lambda u, b, q: tt.danh_sach_de_nghi_cho_duyet(u), GET),
    r("api/hoan-tien/<int:did>/duyet", "hoan_duyet", lambda u, b, q, did: tt.duyet_hoan_tien(did, u)),
    r("api/hoan-tien/<int:did>/tu-choi", "hoan_tu_choi", lambda u, b, q, did: tt.tu_choi_hoan_tien(did, u, b.get("ly_do"))),
    r("api/hoan-tien/<int:did>/thuc-hien", "hoan_thuc_hien", lambda u, b, q, did: tt.thuc_hien_hoan(did, u, {int(k): tuple(x) for k, x in b.get("thu_cong", {}).items()})),
    # Điểm nhận từ hệ thống ngoài (chữ ký HMAC) và trang giả lập
    path("tich-hop/cong-thanh-toan/ket-qua", v.tich_hop(v.nhan_ket_qua_cong)),
    path("tich-hop/van-chuyen/webhook", v.tich_hop(v.nhan_webhook_van_chuyen)),
    path("gia-lap/cong-thanh-toan/gui-ket-qua", v.gia_lap(v.gia_lap_gui_ket_qua_cong)),
    path("gia-lap/cong-thanh-toan/ket-qua-hoan", v.gia_lap(v.gia_lap_ket_qua_hoan)),
    path("gia-lap/van-chuyen/cap-nhat", v.gia_lap(v.gia_lap_cap_nhat_van_chuyen)),
    path("gia-lap/van-chuyen/khong-phan-hoi", v.gia_lap(v.gia_lap_van_chuyen_khong_phan_hoi)),
]
