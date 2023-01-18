import os

import loguru

from core.srv.config import LOGS_DIR, logging_config
from core.srv.loggers.loggers import AppLogger

# app_logger_config = logging_config.get_logger("critical")


def _logger_filter_record(record: dict):
    return record["extra"].get("is_critical")


# if app_logger_config.active:
#     critical_logger_id = loguru.logger.add(os.path.join(LOGS_DIR, 'critical.tsv'),
#                                            format='{time}\t{level}\t{extra[name]}\t{name}:{function}:{line}'
#                                                   '\t"{message}"\t{extra[duration]}\t{extra[context]}',
#                                            level=app_logger_config.level,
#                                            filter=_logger_filter_record,
#                                            enqueue=True
#                                            )

app_logger = AppLogger("critical", is_critical=True)
