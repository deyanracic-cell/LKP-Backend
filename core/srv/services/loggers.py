import os

import loguru

from core.srv.config import LOGS_DIR
from core.srv.loggers.apps.pipeline_logger.app import PipelineLoggerApp
from core.srv.loggers.handlers.critical_error import CriticalErrorLoggingHandler


def _logger_filter_record(record: dict):
    """Относится ли record от Loguru к сервисам"""
    return record["extra"].get("is_services")


services_logger_id = loguru.logger.add(os.path.join(LOGS_DIR, 'services.tsv'),
                                       format='{time}\t{level}\t{extra[name]}\t{name}:{function}:{line}'
                                              '\t"{message}"\t{extra[duration]}\t{extra[context]}',
                                       filter=_logger_filter_record,
                                       enqueue=True
                                       )

# Составной логгер
services_pipeline_logger = PipelineLoggerApp(name="services", logger_params=dict(is_services=True))
services_pipeline_logger.service.add_handler(CriticalErrorLoggingHandler)
