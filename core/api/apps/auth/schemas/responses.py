from core.base.schemas.responses import SuccessResponseData
from core.api.apps.auth.schemas.data import AuthBySmsData, TokenData, ProfileData, SmsResultData


class AuthBySmsSuccessResponseData(SuccessResponseData):
    data: AuthBySmsData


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
