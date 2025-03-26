from typing import Optional

from pydantic import BaseModel, Field


class AuthBySmsBody(BaseModel):
    login: str = Field(..., description="Логин пользователя")
    phone: str = Field(..., description="Номер телефона")


class ConfirmSmsBody(BaseModel):
    login: str = Field(..., description="Логин пользователя")
    phone: str = Field(..., description="Номер телефона")
    code: str = Field(..., description="Код подтверждения")


class RefreshBody(BaseModel):
    refresh_token: str = Field(..., description="Refresh токен", alias="refreshToken")


class PushBody(BaseModel):
    fcm_token: str = Field(..., description="FCM токен", alias="FCM_token")


class AuthLoginBody(BaseModel):
    login: str = Field(..., description="Логин пользователя")
    password: str = Field(..., description="Хеш пароль пользователя")


class LegitimacyBody(BaseModel):
    # pass
    legitimacy: Optional[list] = []
    # legitimacy: dict = Field(..., description="Список подтвержденных пунктов легитимности")
