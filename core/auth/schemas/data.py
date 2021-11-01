import datetime
from typing import List, Optional

from odmantic.bson import ObjectId

from core.auth.models import User
from core.base.models import UserSendedSmsResult
from core.base.schemas.base import _TokenData, _ProfileData, Gender, _SmsResultData
from core.base.schemas.core import BaseModelSchema
from core.srv.config import ACCESS_TOKEN_EXPIRE_MINUTES


class ProfileData(BaseModelSchema, _ProfileData):
    @classmethod
    def create_from_user(cls, user: User):
        return cls(
            login=user.login,
            accessToken=user.access_token,
            email=user.email,
            name=user.name if user.name else user.login,
            roles=user.services,
            suppliers=user.suppliers,
            currentSupplier=user.current_supplier,
            phone=user.phone,
            notUsePhone=user.not_use_phone,
            objLegitimacy=user.obj_legitimacy,
            needChkLegitimacy=user.need_chk_legitimacy
        )


class TokenData(BaseModelSchema, _TokenData):
    @classmethod
    def create_from_user(cls, user: User):
        dt = datetime.datetime.now().timestamp()
        return cls(
            accessToken=user.access_token,
            refreshToken=user.refresh_token,
            expiresIn=(dt + ACCESS_TOKEN_EXPIRE_MINUTES * 60) * 1000
        )


class SmsResultData(BaseModelSchema, _SmsResultData):
    @classmethod
    def create_from_sms(cls, sms: UserSendedSmsResult):
        return cls(
            phone=sms.phone,
            sended=sms.sended,
            text=sms.text
        )


class AuthBySmsData(BaseModelSchema):
    """No description"""
    code: Optional[str]


class ConfirmSmsData(BaseModelSchema, _TokenData):
    """No description"""
    id: ObjectId
    profile: Optional[ProfileData]
    is_registered: bool
    is_card: bool
    is_kopilka: bool

    @classmethod
    def create_from_user(cls, user: User, is_registered: bool, is_kopilka: bool) -> "ConfirmSmsData":
        """
        Создать объект данных схемы ответа из пользователя

        :param user: объект пользователя
        :param is_registered: пользователь зарегистрирован
        :param is_kopilka: пользователь "копилочник"
        :return: экземпляр данных схемы ответа
        """
        data = cls(
            **TokenData.create_from_user(user).dict(),
            id=user.id,
            isRegistered=is_registered,
            isCard=user.card,
            isKopilka=is_kopilka,
        )

        if is_registered:
            data.profile = ProfileData.create_from_user(user)

        return data


class AuthLoginData(BaseModelSchema, _TokenData):
    profile: ProfileData
    is_registered: bool
    is_card: bool

    @classmethod
    def create_from_user(cls, user: User, is_registered: bool):
        return cls(
            **TokenData.create_from_user(user).dict(),
            profile=ProfileData.create_from_user(user),
            isRegistered=is_registered,
            isCard=user.card,
        )



class AuthUserData(BaseModelSchema):
    @classmethod
    def create_from_user(cls, user: User):
        return user