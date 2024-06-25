import json
from typing import Dict, List

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.exceptions import OutsourcingException


def add_parameter(name: str, value, params):
    if ((isinstance(value, int) or value)
            and value != 'None' and value != 'undefined'):
        params[name] = value
    return params


def add_user_body(body, user: User) -> Dict:
    return {**body.dict(),
            "user_uuid": user.UUID,
            "user_login": user.login
            }


def validate(content):
    if not content:
        raise Exception(f'при получении данных произошла ошибка')

    if not isinstance(content, (Dict, List)) and content.status_code == 400:
        raise OutsourcingException(*json.loads(content.body).get('messages'))

    if isinstance(content, dict) and content.get('error'):
        raise OutsourcingException(*content.get('messages'))
