from fastapi.security import APIKeyHeader
from passlib.context import CryptContext


api_key_header = APIKeyHeader(name="Authorization", auto_error=False)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password):
    return pwd_context.hash(password)
