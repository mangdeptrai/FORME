import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.environ.get("BANSI_SECRET_KEY", "khoa-chi-dung-khi-phat-trien")
DEBUG = os.environ.get("BANSI_DEBUG", "1") == "1"
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions", "django.contrib.messages",
    "bansi",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
]
ROOT_URLCONF = "cau_hinh.urls"
WSGI_APPLICATION = "cau_hinh.wsgi.application"
AUTH_USER_MODEL = "bansi.NguoiDung"

# PostgreSQL 16 mặc định (theo tài liệu). BANSI_DB=sqlite để thử nhanh; BANSI_DB=mysql nếu máy chỉ có MySQL (cần: pip install mysqlclient).
# Lưu ý MySQL không hỗ trợ ràng buộc UNIQUE có điều kiện, Django bỏ qua các ràng buộc đó; logic nghiệp vụ vẫn chặn trùng nhưng CSDL không còn là lớp bảo vệ cuối.
if os.environ.get("BANSI_DB") == "sqlite":
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}
elif os.environ.get("BANSI_DB") == "mysql":
    DATABASES = {"default": {
        "ENGINE": "django.db.backends.mysql", "NAME": os.environ.get("DB_NAME", "bansi"), "USER": os.environ.get("DB_USER", "root"),
        "PASSWORD": os.environ.get("DB_PASSWORD", ""), "HOST": os.environ.get("DB_HOST", "localhost"), "PORT": os.environ.get("DB_PORT", "3306"),
        "OPTIONS": {"charset": "utf8mb4"},
    }}
else:
    DATABASES = {"default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DB_NAME", "bansi"), "USER": os.environ.get("DB_USER", "postgres"),
        "PASSWORD": os.environ.get("DB_PASSWORD", ""), "HOST": os.environ.get("DB_HOST", "localhost"), "PORT": os.environ.get("DB_PORT", "5432"),
    }}

LANGUAGE_CODE = "vi"
TIME_ZONE = "Asia/Ho_Chi_Minh"
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Khóa ký kết quả của cổng thanh toán và đơn vị vận chuyển giả lập (docs/06 mục 6.2)
BANSI_KHOA_CONG = os.environ.get("BANSI_KHOA_CONG", "khoa-gia-lap-cong-thanh-toan")
BANSI_KHOA_VAN_CHUYEN = os.environ.get("BANSI_KHOA_VAN_CHUYEN", "khoa-gia-lap-van-chuyen")
BANSI_URL_CONG = "/gia-lap/cong-thanh-toan"

# Thư mục giao diện tĩnh (frontend của Người 4, 5). Đặt biến BANSI_FRONTEND_DIR để Django phục vụ giao diện cùng địa chỉ với API
# (cùng nguồn gốc nên không cần CORS, cookie đăng nhập hoạt động). Chỉ dùng khi DEBUG.
BANSI_FRONTEND_DIR = os.environ.get("BANSI_FRONTEND_DIR", "")
