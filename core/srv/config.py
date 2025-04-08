import enum
import os
import pathlib

from starlette.datastructures import CommaSeparatedStrings, Secret

from core.srv.loggers.configs import LoggingConfigs
from core.srv.settings import set_settings

set_settings()

AUTH_HEADER_NAME = "Authorization"
JWT_TOKEN_PREFIX = "Token"

AUTH_SCHEMA = os.getenv("AUTH_SCHEMA")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRES", "60"))
REFRESH_TOKEN_EXPIRE_MINUTES = int(os.getenv("REFRESH_TOKEN_EXPIRES", "1440"))

API_VERSION = "/api/v1.0"
TRANSFER_URL = ""
LKP_1C_URL = os.getenv("LKP_1C_URL")
LKP_AUTHORIZATION = os.getenv("LKP_AUTHORIZATION")
LKP_1C_HEADERS = {"Authorization": f'Basic {os.getenv("LKP_AUTHORIZATION")}'}
MAX_CONNECTIONS_COUNT = int(os.getenv("MAX_CONNECTIONS_COUNT", 10))
MIN_CONNECTIONS_COUNT = int(os.getenv("MIN_CONNECTIONS_COUNT", 10))
SECRET_KEY = Secret(os.getenv("SECRET_KEY", "secret key for project"))

LKP_CORPORTAL_URL = os.getenv("LKP_CORPORTAL_URL")
LKP_CORPORTAL_AUTHORIZATION = os.getenv("LKP_CORPORTAL_AUTHORIZATION")

UNRELIABLE_URL = os.getenv("UNRELIABLE_URL")
UNRELIABLE_AUTHORIZATION = os.getenv("UNRELIABLE_AUTHORIZATION")

SMS_LOGIN = "Samberi"
SMS_PASSWORD = "Samberi1199"
SMS_URL = "https://integrationapi.net/rest/v2"

PROJECT_NAME = os.getenv("LKP_API", "LKP-API")
ALLOWED_HOSTS = CommaSeparatedStrings(os.getenv("ALLOWED_HOSTS", ""))

MONGODB_IP = os.getenv("MONGODB_IP")
MONGODB_PORT = os.getenv("MONGODB_PORT")
MONGODB_URL = f"mongodb://{MONGODB_IP}:{MONGODB_PORT}"

ROOT_DIR = pathlib.Path(__file__).parent.absolute().parent.parent
CONTENT_DIR = "/content/"

DB_NAME = "fastapi"
LOGS_DIR = os.getenv("LOGS_DIR", os.path.join(ROOT_DIR, "logs"))
LOG_LEVEL = 3
LOG_USER = True
LOG_OVERTIME_DURATION = 1  # в секундах

EMAIL_LKP = "undersupply@samberi.com"
EMAIL_USER = "undersupply@samberi.com"
EMAIL_PSW = "pzt3VoDE2m"
EMAIL_LKP_IMAP = "mail.samberi.com"

CREATING_USER_EMAIL = os.getenv("CREATING_USER_EMAIL")
CREATING_USER_PSW_EMAIL = os.getenv("CREATING_USER_PSW_EMAIL")
CREATING_USER_IMAP_EMAIL = os.getenv("CREATING_USER_IMAP_EMAIL")
CREATING_USER_DELETE_LETTERS = os.getenv("CREATING_USER_DELETE_LETTERS")


COUNT_HTTP_REQUEST_RETRIES = 3

UNAUTHORIZED_ZONE = ["static", "auth", "docs", "openapi.json"]
AUTHORIZED_ZONE = "authorized_zone"
AUTHORIZED_PATH = []

# Cache
REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}"
REDIS_TIMEOUT = 60


class RedisDatabases(enum.IntEnum):
    DEFAULT = 0


# Static & Media
STATIC_URL = "/static-admin"
MEDIA_URL = "/media"
DOCS_URL = "/docs"

TEMPLATES_DIR = os.path.join(ROOT_DIR, "static", "admin", "templates")

STATIC_DIR = os.path.join(ROOT_DIR, "static")
MEDIA_DIR = os.getenv("MEDIA_DIR", os.path.join(ROOT_DIR, "media"))
DOCS_DIR = os.getenv("DOCS_DIR", os.path.join(ROOT_DIR, "docs"))

PREFIX_ADMIN = "/admin"

PERMISSIONS_EXPIRES_IN = 600
FAILED_LOGINS_COUNT = 3
FAILED_LOGINS_EXPIRES_IN = 1200

SMS_SECRET_KEY = os.getenv("SMS_SECRET_KEY")

LOCAL_SUBNETS = os.getenv("LOCAL_SUBNETS")
WHITE_SUBNETS = os.getenv("WHITE_SUBNETS")

# Logging config
_LOGGING_CONFIG_PATH = os.path.join(ROOT_DIR, "configs", "logging.yml")
logging_config = LoggingConfigs.parse_yml(_LOGGING_CONFIG_PATH)

INFO_INN_URL = "https://egrul.itsoft.ru/{inn}.json"  # пока не используется
TOKEN_DADATA = "a07374580840256a23e73fe1c131fff48ae009c6"
DADATA_COUNT_RES = 10

# kafka
KAFKA_URL = os.getenv("KAFKA_URL", "rn-kafka-dev01.samberi.com:9092")
KAFKA_USER = os.getenv("KAFKA_USER", "lkpweb")
KAFKA_PASSWORD = os.getenv("KAFKA_PASSWORD", "nBSYRu")
KAFKA_FORM_STATUS_TOPIC = os.getenv("KAFKA_FORM_STATUS_TOPIC", "test-nevada.rn.lkp.reactions")
KAFKA_WARES_GROUPS_TOPIC = os.getenv("KAFKA_WARES_GROUPS_TOPIC", "nevada.rn.operative.deferral-plan-sed")

IDOC_1C_BASE_URL = os.getenv("IDOC_1C_BASE_URL")
IDOC_1C_USER = os.getenv("IDOC_1C_USER")
IDOC_1C_PASSWORD = os.getenv("IDOC_1C_PASSWORD")

# diadoc
DIADOC_CLIENT_ID = "1C-DDPro-v4-30-1-c21da6c0-b53c-48f7-87b3-8a946e3f45ea"
DIADOC_LOGIN = "rachich.d@samberi.com"
DIADOC_PASSWORD = "Zz123456"
DIADOC_MY_BOX_ID = "a007f8da6c154b8fa634e273e8befdac"
