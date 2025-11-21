from typing import Optional

from core.api.apps.auth.schemas.data import AuthBySmsData, ProfileData, Redirection1CData, SmsResultData, TokenData
from core.base.schemas.responses import SuccessResponseData


class AuthBySmsSuccessResponseData(SuccessResponseData):
    data: Optional[AuthBySmsData] = None


class ConfirmSmsSuccessResponseData(SuccessResponseData):
    data: TokenData


class RefreshTokenSuccessResponseData(SuccessResponseData):
    data: TokenData


class AuthLoginSuccessResponseData(SuccessResponseData):
    data: TokenData


class AuthMeSuccessResponseData(SuccessResponseData):
    data: ProfileData


class CheckFormSuccessResponseData(SuccessResponseData):
    data: ProfileData


class SmsResultSuccessResponseData(SuccessResponseData):
    data: SmsResultData


class Redirection1CSuccessResponseData(SuccessResponseData):
    data: Redirection1CData
