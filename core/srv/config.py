import enum
import os
import pathlib

from starlette.datastructures import CommaSeparatedStrings

from core.srv.loggers.configs import LoggingConfigs

from .settings import settings

# Основные константы
AUTH_HEADER_NAME = "Authorization"
JWT_TOKEN_PREFIX = "Token"

API_VERSION = "/api/v1.0"
TRANSFER_URL = ""

# Авторизация и токены
AUTH_SCHEMA = settings.AUTH_SCHEMA
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRES
REFRESH_TOKEN_EXPIRE_MINUTES = settings.REFRESH_TOKEN_EXPIRES

# MongoDB
MONGODB_IP = settings.MONGODB_IP
MONGODB_PORT = settings.MONGODB_PORT
MONGODB_URL = f"mongodb://{MONGODB_IP}:{MONGODB_PORT}"

# Redis
REDIS_HOST = settings.REDIS_HOST
REDIS_PORT = settings.REDIS_PORT
REDIS_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}"
REDIS_TIMEOUT = 60

# LKP URLs
LKP_1C_URL = settings.LKP_1C_URL
LKP_AUTHORIZATION = settings.LKP_AUTHORIZATION.get_secret_value()
LKP_1C_HEADERS = {"Authorization": f"Basic {LKP_AUTHORIZATION}"}
MAX_CONNECTIONS_COUNT = int(os.getenv("MAX_CONNECTIONS_COUNT", 10))
MIN_CONNECTIONS_COUNT = int(os.getenv("MIN_CONNECTIONS_COUNT", 10))
SECRET_KEY = settings.SECRET_KEY.get_secret_value()

LKP_CORPORTAL_URL = settings.LKP_CORPORTAL_URL
LKP_CORPORTAL_AUTHORIZATION = settings.LKP_CORPORTAL_AUTHORIZATION.get_secret_value()

UNRELIABLE_URL = settings.UNRELIABLE_URL
UNRELIABLE_AUTHORIZATION = settings.UNRELIABLE_AUTHORIZATION.get_secret_value()

# SMS сервис (пока оставим как есть)
SMS_LOGIN = "Samberi"
SMS_PASSWORD = "Samberi1199"
SMS_URL = "https://integrationapi.net/rest/v2"

PROJECT_NAME = os.getenv("LKP_API", "LKP-API")
ALLOWED_HOSTS = CommaSeparatedStrings(os.getenv("ALLOWED_HOSTS", ""))

# Директории
ROOT_DIR = pathlib.Path(__file__).parent.absolute().parent.parent
CONTENT_DIR = "/content/"
LOGS_DIR = os.getenv("LOGS_DIR", os.path.join(ROOT_DIR, "logs"))

# DB настройки
DB_NAME = "fastapi"
LOG_LEVEL = 3
LOG_USER = True
LOG_OVERTIME_DURATION = 1  # в секундах

# Email настройки (оставлены заглушки или через env дополнительно)
EMAIL_LKP = os.getenv("EMAIL_LKP", "undersupply@samberi.com")
EMAIL_USER = os.getenv("EMAIL_USER", "undersupply@samberi.com")
EMAIL_PSW = os.getenv("EMAIL_PSW", "pzt3VoDE2m")
EMAIL_LKP_IMAP = os.getenv("EMAIL_LKP_IMAP", "mail.samberi.com")

CREATING_USER_EMAIL = os.getenv("CREATING_USER_EMAIL")
CREATING_USER_PSW_EMAIL = os.getenv("CREATING_USER_PSW_EMAIL")
CREATING_USER_IMAP_EMAIL = os.getenv("CREATING_USER_IMAP_EMAIL")
CREATING_USER_DELETE_LETTERS = os.getenv("CREATING_USER_DELETE_LETTERS")

COUNT_HTTP_REQUEST_RETRIES = 3

# Зоны доступа
UNAUTHORIZED_ZONE = ["static", "auth", "docs", "openapi.json"]
AUTHORIZED_ZONE = "authorized_zone"
AUTHORIZED_PATH = []

# Права доступа
PERMISSIONS_EXPIRES_IN = 600
FAILED_LOGINS_COUNT = 3
FAILED_LOGINS_EXPIRES_IN = 1200

# Подсети
LOCAL_SUBNETS = settings.LOCAL_SUBNETS
WHITE_SUBNETS = settings.WHITE_SUBNETS

# Static & Media
STATIC_URL = "/static-admin"
MEDIA_URL = "/media"
DOCS_URL = "/docs"

TEMPLATES_DIR = os.path.join(ROOT_DIR, "static", "admin", "templates")
STATIC_DIR = os.path.join(ROOT_DIR, "static")
MEDIA_DIR = os.getenv("MEDIA_DIR", os.path.join(ROOT_DIR, "media"))
DOCS_DIR = os.getenv("DOCS_DIR", os.path.join(ROOT_DIR, "docs"))

PREFIX_ADMIN = "/admin"

# Sekrets
SMS_SECRET_KEY = settings.SMS_SECRET_KEY.get_secret_value()

# Logging config
_LOGGING_CONFIG_PATH = os.path.join(ROOT_DIR, "configs", "logging.yml")
logging_config = LoggingConfigs.parse_yml(_LOGGING_CONFIG_PATH)

# Дополнительные настройки
INFO_INN_URL = "https://egrul.itsoft.ru/{inn}.json"  # пока не используется
TOKEN_DADATA = os.getenv("TOKEN_DADATA", "a07374580840256a23e73fe1c131fff48ae009c6")
DADATA_COUNT_RES = 10

# Kafka
KAFKA_URL = settings.KAFKA_URL
KAFKA_USER = settings.KAFKA_USER
KAFKA_PASSWORD = settings.KAFKA_PASSWORD.get_secret_value()
KAFKA_FORM_STATUS_TOPIC = settings.KAFKA_FORM_STATUS_TOPIC
KAFKA_WARES_GROUPS_TOPIC = settings.KAFKA_WARES_GROUPS_TOPIC

# IDOC 1C
IDOC_1C_BASE_URL = settings.IDOC_1C_BASE_URL
IDOC_1C_USER = settings.IDOC_1C_USER
IDOC_1C_PASSWORD = settings.IDOC_1C_PASSWORD.get_secret_value()

# diadoc
DIADOC_CLIENT_ID = settings.DIADOC_CLIENT_ID
DIADOC_LOGIN = settings.DIADOC_LOGIN
DIADOC_PASSWORD = settings.DIADOC_PASSWORD
DIADOC_MY_BOX_ID = settings.DIADOC_MY_BOX_ID

VERIFY_SSL = settings.VERIFY_SSL


class RedisDatabases(enum.IntEnum):
    DEFAULT = 0
