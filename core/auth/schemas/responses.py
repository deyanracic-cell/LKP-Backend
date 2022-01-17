from core.auth.schemas.data import AuthBySmsData, ConfirmSmsData, TokenData, ProfileData, SmsResultData
from core.base.schemas.responses import SuccessResponseData


# class GetCitiesSuccessResponseData(SuccessResponseData):
#     data: CitiesData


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