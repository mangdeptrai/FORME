"""Lớp biên (Form*): nhận JSON, gọi lớp điều khiển, trả JSON. Giao diện HTML gọi các đường dẫn trong urls.py."""
import dataclasses
import json
from datetime import date, datetime
from decimal import Decimal
from functools import wraps

from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Model
from django.http import Http404, JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.csrf import csrf_exempt

from .dieu_khien.giao_hang import GiaoHangCtrl
from .loi import KhongCoQuyen, LoiNghiepVu
from .tich_hop import chu_ky
from .tich_hop.cong_thanh_toan import cong
from .tich_hop.van_chuyen import van_chuyen, VanChuyenKhongPhanHoi
from .dieu_khien.thanh_toan import ThanhToanCtrl
from .models import GiaoDichThanhToan, NguoiDung, NhanVien


def ra_dict(x):
    """Chuyển kết quả của lớp điều khiển (model, dataclass, dict, list) thành cấu trúc JSON."""
    if isinstance(x, Model):
        return {f.attname: ra_dict(getattr(x, f.attname)) for f in x._meta.concrete_fields if f.name != "password"}
    if dataclasses.is_dataclass(x):
        return {f.name: ra_dict(getattr(x, f.name)) for f in dataclasses.fields(x)}
    if isinstance(x, dict):
        return {k: ra_dict(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, set)) or hasattr(x, "__iter__") and not isinstance(x, (str, bytes)):
        return [ra_dict(v) for v in x]
    if isinstance(x, Decimal):
        return int(x) if x == x.to_integral() else str(x)
    if isinstance(x, (datetime, date)):
        return x.isoformat()
    return x


def _loi(thong_bao, ma):
    return JsonResponse({"loi": thong_bao}, status=ma)


def api(cho_phep=("POST",), can_dang_nhap=True):
    """Bọc một hàm (nguoi_dung_id, body, query, **url) thành view JSON; ánh xạ lỗi nghiệp vụ sang mã HTTP."""
    def boc(ham):
        @wraps(ham)
        def view(request, **kw):
            if request.method not in cho_phep:
                return _loi("Phương thức không được hỗ trợ", 405)
            if can_dang_nhap and not request.user.is_authenticated:
                return _loi("Chưa đăng nhập", 401)
            try:
                body = json.loads(request.body or b"{}") if request.method == "POST" else {}
                return JsonResponse(ra_dict(ham(request.user.pk, body, request.GET, **kw)), safe=False)
            except KhongCoQuyen as e:
                return _loi(str(e), 403)
            except LoiNghiepVu as e:
                return _loi(str(e), 422)
            except ObjectDoesNotExist:
                return _loi("Không tìm thấy dữ liệu", 404)
            except VanChuyenKhongPhanHoi as e:
                return _loi(f"{e}. Nhập mã vận đơn thủ công (UC13 A1)", 502)
            except (KeyError, ValueError, TypeError) as e:
                return _loi(f"Dữ liệu gửi lên không hợp lệ: {e}", 400)
        # Giao diện tĩnh gọi API không có token CSRF: bỏ kiểm CSRF khi DEBUG; khi triển khai thật (DEBUG tắt) CSRF được bật lại.
        return csrf_exempt(view) if settings.DEBUG else view
    return boc


def vai_tro_cua(user):
    nv = NhanVien.objects.filter(pk=user.pk).first()
    return nv.vai_tro if nv else "KHACH_HANG"


def _thong_tin(user):
    return {"id": user.pk, "ten_dang_nhap": user.username, "ho_ten": user.ho_ten or user.username, "vai_tro": vai_tro_cua(user)}


@csrf_exempt
def dang_nhap_view(request):
    """POST {ten_dang_nhap, mat_khau}: mở phiên đăng nhập (cookie phiên). Lớp xác thực đầy đủ thuộc Người 1; đây là bản tối thiểu để chạy thử."""
    if request.method != "POST":
        return _loi("Phương thức không được hỗ trợ", 405)
    try:
        b = json.loads(request.body or b"{}")
    except ValueError:
        return _loi("Dữ liệu gửi lên không hợp lệ", 400)
    user = authenticate(request, username=b.get("ten_dang_nhap"), password=b.get("mat_khau"))
    if user is None:
        return _loi("Sai tên đăng nhập hoặc mật khẩu", 401)
    login(request, user)
    return JsonResponse(_thong_tin(user))


@csrf_exempt
def dang_xuat_view(request):
    logout(request)
    return JsonResponse({"da_dang_xuat": True})


@api(("GET",))
def toi_la_ai(user_id, b, q):
    return _thong_tin(NguoiDung.objects.get(pk=user_id))


def tich_hop(ham):
    """Điểm nhận từ hệ thống ngoài: không cần đăng nhập, miễn CSRF, xác thực bằng chữ ký HMAC."""
    return csrf_exempt(api(("POST",), can_dang_nhap=False)(ham))


def gia_lap(ham):
    """Hành động của trang giả lập; chỉ chạy khi DEBUG bật."""
    @wraps(ham)
    def view(request, **kw):
        if not settings.DEBUG:
            raise Http404
        return csrf_exempt(api(("POST",), can_dang_nhap=False)(ham))(request, **kw)
    return view


# ---- Điểm nhận kết quả có chữ ký ----
def nhan_ket_qua_cong(_, b, q):
    kq = ThanhToanCtrl().xu_ly_ket_qua(b["ma_tham_chieu"], Decimal(str(b["so_tien"])), b["ket_qua"], b["chu_ky"])
    return {"ma_tham_chieu": kq.giao_dich.ma_tham_chieu, "trang_thai": kq.giao_dich.trang_thai, "da_ghi_truoc": kq.da_ghi_truoc, "tien_cho_hoan": kq.tien_cho_hoan, "thong_bao": kq.thong_bao}


def nhan_webhook_van_chuyen(_, b, q):
    if not chu_ky.hop_le(settings.BANSI_KHOA_VAN_CHUYEN, b.get("chu_ky"), b["ma_van_don"], b["trang_thai"]):
        raise KhongCoQuyen("Sai chữ ký")
    kq = GiaoHangCtrl().cap_nhat_trang_thai(b["ma_van_don"], b["trang_thai"])
    return {"ma_van_don": kq.van_don.ma_van_don, "trang_thai": kq.van_don.trang_thai, "da_xu_ly_truoc": kq.da_xu_ly_truoc}


# ---- Trang giả lập (docs/06): ký bằng khóa của bên ngoài rồi chuyển vào đúng điểm nhận ở trên ----
def gia_lap_gui_ket_qua_cong(_, b, q):
    gd = GiaoDichThanhToan.objects.get(ma_tham_chieu=b["ma_tham_chieu"])
    ket_qua, kieu = b["ket_qua"], b.get("kieu", "DUNG")   # DUNG, SAI_CHU_KY, SAI_SO_TIEN, KHONG_GUI
    cong.ket_qua[gd.ma_tham_chieu] = ket_qua
    if kieu == "KHONG_GUI":
        return {"da_gui": False, "ghi_chu": "Cổng đã có kết quả nhưng không gửi về; giao dịch chờ đối soát"}
    so_tien = gd.so_tien + (1 if kieu == "SAI_SO_TIEN" else 0)
    ky = chu_ky.ky(settings.BANSI_KHOA_CONG, gd.ma_tham_chieu, str(int(so_tien)), ket_qua)
    kq = ThanhToanCtrl().xu_ly_ket_qua(gd.ma_tham_chieu, so_tien, ket_qua, "sai-" + ky if kieu == "SAI_CHU_KY" else ky)
    return {"da_gui": True, "trang_thai": kq.giao_dich.trang_thai, "thong_bao": kq.thong_bao}


def gia_lap_cap_nhat_van_chuyen(_, b, q):
    ky = chu_ky.ky(settings.BANSI_KHOA_VAN_CHUYEN, b["ma_van_don"], b["trang_thai"])
    return nhan_webhook_van_chuyen(_, {**b, "chu_ky": "sai" if b.get("sai_chu_ky") else ky}, q)


def gia_lap_van_chuyen_khong_phan_hoi(_, b, q):
    van_chuyen.khong_phan_hoi = bool(b["bat"])
    return {"khong_phan_hoi": van_chuyen.khong_phan_hoi}


def gia_lap_ket_qua_hoan(_, b, q):
    cong.hoan_mac_dinh = b["ket_qua"]   # THANH_CONG, TU_CHOI, KHONG_PHAN_HOI
    return {"hoan_mac_dinh": cong.hoan_mac_dinh}
