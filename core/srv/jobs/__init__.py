from fastapi import FastAPI
from fastapi_utils.tasks import repeat_every

from core.srv.jobs.exchange_lkp_1c import run_exchange_lkp_1c
from core.srv.jobs.run_delete_user_sended_sms_result import run_delete_user_sended_sms_result

# from core.srv.jobs.load_user__from_portal import run_load_user_from_portal


class Jobs:
    _app = None

    def __init__(self, app: FastAPI):
        self._app = app
        self.init_jobs(app)

    def init_jobs(self, app: FastAPI):
        @app.on_event("startup")
        @repeat_every(seconds=1*1, wait_first=True)
        async def exchange_lkp_1c() -> None:
            """
            Регламентное задание для трансфера данных из 1С
            """
            await run_exchange_lkp_1c()

        @app.on_event("startup")
        @repeat_every(seconds=1*6, wait_first=True)
        async def load_user_from_portal() -> None:
            """
            Регламентное задание для загрузки пользователей/прав из портала
            """
            # await run_load_user_from_portal()

        @app.on_event("startup")
        @repeat_every(seconds=60 * 60)
        async def delete_user_sended_sms_result() -> None:
            """
            Регламентное задание для удаления устаревших отправленных сообщений
            """
            await run_delete_user_sended_sms_result()

