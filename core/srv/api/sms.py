"""
Методы взаимодействия с сервисом отправки смс
"""
import json
from datetime import datetime

import requests
from fastapi import status

from core.base.models import UserSendedSmsResult
from core.srv.config import SMS_LOGIN, SMS_PASSWORD, SMS_URL
from core.srv.db.mongodb import engine


def just_send_sms(phone, message):
    url = SMS_URL + f'/Sms/Send?Login={SMS_LOGIN}' \
                    f'&Password={SMS_PASSWORD}' \
                    f'&DestinationAddress={phone}' \
                    f'&SourceAddress' \
                    f'=Clubberi&Data={message} '

    return requests.post(url)


def sms_message(text: str) -> str:
    try:
        r = json.loads(text)
        return r['Desc']
    except:
        return text


async def send_sms(phone, message, code):
    url = SMS_URL + f'/Sms/Send?Login={SMS_LOGIN}' \
                    f'&Password={SMS_PASSWORD}' \
                    f'&DestinationAddress={phone}' \
                    f'&SourceAddress' \
                    f'=Clubberi&Data={message} '
    r = requests.post(url)
    user_sms = UserSendedSmsResult(phone=phone, code=str(code), date=datetime.now())
    if r.status_code != status.HTTP_200_OK:
        user_sms.text = sms_message(r.text)
        user_sms.sended = False
    else:
        user_sms.sended = True
    await engine.save(user_sms)


async def get_info_sms(phone: str, code: str):
    user_sms = await engine.find_one(UserSendedSmsResult,
                                     UserSendedSmsResult.phone == phone,
                                     UserSendedSmsResult.code == code,
                                     sort=UserSendedSmsResult.date.desc())
    return user_sms


def get_balance():
    url = SMS_URL + f'/User/Balance?Login={SMS_LOGIN}&Password={SMS_PASSWORD}'
    r = requests.post(url)
    return r.text
