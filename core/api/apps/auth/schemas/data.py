from typing import List, Optional

from core.api.apps.auth.models import User
from core.base.schemas.base import _ProfileData, _TokenData
from core.base.schemas.core import BaseModelSchema
from core.srv.services.security.schemas.token import SecurityTokenData


class ProfileData(BaseModelSchema, _ProfileData):
    @classmethod
    def create_from_user(cls, user: User, token: str):
        return cls(
            login=user.login,
            accessToken=token,
            email=user.email,
            name=user.name if user.name else user.login,
            inn=user.inn,
            roles=user.services,
            suppliers=user.suppliers,
            currentSupplier=user.current_supplier,
            phone=user.phone,
            notUsePhone=user.not_use_phone,
            objLegitimacy=user.obj_legitimacy,
            needChkLegitimacy=user.need_chk_legitimacy,
            uuid=user.UUID,
            questionnaire_required=user.questionnaire_required,
            lkp_1c_url=None,
            type=user.type,
        )


class TokenData(BaseModelSchema, _TokenData):
    # @classmethod
    # def create_from_user(cls, user: User):
    #     dt = datetime.datetime.now().timestamp()
    #     return cls(
    #         accessToken=user.access_token,
    #         refreshToken=user.refresh_token,
    #         expiresIn=(dt + ACCESS_TOKEN_EXPIRE_MINUTES * 60) * 1000
    #     )

    @classmethod
    def from_security_service_token_data(cls, token_data: SecurityTokenData):
        return cls(
            accessToken=token_data.access_token, refreshToken=token_data.refresh_token, expiresIn=token_data.expires_in
        )


class SmsResultData(BaseModelSchema):
    phone: Optional[str]
    sended: Optional[bool]
    text: Optional[str]


class AuthBySmsData(BaseModelSchema):
    """No description"""

    code: Optional[str]

    class Config:
        from_attributes = True


class AuthUserData(BaseModelSchema):
    @classmethod
    def create_from_user(cls, user: User):
        return AuthBySmsData.from_odm(user)


class LegitimacyData(BaseModelSchema):
    legitimacy: List[int]


class Redirection1CData(BaseModelSchema):
    """Data schema for 1C redirection endpoint."""

    login: str
    password: Optional[str]
    name: Optional[str]

    @classmethod
    def create_from_user_and_password(cls, user: User, password: Optional[str]):
        """Create Redirection1CData from User model and external password.

        Args:
            user: User model instance
            password: Password from external service

        Returns:
            Redirection1CData instance with user credentials and external password
        """
        return cls(
            login=user.login,
            password=password,
            name=user.name if user.name else user.login,
        )
