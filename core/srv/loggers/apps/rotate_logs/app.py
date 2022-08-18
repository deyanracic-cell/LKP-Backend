from core.srv.loggers.apps.rotate_logs.services.simple import RotateLogsSimpleService


class RotateLogsApp:
    """Приложение по ротации логов"""

    simple_service_class = RotateLogsSimpleService
