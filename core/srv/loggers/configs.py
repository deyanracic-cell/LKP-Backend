from typing import Dict

import yaml
from loguru import logger
from pydantic import BaseModel, field_validator, model_validator
from yaml import SafeLoader


class LoggerConfigItem(BaseModel):
    active: bool = True
    level: str

    @field_validator("level", mode="before")
    def check_level(cls, value):
        if value not in ("TRACE", "DEBUG", "INFO", "SUCCESS", "WARNING", "ERROR", "CRITICAL"):
            raise ValueError(f"level имеет недопустимое значение {value}")

        return value


class LoggingConfigs(BaseModel):
    """Конфигурационные настройки для логгера"""

    DEFAULT_LOGGER_NAME: str = "default"

    loggers: Dict[str, LoggerConfigItem]

    @model_validator(mode="before")
    @classmethod
    def check_loggers(cls, values):
        if "loggers" not in values:
            raise ValueError("Нет информации по логгерам")

        if "default" not in values["loggers"]:
            raise ValueError("Нет настроек default логгера")

        return values

    @classmethod
    def parse_yml(cls, path: str):
        with open(path, "r") as f:
            data = yaml.load(f, Loader=SafeLoader)

        return cls.model_validate(data)

    def get_logger(self, name: str) -> LoggerConfigItem:
        """Получить конфиг данные по имени логгера"""
        if name in self.loggers:
            return self.loggers[name]

        logger.warning(f"Не удалось получить настройки для логгера {name}. Будут использованы default настройки.")

        return self.loggers[self.DEFAULT_LOGGER_NAME]
