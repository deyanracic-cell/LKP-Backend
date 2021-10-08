import os
import pathlib
from enum import Enum

from starlette.datastructures import CommaSeparatedStrings, Secret

LKP_LOGIN = 'admin'
LKP_PASS = '123'
AUTH_SERVER = ''
JWT_TOKEN_PREFIX = "Token"
ACCESS_TOKEN_EXPIRE_MINUTES = 60  # one hour
REFRESH_TOKEN_EXPIRE_MINUTES = 60 * 24 * 3  # 3 days

API_VERSION = '/api'
TRANSFER_URL = ''
LKP_1C_URL = 'http://rn-lkp.samberi.com/lkp/hs/api/'
# LKP_1C_URL = 'http://rn-or09.samberi.com/lkp/hs/api/'
# LKP_1C_URL = 'http://or-server.samberi.com/test_LKP_zavarin/hs/api/'
# HEADERS = {'Authorization': 'Basic YWRtaW46MTIz'}  # headers for request to 1c
HEADERS = {'Authorization': 'Basic QWRtaW5IVFRQOmlPR1YzNElPZGlvdThVSiFAYnVpajY5YmY='}  # prod 1c base
# HEADERS = {'Authorization': 'Basic YXBpX2xrcDphcGlfbGtw'}  # headers for request to 1c
MAX_CONNECTIONS_COUNT = int(os.getenv("MAX_CONNECTIONS_COUNT", 10))
MIN_CONNECTIONS_COUNT = int(os.getenv("MIN_CONNECTIONS_COUNT", 10))
SECRET_KEY = Secret(os.getenv("SECRET_KEY", "secret key for project"))

SMS_LOGIN = 'Samberi'
SMS_PASSWORD = 'Samberi1199'

SMS_URL = 'https://integrationapi.net/rest/v2'


PROJECT_NAME = os.getenv("LKP_API", "FastAPI application")
ALLOWED_HOSTS = CommaSeparatedStrings(os.getenv("ALLOWED_HOSTS", ""))
MONGODB_URL = "mongodb://10.21.11.198:27017"
ROOT_DIR = pathlib.Path(__file__).parent.absolute().parent.parent
CONTENT_DIR = '/content/'

DB_NAME = 'fastapi'
LOG_LEVEL = 3
LOG_USER = True

EMAIL_LKP = 'undersupply@samberi.com'
EMAIL_USER = 'undersupply@samberi.com'
EMAIL_PSW = 'pzt3VoDE2m'

UNAUTHORIZED_ZONE = ['static', 'auth', 'docs', 'openapi.json']
AUTHORIZED_ZONE = "authorized_zone"
AUTHORIZED_PATH = []

