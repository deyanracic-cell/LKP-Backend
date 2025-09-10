"""
Модуль настроек приложения.
Все настройки загружаются автоматически из переменных окружения через Pydantic BaseSettings.
"""

from typing import List, Optional

from pydantic.v1 import BaseSettings, SecretStr, validator


class Settings(BaseSettings):
    """
    Основной класс настроек приложения.
    Все настройки загружаются из переменных окружения.
    """

    # Сервисные URL и авторизация
    SERVER_URL: str
    LKP_AUTHORIZATION: SecretStr
    SERVER_DC: str
    DC_AUTHORIZATION: SecretStr

    # MongoDB
    MONGODB_IP: str
    MONGODB_PORT: str

    # LKP URLs
    LKP_1C_URL: str
    LKP_CORPORTAL_URL: str
    LKP_CORPORTAL_AUTHORIZATION: SecretStr

    # Unreliable
    UNRELIABLE_URL: str
    UNRELIABLE_AUTHORIZATION: SecretStr

    # Redis
    REDIS_HOST: str
    REDIS_PORT: str

    # IDOC 1C
    IDOC_1C_BASE_URL: str
    IDOC_1C_USER: str
    IDOC_1C_PASSWORD: SecretStr

    # Security
    SECRET_KEY: SecretStr
    SMS_SECRET_KEY: SecretStr

    # Auth
    AUTH_SCHEMA: str = "JWT"
    ACCESS_TOKEN_EXPIRES: int = 60
    REFRESH_TOKEN_EXPIRES: int = 60 * 24 * 3  # 3 days

    # Project settings
    PROJECT_NAME: str = "LKP-API"
    ALLOWED_HOSTS: List[str] = []
    MAX_CONNECTIONS_COUNT: int = 10
    MIN_CONNECTIONS_COUNT: int = 10
    
    # Debug and logging settings
    DEBUG: bool = False
    MASK_SENSITIVE_DATA: bool = False
    ENVIRONMENT: str = "prod"

    # Subnets
    LOCAL_SUBNETS: str = """
    127.0.0.0/8
    10.0.0.0/8
    192.168.0.0/16
    172.16.0.0/12
    """

    WHITE_SUBNETS: str = """
    37.29.0.0/16
    80.83.0.0/16
    85.26.0.0/16
    """

    # Kafka
    KAFKA_URL: str
    KAFKA_USER: str
    KAFKA_PASSWORD: SecretStr
    KAFKA_FORM_STATUS_TOPIC: str = "test-nevada.rn.lkp.reactions"
    KAFKA_WARES_GROUPS_TOPIC: str = "nevada.rn.operative.deferral-plan-sed"

    # Email settings
    EMAIL_LKP: str
    EMAIL_USER: str
    EMAIL_PSW: str
    EMAIL_LKP_IMAP: str

    # DaData
    TOKEN_DADATA: str

    # diadoc
    DIADOC_CLIENT_ID: str
    DIADOC_LOGIN: str
    DIADOC_PASSWORD: str
    DIADOC_MY_BOX_ID: str

    # Paths
    LOGS_DIR: Optional[str] = None
    MEDIA_DIR: Optional[str] = None
    DOCS_DIR: Optional[str] = None

    VERIFY_SSL: bool = False

    @validator("ALLOWED_HOSTS", pre=True)
    @classmethod
    def parse_allowed_hosts(cls, v):
        if isinstance(v, str) and v:
            return [host.strip() for host in v.split(",")]
        return v

    class Config:
        # По умолчанию используем .env
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "prod"


settings = Settings()
