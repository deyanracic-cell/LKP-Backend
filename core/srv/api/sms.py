"""
Методы взаимодействия с сервисом отправки смс
"""
import requests
from fastapi import status
from core.srv.config import SMS_LOGIN, SMS_PASSWORD, SMS_URL

def send_sms(phone, message):
    url = SMS_URL + f'/Sms/Send?Login={SMS_LOGIN}' \
                    f'&Password={SMS_PASSWORD}' \
                    f'&DestinationAddress={phone}' \
                    f'&SourceAddress' \
                    f'=Clubberi&Data={message} '
    print(url)
    r = requests.post(url)
    if r.status_code != status.HTTP_200_OK:
        raise Exception(f'При отправки смс произошла ошибка: {r.text}')
    print(r.text)


def get_balance():
    url = SMS_URL + f'/User/Balance?Login={SMS_LOGIN}&Password={SMS_PASSWORD}'
    print(url)
    r = requests.post(url)
    print(r.text)
    return r.text
