from fastapi.security import APIKeyHeader
from passlib.context import CryptContext
import hashlib


api_key_header = APIKeyHeader(name="Authorization", auto_error=False)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# def get_password_hash(password):
#     return pwd_context.hash(password)

def get_password_hash(password):
    '''
    Хэширование пароля
    '''
    hash = hashlib.md5(bytes(password, encoding='utf-8'))
    hash.hexdigest()
    return hash.hexdigest()