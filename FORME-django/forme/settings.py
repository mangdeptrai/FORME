"""Cấu hình FORME; custom user được khai báo trước migrate đầu tiên ở 0.2."""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent


def bien_bat_buoc(ten):
    gia_tri = os.environ.get(ten)
    if not gia_tri:
        raise ImproperlyConfigured(f"Thiếu biến môi trường {ten}.")
    return gia_tri


SECRET_KEY = bien_bat_buoc("DJANGO_SECRET_KEY")
DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

# Q9: bật cùng đủ 31 model, trước lần migrate đầu tiên.
AUTH_USER_MODEL = "m1_tai_khoan.NguoiDung"
AUTHENTICATION_BACKENDS = ['m1_tai_khoan.xac_thuc.XacThucTenEmailSdt']
LOGIN_URL = '/dang-nhap'
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
     'OPTIONS': {'user_attributes': ['ten_dang_nhap', 'ho_ten', 'email', 'ten_cua_hang']}},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 8}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.postgres",
    "django.contrib.staticfiles",
    "apigateway",
    "m1_tai_khoan",
    "m2_san_pham_gia_si",
    "m3_ban_hang",
    "m4_kho_giao_hang",
    "m5_tai_chinh_cong_no",
    "m6_hau_ban_hang",
    "m7_bao_cao",
    "tac_vu_dinh_ky",
    "tich_hop",
    "gia_lap",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "apigateway.quyen.BatBuocDoiMatKhau",
    "apigateway.quyen.BaoVeNoiBo",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "forme.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apigateway.menu.giao_dien",
            ],
        },
    },
]
WSGI_APPLICATION = "forme.wsgi.application"
ASGI_APPLICATION = "forme.asgi.application"
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": bien_bat_buoc("DB_NAME"),
        "USER": bien_bat_buoc("DB_USER"),
        "PASSWORD": bien_bat_buoc("DB_PASSWORD"),
        "HOST": os.environ.get("DB_HOST", "localhost"),
        "PORT": os.environ.get("DB_PORT", "5432"),
    },
}
LANGUAGE_CODE = "vi"
TIME_ZONE = "Asia/Ho_Chi_Minh"
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
# Giới hạn kỹ thuật ảnh UC25 đã được người dùng chốt ở lát 1.3.
GIOI_HAN_ANH_SAN_PHAM = 5 * 1024 * 1024
# Chứng từ ghi thu UC19: lưu ngoài MEDIA_ROOT (không phục vụ công khai); cột chung_tu giữ đường dẫn tương đối.
THU_MUC_CHUNG_TU = BASE_DIR / "chung_tu"
# Ảnh bằng chứng trả, đổi UC10 b3: mỗi yêu cầu một thư mục con; cột duong_dan_anh_bang_chung giữ đường dẫn thư mục.
THU_MUC_ANH_BANG_CHUNG = BASE_DIR / "anh_bang_chung"

KHOA_KY_CONG_THANH_TOAN = bien_bat_buoc("KHOA_KY_CONG_THANH_TOAN")
KHOA_KY_VAN_CHUYEN = bien_bat_buoc("KHOA_KY_VAN_CHUYEN")
# docs/06 6.1: chọn bản cài đặt VanChuyenAdapter; hiện chỉ có bản giả lập.
VAN_CHUYEN_ADAPTER = 'gia_lap.van_chuyen.VanChuyenGiaLap'
# docs/06 6.1, 6.2: chọn bản cài đặt CongThanhToanAdapter; hiện chỉ có bản giả lập.
CONG_THANH_TOAN_ADAPTER = 'gia_lap.cong_thanh_toan.CongThanhToanGiaLap'
# Cache mặc định (bộ nhớ tiến trình) và cache riêng của trang giả lập cổng: lưu file ngoài CSDL nghiệp vụ để
# tiến trình web và lệnh tac_vu_dinh_ky cùng thấy yêu cầu thanh toán giả lập (UC08 A2). Không chứa bí mật.
CACHES = {
    'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'},
    'dashboard': {'BACKEND': 'django.core.cache.backends.filebased.FileBasedCache',
                  'LOCATION': BASE_DIR / 'dashboard_cache'},
    'gia_lap': {'BACKEND': 'django.core.cache.backends.filebased.FileBasedCache',
                'LOCATION': BASE_DIR / 'gia_lap_du_lieu'},
}
# MAT_KHAU_DEMO chỉ đọc khi lệnh nạp dữ liệu mẫu được làm ở lát 0.3.

(BASE_DIR / 'logs').mkdir(exist_ok=True)
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {'nhat_ky': {'format': '{asctime} {levelname} {message}', 'style': '{'}},
    'handlers': {'forme_file': {
        'class': 'logging.FileHandler', 'filename': BASE_DIR / 'logs' / 'forme.log',
        'encoding': 'utf-8', 'formatter': 'nhat_ky',
    }},
    'loggers': {'forme': {'handlers': ['forme_file'], 'level': 'INFO', 'propagate': False}},
}

# Q7 đã chốt: None = ngưỡng sắp hết mặc định bằng MOQ phiên bản hiệu lực.
BANSI = {'NGUONG_SAP_HET': None}

# Q1/BR08 đã chốt; có thể override khi kiểm thử. docs/05 mục 5.5: thời hạn đọc được từ biến môi trường để rút
# ngắn khi demo (cho phép số thập phân, ví dụ BANSI_GIU_HANG_GIO=0.05 là 3 phút).
from datetime import timedelta


def _env_so(ten, mac_dinh):
    gia_tri = os.environ.get(ten)
    if not gia_tri:
        return mac_dinh
    try:
        so = float(gia_tri)
    except ValueError:
        raise ImproperlyConfigured(f"Biến môi trường {ten} phải là số.") from None
    if so <= 0:
        raise ImproperlyConfigured(f"Biến môi trường {ten} phải lớn hơn 0.")
    return so


BANSI.update(
    PHI_VAN_CHUYEN=150000,
    THOI_HAN_GIU_HANG=timedelta(hours=_env_so("BANSI_GIU_HANG_GIO", 48)),      # BR08
    THOI_HAN_NGOAI_LE=timedelta(hours=_env_so("BANSI_NGOAI_LE_GIO", 72)),      # BR08, UC12 A5
    CHU_KY_TAC_VU_HET_HAN=timedelta(minutes=15),                               # BR08, UC12 b1
    # UC08 A2 / Hình 3.15 "không nhận được kết quả": RPN3 không nêu thời gian chờ; người soát chốt 30 phút.
    CHO_KET_QUA_PHUT=timedelta(minutes=_env_so("BANSI_CHO_KET_QUA_PHUT", 30)),
    # UC23 b6 xuất PDF: font TTF có dấu tiếng Việt cho ReportLab (cấu hình kỹ thuật, lát 7.2).
    FONT_PDF=os.environ.get("BANSI_FONT_PDF", ""),  # Trống: dò arial, tahoma, times trong C:\Windows\Fonts.
)
