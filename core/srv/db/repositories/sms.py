import datetime

from pymongo.results import DeleteResult

from core.api.apps.auth.models import User
from core.base.models import SendedSms, UserSendedSmsResult
from core.srv.db.mongodb import engine
from core.srv.db.repositories.core.base import BaseRepository


class SmsMongoRepository(BaseRepository):
    _model = SendedSms
    _user_model = UserSendedSmsResult

    async def delete_sended_sms(self, timedelta: datetime.timedelta) -> DeleteResult:
        """Удалить старые записи об СМС старше определенной дельты"""
        collection = engine.get_collection(self._model)
        delete_date = datetime.datetime.now() - timedelta
        result = await collection.delete_many({"date": {"$lte": delete_date}})
        return result

    async def delete_user_sended_sms(self, timedelta: datetime.timedelta) -> DeleteResult:
        """Удалить старые записи пользовательских СМС старше определенной дельты"""
        collection = engine.get_collection(self._user_model)
        delete_date = datetime.datetime.now() - timedelta
        result = await collection.delete_many({"date": {"$lte": delete_date}})
        return result

    async def sended_sms(self, user: User) -> [UserSendedSmsResult]:
        """Получить количество отправленных СМС"""
        filter = {
            "phone": user.phone,
        }
        pipeline = [
            {"$match": filter},
            {
                "$sort": {
                    "date": -1,
                }
            },
        ]
        collection = engine.get_collection(self._user_model)

        return await collection.aggregate(pipeline).to_list(length=None)
