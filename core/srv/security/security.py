import secrets

from fastapi.security import APIKeyHeader
from passlib.context import CryptContext
import hashlib

api_key_header = APIKeyHeader(name="Authorization", auto_error=False)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password):
    '''
    Хэширование пароля
    '''
    hash = hashlib.md5(bytes(password, encoding='utf-8'))
    hash.hexdigest()
    return hash.hexdigest()


def get_password_salt_hash(password):
    '''
    Хэширование пароля
    '''
    salt = secrets.token_hex(4)
    hash_object = salt + str(hashlib.md5(bytes(salt, encoding='utf-8') +
                                         bytes(password, encoding='utf-8')).hexdigest())
    return hash_object


def verify_password(plain_password, hashed_password) -> bool:
    """
    Сравнение введенного пароля с хэшем
    """
    salt = hashed_password[:len(hashed_password) - 32]
    hash_object = salt + str(hashlib.md5(bytes(salt, encoding='utf-8') +
                                         bytes(plain_password, encoding='utf-8')).hexdigest())
    return hashed_password == hash_object
