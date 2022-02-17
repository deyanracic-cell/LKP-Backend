from datetime import datetime, timedelta

import jwt

from core.srv.config import (ACCESS_TOKEN_EXPIRE_MINUTES,
                             REFRESH_TOKEN_EXPIRE_MINUTES)

SECRET_KEY = 'SECRET KEY'
ALGORITHM = "HS256"
access_token_jwt_subject = "access"
access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
refresh_token_expires = timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES)


def create_access_token(*, data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + access_token_expires
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, str(SECRET_KEY), algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(*, data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + refresh_token_expires
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, str(SECRET_KEY), algorithm=ALGORITHM)
    return encoded_jwt


def decode_token(token):
    payload = jwt.decode(token, str(SECRET_KEY), algorithms=[ALGORITHM])
    return payload
