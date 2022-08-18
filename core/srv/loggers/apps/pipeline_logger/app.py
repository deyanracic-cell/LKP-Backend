from typing import Optional, Dict, Any

from core.srv.loggers.apps.pipeline_logger.containers import PipelineLoggerAppContainer
from core.srv.loggers.apps.pipeline_logger.services import PipelineLoggerService


class PipelineLoggerApp:
    """
    Класс приложения pipeline-логгера
    """

    def __init__(
            self,
            name: str,
            *,
            initial_logger_context: Optional[Dict] = None,
            logger_params: Optional[Dict[str, Any]] = None
    ):
        """
        :param name: имя логгера
        :param initial_logger_context: начальный контекст логгера
        :param logger_params: доп. параметры логгера (передаются в конструктор логгера как kwargs)
        """
        self._container = PipelineLoggerAppContainer(app_name=name,
                                                     logger_context=initial_logger_context)

        # Добавляю дополнительные поля в логгер (через dependency провайдер не получилось)
        if logger_params is not None:
            self._container.core.app_logger.add_kwargs(**logger_params)

        self._container.check_dependencies()

        self._service = self._container.service()

    @property
    def service(self) -> PipelineLoggerService:
        return self._service


# async def main():
#
#     app = PipelineLoggerApp(name="TestCompoundLogger")
#     app.service.add_handler(CriticalErrorLoggingHandler)
#     app.service.add_handler(SmsNotificationHandler, phones=("89635678563",))
#     app.service.onerror(ValueError("test value error"))
#     print("deb")
#
#
# if __name__ == '__main__':
#     import asyncio
#
#     loop = asyncio.get_event_loop()
#     loop.run_until_complete(main())
#     loop.close()
