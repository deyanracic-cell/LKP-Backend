import hashlib
import abc

from passlib.context import CryptContext

from core.srv.security.cache import AbstractPermissionsCache

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password, hashed_password) -> bool:
    """
    Сравнение введенного пароля с хэшем
    """
    salt = hashed_password[:len(hashed_password) - 32]
    hash_object = salt + str(hashlib.md5(bytes(salt, encoding='utf-8') +
                                         bytes(plain_password, encoding='utf-8')).hexdigest())
    if hashed_password == hash_object:
        return True
    else:
        return False


def get_password_hash(password):
    '''
    Хэширование пароля
    '''
    hash = hashlib.md5(bytes(password, encoding='utf-8'))
    hash.hexdigest()
    return hash.hexdigest()


class AbstractSecurity(abc.ABC):
    cache: AbstractPermissionsCache


class Security(AbstractSecurity):

    def __init__(self):
        pass
