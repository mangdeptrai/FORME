"""Nhập bộ mẫu lịch sử 0.3 đã duyệt; không phải lớp nghiệp vụ của UC.

Chỉ lệnh này dựng trực tiếp chứng từ qua model. Các lát nghiệp vụ sau phải
hiện thực Ctrl riêng, không gọi hay tái sử dụng các hàm nhập mẫu ở đây.
"""
import os
import sys
from collections import Counter
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError, connection, transaction
from django.db.models import Sum
from django.utils import timezone

from m1_tai_khoan.models import KhachHang, LichSuHang, NguoiDung, NhanVien
from m2_san_pham_gia_si.models import (
    BacGiaSi, BienThe, ChinhSachHang, DanhMuc, HangKhachHang, SanPham,
)
from m3_ban_hang.models import (
    ChiTietDonHang, DonHang, GioHang, GiuHang, LichSuTrangThaiDon,
)
from m4_kho_giao_hang.models import (
    ChiTietPhieuNhap, ChiTietPhieuXuat, PhieuNhap, PhieuXuat, TonKho, VanDon,
)
from m5_tai_chinh_cong_no.models import (
    ButToanGhiNhan, GiaoDichThanhToan, KhoanPhaiThu,
)


class Command(BaseCommand):
    help = "Nạp bộ dữ liệu mẫu RPN3 đã duyệt; chạy lại chỉ kiểm tra, không ghi đè."

    def handle(self, *args, **options):
        # Python trên Windows có thể dùng cp1258 khi stdout/stderr là pipe.
        # Chỉ đổi mã hóa tiến trình; không sửa biến môi trường hay cấu hình máy.
        if os.name == "nt":
            for stream in (sys.stdout, sys.stderr):
                if hasattr(stream, "reconfigure"):
                    stream.reconfigure(encoding="utf-8")
        self._mat_khau = os.environ.get("MAT_KHAU_DEMO")
        if not self._mat_khau:
            raise CommandError("Thiếu MAT_KHAU_DEMO; không ghi dữ liệu.")
        self._cac_dong = []
        self._so_dong = Counter()
        self._tai_khoan = []
        try:
            with transaction.atomic():
                # Khóa kỹ thuật cho hai lệnh nạp đồng thời; không thêm bảng/cột.
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_xact_lock(%s)", [30612003])
                moc = PhieuNhap.objects.select_for_update().filter(
                    ma_phieu="PN-MAU-TP-0001"
                ).first()
                self._moi = moc is None
                if self._moi:
                    if any(model.objects.exists() for model in self._models()):
                        raise CommandError(
                            "CSDL đã có dữ liệu nghiệp vụ nhưng không có bộ mẫu đầy đủ; "
                            "không nạp chồng, không ghi đè."
                        )
                    self._t = timezone.now()
                else:
                    # Mốc T nằm trong chứng từ đã có, không trôi theo mỗi lần gọi.
                    self._t = moc.ngay_nhap + timedelta(days=10)
                    if timezone.localdate() >= self._ngay(self._t) + timedelta(days=9):
                        self.stderr.write("Bộ mẫu đã quá hạn sử dụng cho TC04. Chạy:")
                        self.stderr.write("python manage.py flush --no-input")
                        self.stderr.write("python manage.py nap_du_lieu_mau")
                        raise CommandError("Dừng nạp; không thay đổi dữ liệu.")
                self._nap()
                self._kiem_tra()
        except DatabaseError as exc:
            # Không đưa SQL/giá trị bản ghi (có thể chứa hash) ra màn hình.
            cause = getattr(exc, "__cause__", None)
            name = getattr(getattr(cause, "diag", None), "constraint_name", None)
            raise CommandError(
                "Nạp không thành công; đã rollback toàn bộ."
                + (f" Ràng buộc: {name}." if name else "")
            ) from None
        finally:
            self._mat_khau = None
        self.stdout.write(
            "Đã nạp dữ liệu mẫu trong một giao dịch."
            if self._moi else
            "Bộ mẫu đã tồn tại và còn hợp lệ; không ghi thêm hoặc thay đổi dữ liệu."
        )

    @staticmethod
    def _models():
        return [m for m in apps.get_models() if m._meta.app_label.startswith("m")
                and m._meta.app_label[:2] in {"m1", "m2", "m3", "m4", "m5", "m6"}]

    @staticmethod
    def _ngay(thoi_diem):
        return timezone.localdate(thoi_diem)

    def _dong(self, model, key, values, *, ban_dau=None, tai_khoan=False):
        """Định danh nhập mẫu; không phải thao tác nghiệp vụ dùng lại."""
        if self._moi:
            create_values = {**values, **(ban_dau or {})}
            auto_values = {}
            for field_name in list(create_values):
                field = model._meta.get_field(field_name)
                if getattr(field, "auto_now", False) or getattr(field, "auto_now_add", False):
                    auto_values[field_name] = create_values.pop(field_name)
            obj = model(**key, **create_values)
            if tai_khoan:
                obj.set_password(self._mat_khau)
            obj.save()
            # Ngoại lệ nhập lịch sử lần đầu đã duyệt, không đổi model auto_now*.
            if auto_values:
                model.objects.filter(pk=obj.pk).update(**auto_values)
                obj.refresh_from_db()
        else:
            try:
                obj = model.objects.select_for_update().get(**key)
            except (model.DoesNotExist, model.MultipleObjectsReturned):
                raise CommandError(
                    f"Bộ mẫu thiếu hoặc trùng dữ liệu ở {model._meta.db_table}; không ghi đè."
                ) from None
        self._cac_dong.append((model, obj.pk, {**key, **values}))
        self._so_dong[model._meta.label] += 1
        if tai_khoan:
            self._tai_khoan.append(obj)
        return obj

    def _nap(self):
        t = self._t
        ngay_hieu_luc = self._ngay(t) - timedelta(days=15)
        hang = {}
        for ma, ten, tu, den, ck, hm, no in [
            ("DONG", "Đồng", 0, 50000000, 0, 0, 0),
            ("BAC", "Bạc", 50000000, 150000000, 3, 20000000, 15),
            ("VANG", "Vàng", 150000000, None, 5, 50000000, 30),
        ]:
            hang[ma] = self._dong(HangKhachHang, {"ma_hang": ma}, {"ten_hang": ten})
            self._dong(ChinhSachHang,
                       {"hang_khach_hang": hang[ma], "ngay_hieu_luc": ngay_hieu_luc},
                       {"nguong_tu": Decimal(tu),
                        "nguong_den": Decimal(den) if den is not None else None,
                        "ty_le_chiet_khau": Decimal(ck), "han_muc": Decimal(hm),
                        "so_ngay_no": no})

        nv = {}
        for i, username, ten, role in [
            (1, "qtv", "Lê Văn An", "QUAN_TRI"),
            (2, "banhang", "Trần Minh Sơn", "BAN_HANG"),
            (3, "kho", "Đỗ Văn Nam", "KHO"),
            (4, "ketoan_mai", "Phạm Thị Mai", "KE_TOAN"),
            (5, "ketoan_ha", "Lê Thu Hà", "KE_TOAN"),
        ]:
            nv[username] = self._dong(NhanVien, {"ma_nhan_vien": f"NV-{i:05d}"},
                {"ten_dang_nhap": username, "ho_ten": ten,
                 "email": f"{username}@example.invalid", "so_dien_thoai": None,
                 "trang_thai": "HOAT_DONG", "so_lan_sai": 0, "khoa_den": None,
                 "phai_doi_mat_khau": False, "vai_tro": role,
                 "created_at": t - timedelta(days=12),
                 "updated_at": t - timedelta(days=12)}, tai_khoan=True)
        b = self._dong(KhachHang, {"ma_khach_hang": "KH-00125"},
            {"ten_dang_nhap": "cuahangb", "ho_ten": "Nguyễn Văn B",
             "email": "cuahangb@example.invalid", "so_dien_thoai": "0912345678",
             "trang_thai": "HOAT_DONG", "so_lan_sai": 0, "khoa_den": None,
             "phai_doi_mat_khau": False, "ten_cua_hang": "Cửa hàng B",
             "ma_so_thue": None, "dia_chi": "12 Phố Huế, Hai Bà Trưng, Hà Nội",
             "hang_khach_hang": hang["BAC"],
             "ngay_xet_hang": self._ngay(t - timedelta(days=8)),
             "created_at": t - timedelta(days=9), "updated_at": t - timedelta(days=8)},
            ban_dau={"hang_khach_hang": hang["DONG"]}, tai_khoan=True)
        self._dong(LichSuHang,
            {"khach_hang": b, "thoi_diem": t - timedelta(days=8)},
            {"hang_cu": hang["DONG"], "hang_moi": hang["BAC"],
             "ly_do": "UC27 A2: điều chỉnh thủ công lên Bạc để dựng lịch sử mẫu RPN3 đã duyệt.",
             "nguoi_thuc_hien": nv["qtv"]})
        if self._moi:
            b.hang_khach_hang = hang["BAC"]
            b.save(update_fields=["hang_khach_hang"])

        danh_muc = {}
        sp = {}
        for ma_dm, ten_dm, ma_sp, ten_sp, moq in [
            ("DM-AO", "Áo", "AO-A", "Áo thun A", 50),
            ("DM-QUAN", "Quần", "QUAN-K", "Quần kaki K", 30),
        ]:
            danh_muc[ma_dm] = self._dong(DanhMuc, {"ma_danh_muc": ma_dm},
                                       {"ten_danh_muc": ten_dm, "trang_thai": "DANG_DUNG"})
            sp[ma_sp] = self._dong(SanPham, {"ma_san_pham": ma_sp},
                {"ten_san_pham": ten_sp, "danh_muc": danh_muc[ma_dm], "moq": moq,
                 "mo_ta": None, "trang_thai": "DANG_BAN", "duong_dan_anh": None})
        for ma_sp, tu, den, gia in [
            ("AO-A", 50, 99, 120000), ("AO-A", 100, 299, 110000),
            ("AO-A", 300, None, 100000), ("QUAN-K", 30, None, 62120),
        ]:
            self._dong(BacGiaSi,
                {"san_pham": sp[ma_sp], "ngay_hieu_luc": ngay_hieu_luc, "so_luong_tu": tu},
                {"so_luong_den": den, "don_gia": Decimal(gia)})
        skus = []
        for ma_sp, sku, mau, size in [
            ("AO-A", "AO-A-DEN-M", "Đen", "M"),
            ("AO-A", "AO-A-DEN-L", "Đen", "L"),
            ("AO-A", "AO-A-TRANG-M", "Trắng", "M"),
            ("AO-A", "AO-A-TRANG-L", "Trắng", "L"),
            ("QUAN-K", "QUAN-K-BE-30", "Be", "30"),
        ]:
            skus.append(self._dong(BienThe, {"sku": sku},
                {"san_pham": sp[ma_sp], "mau_sac": mau,
                 "kich_thuoc": size, "trang_thai": "DANG_BAN"}))

        nhap_luc = t - timedelta(days=10)
        pn = self._dong(PhieuNhap, {"ma_phieu": "PN-MAU-TP-0001"},
            {"loai": "THANH_PHAM", "ngay_nhap": nhap_luc, "nhan_vien": nv["kho"],
             "yeu_cau_huy_tra": None, "phieu_xuat_goc": None,
             "trang_thai": "DA_XAC_NHAN", "ngay_xac_nhan": nhap_luc + timedelta(hours=1)})
        for sku in skus:
            la_ao = sku.san_pham_id == sp["AO-A"].pk
            gia_von = Decimal(70000 if la_ao else 45000)
            self._dong(ChiTietPhieuNhap, {"phieu_nhap": pn, "bien_the": sku},
                {"so_luong": 500 if la_ao else 200, "gia_von_don_vi": gia_von,
                 "so_luong_loi": 0, "so_luong_khong_nhan": 0,
                 "gia_von_binh_quan_sau": gia_von})

        for ma_don, tao_luc, giao_luc, thu_luc, da_thu in [
            ("DH-2609-0051", t-timedelta(days=7), t-timedelta(days=6), t-timedelta(days=5), 17222000),
            ("DH-2610-0087", t-timedelta(days=5)+timedelta(hours=1), t-timedelta(days=4), t-timedelta(days=3), 15222000),
            ("DH-2610-0110", t-timedelta(days=3)+timedelta(hours=1), t-timedelta(days=2), t-timedelta(days=1), 13222000),
            ("DH-2611-0142", t, None, None, None),
        ]:
            hoan_thanh = giao_luc is not None
            lines = [(sku, 40, Decimal(110000)) for sku in skus[:4]] if hoan_thanh else [(skus[4], 39, Decimal(62120))]
            tien_hang = sum(sl*gia for sku, sl, gia in lines)
            # BR03: chỉ dựng fixture theo quy tắc ROUND_HALF_UP đã duyệt.
            # UC07 phải hiện thực riêng ở lát 2.3, không gọi lệnh nạp này.
            chiet_khau = (tien_hang*Decimal("0.03")).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
            tong = tien_hang-chiet_khau+Decimal(150000)
            don = self._dong(DonHang, {"ma_don": ma_don},
                {"khach_hang": b, "hinh_thuc_tt": "MUA_CHIU",
                 "trang_thai": "HOAN_THANH" if hoan_thanh else "SAN_SANG_XUAT",
                 # Không dùng trường trạng thái TT của đơn trả trước cho công nợ.
                 "trang_thai_tt": "CHUA_THU", "ten_nguoi_nhan": "Nguyễn Văn B",
                 "sdt_nhan": "0912345678", "dia_chi_nhan": b.dia_chi,
                 "ma_hang_ap_dung": "BAC", "ty_le_chiet_khau": Decimal(3),
                 "so_ngay_no": 15, "tien_hang": tien_hang,
                 "tien_chiet_khau": chiet_khau, "phi_van_chuyen": Decimal(150000),
                 "tong_thanh_toan": tong, "han_giu_hang": None,
                 "ly_do_ngoai_le": None, "so_lan_giu_lai": 0,
                 "ngay_vao_ngoai_le": None, "ngay_giao_thanh_cong": giao_luc,
                 "created_at": tao_luc})
            states = [("SAN_SANG_XUAT", tao_luc, b)]
            if hoan_thanh:
                states += [("DANG_CHUAN_BI", giao_luc-timedelta(hours=5), nv["kho"]),
                           ("DA_XUAT", giao_luc-timedelta(hours=4), nv["kho"]),
                           ("DANG_GIAO", giao_luc-timedelta(hours=2), nv["banhang"]),
                           ("HOAN_THANH", giao_luc, None)]
            old = None
            for state, moment, actor in states:
                self._dong(LichSuTrangThaiDon, {"don_hang": don, "trang_thai_moi": state},
                    {"trang_thai_cu": old, "ly_do": "Nhập lịch sử dữ liệu mẫu RPN3 đã duyệt.",
                     "nguoi_thuc_hien": actor, "thoi_diem": moment})
                old = state
            for sku, sl, gia in lines:
                self._dong(ChiTietDonHang, {"don_hang": don, "bien_the": sku},
                           {"so_luong": sl, "don_gia_si": gia, "thanh_tien": sl*gia})
                self._dong(GiuHang, {"don_hang": don, "bien_the": sku},
                    {"yeu_cau_huy_tra": None, "so_luong": sl,
                     "trang_thai": "DA_XUAT" if hoan_thanh else "DANG_GIU", "het_han_luc": None})
            if not hoan_thanh:
                continue
            px = self._dong(PhieuXuat, {"ma_phieu": "PX-"+ma_don},
                {"loai": "BAN_HANG", "don_hang": don, "yeu_cau_huy_tra": None,
                 "ngay_xuat": giao_luc-timedelta(hours=4), "tong_gia_von": Decimal(11200000),
                 "nhan_vien": nv["kho"], "trang_thai": "DA_XAC_NHAN",
                 "ngay_xac_nhan": giao_luc-timedelta(hours=4)})
            for sku, sl, gia in lines:
                self._dong(ChiTietPhieuXuat, {"phieu_xuat": px, "bien_the": sku},
                           {"so_luong": sl, "gia_von_don_vi": Decimal(70000)})
            self._dong(VanDon, {"ma_van_don": "VD-"+ma_don},
                {"don_hang": don, "yeu_cau_huy_tra": None, "don_vi_van_chuyen": "Vận chuyển giả lập",
                 "trang_thai": "THANH_CONG", "ngay_ban_giao": giao_luc-timedelta(hours=2),
                 "ngay_giao_thanh_cong": giao_luc})
            self._dong(ButToanGhiNhan, {"don_hang": don, "loai": "BAN_HANG"},
                {"yeu_cau_huy_tra": None, "ngay_ghi_nhan": self._ngay(giao_luc),
                 "doanh_thu": tien_hang, "chiet_khau": chiet_khau, "hang_tra_lai": Decimal(0),
                 "gia_von": Decimal(11200000), "giam_cong_no": Decimal(0)})
            khoan = self._dong(KhoanPhaiThu, {"don_hang": don},
                {"khach_hang": b, "so_tien_goc": tong, "so_du": tong-Decimal(da_thu),
                 "ngay_ghi_nhan": self._ngay(giao_luc),
                 "ngay_den_han": self._ngay(giao_luc)+timedelta(days=15),
                 "trang_thai": "TAT_TOAN" if tong == da_thu else "CHUA_DEN_HAN"})
            self._dong(GiaoDichThanhToan, {"ma_tham_chieu": "THU-"+ma_don},
                {"loai": "THU", "phuong_thuc": "CHUYEN_KHOAN", "so_tien": Decimal(da_thu),
                 "trang_thai": "THANH_CONG", "don_hang": None, "khoan_phai_thu": khoan,
                 "de_nghi_hoan_tien": None, "giao_dich_goc": None,
                 "chung_tu": None, "nguoi_xac_nhan": nv["ketoan_mai"], "thoi_diem": thu_luc})

        for sku in skus:
            nhap = ChiTietPhieuNhap.objects.filter(bien_the=sku, phieu_nhap__trang_thai="DA_XAC_NHAN").aggregate(sl=Sum("so_luong"))["sl"] or 0
            xuat = ChiTietPhieuXuat.objects.filter(bien_the=sku, phieu_xuat__trang_thai="DA_XAC_NHAN").aggregate(sl=Sum("so_luong"))["sl"] or 0
            giu = GiuHang.objects.filter(bien_the=sku, trang_thai="DANG_GIU").aggregate(sl=Sum("so_luong"))["sl"] or 0
            la_ao = sku.san_pham_id == sp["AO-A"].pk
            self._dong(TonKho, {"bien_the": sku},
                {"ton_thuc_te": nhap-xuat, "ton_da_giu": giu,
                 "gia_von_binh_quan": Decimal(70000 if la_ao else 45000),
                 "updated_at": t-timedelta(days=2, hours=4) if la_ao else t})
        self._dong(GioHang, {"khach_hang": b}, {"updated_at": t})

    def _kiem_tra(self):
        for model, pk, values in self._cac_dong:
            obj = model.objects.get(pk=pk)
            for name, expected in values.items():
                field = model._meta.get_field(name)
                actual = getattr(obj, field.attname)
                if field.is_relation and expected is not None:
                    expected = expected.pk
                if actual != expected:
                    raise CommandError(
                        f"Bộ mẫu đã thay đổi ở {model._meta.db_table}.{name}; không ghi đè."
                    )
        counts = dict(self._so_dong)
        counts[NguoiDung._meta.label] = 6
        for model in self._models():
            if model.objects.count() != counts.get(model._meta.label, 0):
                raise CommandError(
                    f"Số dòng {model._meta.db_table} khác bộ mẫu; không nạp chồng."
                )
        for account in self._tai_khoan:
            if not account.check_password(self._mat_khau):
                raise CommandError("Tài khoản mẫu đã thay đổi thông tin xác thực; không ghi đè.")
