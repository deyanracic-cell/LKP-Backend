from core.srv.config import logging_config
from core.srv.loggers.loggers import AppLogger

app_logger_config = logging_config.get_logger("critical")


def _logger_filter_record(record: dict):
    return record["extra"].get("is_critical")


app_logger = AppLogger("critical", is_critical=True)
