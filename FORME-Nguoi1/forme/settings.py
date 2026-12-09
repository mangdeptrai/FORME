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

KHOA_KY_CONG_THANH_TOAN = bien_bat_buoc("KHOA_KY_CONG_THANH_TOAN")
KHOA_KY_VAN_CHUYEN = bien_bat_buoc("KHOA_KY_VAN_CHUYEN")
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


# docs/05 mục 5.5: tham số cấu hình RPN3 Bảng 1.2 không có bảng trong 31 bảng.
# Thời hạn đọc từ biến môi trường để demo rút ngắn (cho phép số thập phân, ví dụ 0.05 giờ = 3 phút).
from datetime import timedelta as _timedelta
from decimal import Decimal as _Decimal


def _env_so(ten, mac_dinh):
    try:
        return float(os.environ.get(ten, mac_dinh))
    except ValueError:
        raise ImproperlyConfigured(f"Biến môi trường {ten} phải là số.") from None


BANSI = {
    "THOI_HAN_GIU_HANG": _timedelta(hours=_env_so("BANSI_GIU_HANG_GIO", 48)),   # BR08
    "THOI_HAN_NGOAI_LE": _timedelta(hours=_env_so("BANSI_NGOAI_LE_GIO", 72)),   # BR08
    "THOI_HAN_DOI_TRA": _timedelta(days=7),                                     # BR16
    "CHU_KY_TAC_VU_HET_HAN": _timedelta(minutes=15),                            # BR08
    "PHI_VAN_CHUYEN": _Decimal("150000"),                                       # Q1 chốt 06/12/2026
    # Q7 chốt 06/12/2026: None = "sắp hết" khi tồn khả dụng dưới MOQ của sản phẩm.
    "NGUONG_SAP_HET": None,
}
GIOI_HAN_ANH_YEU_CAU = 5 * 1024 * 1024  # UC10 b3: cùng giới hạn ảnh đã chốt ở UC25
