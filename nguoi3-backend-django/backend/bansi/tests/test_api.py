"""Kiểm lớp biên: phân quyền đăng nhập, ánh xạ lỗi sang mã HTTP, điểm nhận có chữ ký, trang giả lập."""
import json

from django.conf import settings
from django.test import override_settings

from bansi.dieu_khien.thanh_toan import DON, ThanhToanCtrl
from bansi.tich_hop.chu_ky import ky
from .khung import NenTest


class ApiTest(NenTest):
    def post(self, url, data=None):
        return self.client.post(url, json.dumps(data or {}), content_type="application/json")

    def test_can_dang_nhap_va_anh_xa_loi_http(self):
        self.assertEqual(self.client.get("/api/kho/ton").status_code, 401)
        self.client.force_login(self.ban)
        self.assertEqual(self.post("/api/kho/nhap").status_code, 403)   # NV bán hàng không nhập kho
        self.assertEqual(self.client.get("/api/kho/ton/KHONG-CO").status_code, 422)
        self.assertEqual(self.client.get("/api/kho/ton?tu_khoa=A-DEN").status_code, 200)

    def test_luong_nhap_kho_qua_api(self):
        self.ton(self.a, 10, 0, "60000.00")
        self.client.force_login(self.kho)
        pid = self.post("/api/kho/nhap").json()["id"]
        self.assertEqual(self.post(f"/api/kho/nhap/{pid}/dong", {"sku": "A-DEN-M", "so_luong": 10, "gia_von": 70000}).status_code, 200)
        kq = self.post(f"/api/kho/nhap/{pid}/xac-nhan").json()
        self.assertEqual(kq["trang_thai"], "DA_XAC_NHAN")
        ton = self.client.get("/api/kho/ton?tu_khoa=A-DEN-M").json()["dong"][0]
        self.assertEqual((ton["ton_thuc_te"], ton["gia_von_binh_quan"]), (20, 65000))

    def test_cong_gui_ket_qua_co_chu_ky_khong_can_dang_nhap(self):
        d = self.don("TRA_TRUOC", "CHO_THANH_TOAN", 2000000)
        tc = ThanhToanCtrl().tao_thanh_toan((DON, d.pk), None, self.khach.pk)
        body = {"ma_tham_chieu": tc["ma_tham_chieu"], "so_tien": 2000000, "ket_qua": "THANH_CONG"}
        sai = self.post("/tich-hop/cong-thanh-toan/ket-qua", {**body, "chu_ky": "sai"}).json()
        self.assertEqual(sai["trang_thai"], "CAN_DOI_SOAT")
        tc2 = ThanhToanCtrl().tao_thanh_toan((DON, d.pk), None, self.khach.pk)
        body["ma_tham_chieu"] = tc2["ma_tham_chieu"]
        dung = self.post("/tich-hop/cong-thanh-toan/ket-qua", {**body, "chu_ky": ky(settings.BANSI_KHOA_CONG, tc2["ma_tham_chieu"], "2000000", "THANH_CONG")}).json()
        self.assertEqual(dung["trang_thai"], "THANH_CONG")
        d.refresh_from_db()
        self.assertEqual(d.trang_thai, "SAN_SANG_XUAT")

    def test_webhook_van_chuyen_sai_chu_ky_bi_tu_choi(self):
        self.assertEqual(self.post("/tich-hop/van-chuyen/webhook", {"ma_van_don": "VC-1", "trang_thai": "THANH_CONG", "chu_ky": "sai"}).status_code, 403)

    def test_gia_lap_chi_chay_khi_debug(self):
        d = self.don("TRA_TRUOC", "CHO_THANH_TOAN", 1000000)
        tc = ThanhToanCtrl().tao_thanh_toan((DON, d.pk), None, self.khach.pk)
        with override_settings(DEBUG=False):
            self.assertEqual(self.post("/gia-lap/cong-thanh-toan/gui-ket-qua", {"ma_tham_chieu": tc["ma_tham_chieu"], "ket_qua": "THANH_CONG"}).status_code, 404)
        with override_settings(DEBUG=True):
            kq = self.post("/gia-lap/cong-thanh-toan/gui-ket-qua", {"ma_tham_chieu": tc["ma_tham_chieu"], "ket_qua": "THANH_CONG"}).json()
        self.assertEqual(kq["trang_thai"], "THANH_CONG")
