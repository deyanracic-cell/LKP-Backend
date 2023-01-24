from typing import Optional, Union

from odmantic import ObjectId
from pymongo.results import DeleteResult

from core.api.apps.auth.models import User
from core.srv.db.mongodb import engine
from core.srv.db.repositories.core.base import BaseRepository


class UserMongoRepository(BaseRepository):
    _model = User

    async def get_user_by_login(self, login: str) -> Optional[User]:
        """Получить пользователя по логину"""
        return await engine.find_one(self._model, self._model.login == login.lower())

    async def get_user_by_id(self, user_id: Union[str, ObjectId]) -> Optional[User]:
        """Получить пользователя по id"""
        # if isinstance(user_id, str):
        #     user_id = ObjectId(user_id)

        return await engine.find_one(User, self._model.login == user_id)

    async def is_exists_user_by_email(self, email: str) -> bool:
        """Существует ли пользователь с данным email"""
        count = await engine.count(self._model, self._model.email == email)
        if count > 1:
            raise Exception("Найдено несколько пользователей с одним email")
        return bool(count)

    async def save_user(self, user: User) -> User:
        """Сохранить пользователя в БД"""
        return await engine.save(user)

    async def delete_user(self, user: User) -> DeleteResult:
        """Удалить пользователя из БД"""
        result = await engine.delete(user)
        return result

    async def update_user(self, user_id: int, **kwargs):
        """
        Обновить пользователя в БД

        :param user_id: id пользователя
        :param kwargs: Поля пользователя и значения для обновления
        """
        collection = engine.get_collection(User)
        return await collection.update_many({'_id': {'$in': [user_id]}}, {'$set': kwargs})

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Получить пользователя по логину"""
        return await engine.find_one(self._model, self._model.email == email)
