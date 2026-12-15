
"""Cấu hình FORME cho localhost và Vercel + Neon."""
import os
from datetime import timedelta
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlparse

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
IS_VERCEL = os.environ.get("VERCEL") == "1"
DATABASE_URL = os.environ.get("DATABASE_URL")


def bien_bat_buoc(ten):
    gia_tri = os.environ.get(ten)
    if not gia_tri:
        raise ImproperlyConfigured(f"Thiếu biến môi trường {ten}.")
    return gia_tri


SECRET_KEY = bien_bat_buoc("DJANGO_SECRET_KEY")
DEBUG = not IS_VERCEL and os.environ.get("DJANGO_DEBUG", "0") == "1"

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
CSRF_TRUSTED_ORIGINS = []

if IS_VERCEL:
    for key in (
        "VERCEL_URL",
        "VERCEL_BRANCH_URL",
        "VERCEL_PROJECT_PRODUCTION_URL",
    ):
        host = os.environ.get(key)
        if host:
            ALLOWED_HOSTS.append(host)
            CSRF_TRUSTED_ORIGINS.append(f"https://{host}")

    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Tên miền bổ sung, nếu có.
for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(","):
    host = host.strip()
    if host:
        ALLOWED_HOSTS.append(host)
        CSRF_TRUSTED_ORIGINS.append(f"https://{host}")

# Cấu hình tài khoản và xác thực.
AUTH_USER_MODEL = "m1_tai_khoan.NguoiDung"

AUTHENTICATION_BACKENDS = [
    "m1_tai_khoan.xac_thuc.XacThucTenEmailSdt"
]

LOGIN_URL = "/dang-nhap"

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
        "OPTIONS": {
            "user_attributes": [
                "ten_dang_nhap",
                "ho_ten",
                "email",
                "ten_cua_hang",
            ]
        },
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 8},
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"
    },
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

# ==================================================
# DATABASE: POSTGRESQL LOCALHOST VA NEON
# ==================================================

if IS_VERCEL and not DATABASE_URL:
    raise ImproperlyConfigured(
        "Thiếu biến môi trường DATABASE_URL trên Vercel."
    )

if DATABASE_URL:
    db = urlparse(DATABASE_URL)

    if (
        db.scheme not in ("postgres", "postgresql")
        or not db.hostname
        or not db.path.strip("/")
    ):
        raise ImproperlyConfigured(
            "DATABASE_URL PostgreSQL không hợp lệ."
        )

    options = dict(parse_qsl(db.query))
    options.setdefault("sslmode", "require")

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": unquote(db.path.lstrip("/")),
            "USER": unquote(db.username or ""),
            "PASSWORD": unquote(db.password or ""),
            "HOST": db.hostname,
            "PORT": db.port or 5432,
            "OPTIONS": options,
            "CONN_MAX_AGE": 0,
            "DISABLE_SERVER_SIDE_CURSORS": True,
        },
    }

else:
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

# ==================================================
# NGON NGU VA MUI GIO
# ==================================================

LANGUAGE_CODE = "vi"
TIME_ZONE = "Asia/Ho_Chi_Minh"
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

# ==================================================
# STATIC: CSS, JAVASCRIPT, LOGO
# ==================================================

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

# ==================================================
# MEDIA: ANH SAN PHAM VA CHUNG TU
# ==================================================

# Giữ nguyên đường dẫn lưu trữ hiện tại.
# Cần tích hợp object storage để lưu file lâu dài trên Vercel.

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

GIOI_HAN_ANH_SAN_PHAM = 5 * 1024 * 1024

THU_MUC_CHUNG_TU = BASE_DIR / "chung_tu"
THU_MUC_ANH_BANG_CHUNG = BASE_DIR / "anh_bang_chung"

# ==================================================
# THANH TOAN VA VAN CHUYEN
# ==================================================

KHOA_KY_CONG_THANH_TOAN = bien_bat_buoc(
    "KHOA_KY_CONG_THANH_TOAN"
)

KHOA_KY_VAN_CHUYEN = bien_bat_buoc(
    "KHOA_KY_VAN_CHUYEN"
)

VAN_CHUYEN_ADAPTER = (
    "gia_lap.van_chuyen.VanChuyenGiaLap"
)

CONG_THANH_TOAN_ADAPTER = (
    "gia_lap.cong_thanh_toan.CongThanhToanGiaLap"
)

# ==================================================
# CACHE: LOCALHOST VA NEON
# ==================================================

if DATABASE_URL:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.db.DatabaseCache",
            "LOCATION": "forme_default_cache",
        },
        "dashboard": {
            "BACKEND": "django.core.cache.backends.db.DatabaseCache",
            "LOCATION": "forme_dashboard_cache",
        },
        "gia_lap": {
            "BACKEND": "django.core.cache.backends.db.DatabaseCache",
            "LOCATION": "forme_gia_lap_cache",
        },
    }

else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        },
        "dashboard": {
            "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
            "LOCATION": BASE_DIR / "dashboard_cache",
        },
        "gia_lap": {
            "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
            "LOCATION": BASE_DIR / "gia_lap_du_lieu",
        },
    }

# ==================================================
# LOGGING: LOCALHOST VA VERCEL
# ==================================================

if IS_VERCEL:
    LOG_HANDLER = {
        "class": "logging.StreamHandler",
        "stream": "ext://sys.stdout",
        "formatter": "nhat_ky",
    }

else:
    (BASE_DIR / "logs").mkdir(exist_ok=True)

    LOG_HANDLER = {
        "class": "logging.FileHandler",
        "filename": BASE_DIR / "logs" / "forme.log",
        "encoding": "utf-8",
        "formatter": "nhat_ky",
    }

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "nhat_ky": {
            "format": "{asctime} {levelname} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "forme_file": LOG_HANDLER,
    },
    "loggers": {
        "forme": {
            "handlers": ["forme_file"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

# ==================================================
# QUY TAC NGHIEP VU FORME - GIU NGUYEN
# ==================================================

BANSI = {
    "NGUONG_SAP_HET": None,
}


def _env_so(ten, mac_dinh):
    gia_tri = os.environ.get(ten)

    if not gia_tri:
        return mac_dinh

    try:
        so = float(gia_tri)

    except ValueError:
        raise ImproperlyConfigured(
            f"Biến môi trường {ten} phải là số."
        ) from None

    if so <= 0:
        raise ImproperlyConfigured(
            f"Biến môi trường {ten} phải lớn hơn 0."
        )

    return so


BANSI.update(
    PHI_VAN_CHUYEN=150000,

    THOI_HAN_GIU_HANG=timedelta(
        hours=_env_so("BANSI_GIU_HANG_GIO", 48)
    ),

    THOI_HAN_NGOAI_LE=timedelta(
        hours=_env_so("BANSI_NGOAI_LE_GIO", 72)
    ),

    CHU_KY_TAC_VU_HET_HAN=timedelta(
        minutes=15
    ),

    CHO_KET_QUA_PHUT=timedelta(
        minutes=_env_so("BANSI_CHO_KET_QUA_PHUT", 30)
    ),

    FONT_PDF=os.environ.get(
        "BANSI_FONT_PDF", ""
    ),
)
