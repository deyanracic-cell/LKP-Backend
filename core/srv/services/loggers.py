from core.srv.loggers.apps.pipeline_logger.app import PipelineLoggerApp
from core.srv.loggers.handlers.critical_error import CriticalErrorLoggingHandler


def _logger_filter_record(record: dict):
    """Относится ли record от Loguru к сервисам"""
    return record["extra"].get("is_services")


# Составной логгер
services_pipeline_logger = PipelineLoggerApp(name="services", logger_params=dict(is_services=True))
services_pipeline_logger.service.add_handler(CriticalErrorLoggingHandler)
