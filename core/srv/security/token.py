import datetime
import enum
from typing import Any, Dict, Tuple

import jwt

from core.srv.config import (ACCESS_TOKEN_EXPIRE_MINUTES,
                             REFRESH_TOKEN_EXPIRE_MINUTES, SECRET_KEY)


class TokenType(enum.Enum):
    access = "access"
    refresh = "refresh"


class JWTUtils:
    algorithm = "HS256"

    access_token_expires = datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    refresh_token_expires = datetime.timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES)

    token_type_field = "tokenType"

    @classmethod
    def _get_expires_timestamp_by_delta(cls, delta: datetime.timedelta) -> float:
        exp_dt = datetime.datetime.now() + delta
        exp_timestamp = exp_dt.timestamp()
        return exp_timestamp

    @classmethod
    def _get_issued_at_timestamp(cls) -> float:
        iat_timestamp = datetime.datetime.now().timestamp()
        return iat_timestamp

    @classmethod
    def _get_expires_data(cls, expires_in: float) -> dict:
        return dict(exp=expires_in)

    @classmethod
    def _get_issued_at_data(cls, issued_at: float) -> dict:
        return dict(iat=issued_at)

    @classmethod
    def _add_exp_to_payload(cls, payload: dict, expires_in: float) -> None:
        exp_data = cls._get_expires_data(expires_in)
        payload.update(exp_data)

    @classmethod
    def _add_iat_to_payload(cls, payload: dict, issued_at: float) -> None:
        iat_data = cls._get_issued_at_data(issued_at)
        payload.update(iat_data)

    @classmethod
    def _add_token_type_to_payload(cls, payload: dict, token_type: TokenType):
        payload[cls.token_type_field] = token_type.value

    @classmethod
    def _encode(cls, payload: dict) -> str:
        return jwt.encode(payload=payload, key=str(SECRET_KEY), algorithm=cls.algorithm)

    @classmethod
    def _decode(cls, token: str) -> Dict[str, Any]:
        print('jwt.decode(token, key=str(SECRET_KEY), algorithms=[cls.algorithm])', token)
        rr = jwt.decode(token, key=str(SECRET_KEY), algorithms=[cls.algorithm])
        print('rr = jwt.decode(token, key=str(SECRET_KEY), algorithms=[cls.algorithm])', rr)
        return rr

    @classmethod
    def create_access_token(cls, data: dict) -> Tuple[str, float]:
        """
        Создать access токен

        :param data: payload данные
        :return: access токен, время истечения
        """
        payload = data.copy()

        issued_at = cls._get_issued_at_timestamp()
        cls._add_iat_to_payload(payload=payload, issued_at=issued_at)

        expires_in = cls._get_expires_timestamp_by_delta(cls.access_token_expires)
        cls._add_exp_to_payload(payload=payload, expires_in=expires_in)

        cls._add_token_type_to_payload(payload=payload, token_type=TokenType.access)

        encoded_jwt = cls._encode(payload=payload)

        return encoded_jwt, expires_in

    @classmethod
    def create_refresh_token(cls, data: dict) -> Tuple[str, float]:
        """
        Создать refresh токен

        :param data: payload данные
        :return: refresh токен, время истечения
        """
        payload = data.copy()

        issued_at = cls._get_issued_at_timestamp()
        cls._add_iat_to_payload(payload=payload, issued_at=issued_at)

        expires_in = cls._get_expires_timestamp_by_delta(cls.refresh_token_expires)
        cls._add_exp_to_payload(payload=payload, expires_in=expires_in)

        cls._add_token_type_to_payload(payload=payload, token_type=TokenType.refresh)

        encoded_jwt = cls._encode(payload=payload)

        return encoded_jwt, expires_in

    @classmethod
    def decode_token(cls, token: str) -> Dict[str, Any]:
        """
        Декодировать токен

        :param token: токен
        :return: payload
        :raises jwt.PyJWTError: если произошла ошибка при декодировании токена или токен не валиден
        """
        payload = cls._decode(token=token)
        return payload

    @classmethod
    def _is_access_token_type_in_payload(cls, payload: dict) -> bool:
        return payload.get(cls.token_type_field) == TokenType.access.value

    @classmethod
    def _is_refresh_token_type_in_payload(cls, payload: dict) -> bool:
        return payload.get(cls.token_type_field) == TokenType.refresh.value

    @classmethod
    def is_access_token(cls, token: str) -> bool:
        """
        Является ли токен access токеном

        :param token: токен
        :return: bool
        :raises jwt.PyJWTError: если произошла ошибка при декодировании токена или токен не валиден
        """
        payload = cls._decode(token=token)
        return cls._is_access_token_type_in_payload(payload=payload)

    @classmethod
    def is_refresh_token(cls, token: str) -> bool:
        """
        Является ли токен refresh токеном

        :param token: токен
        :return: bool
        :raises jwt.PyJWTError: если произошла ошибка при декодировании токена или токен не валиден
        """
        payload = cls._decode(token=token)
        return cls._is_refresh_token_type_in_payload(payload=payload)

    @classmethod
    def is_access_token_by_payload(cls, payload: dict) -> bool:
        """
        Проверка token type в payload на access значение

        :param payload: payload токена
        :return: bool
        """
        return cls._is_access_token_type_in_payload(payload=payload)

    @classmethod
    def is_refresh_token_by_payload(cls, payload: dict) -> bool:
        """
        Проверка token type в payload на refresh значение

        :param payload: payload токена
        :return: bool
        """
        return cls._is_refresh_token_type_in_payload(payload=payload)
