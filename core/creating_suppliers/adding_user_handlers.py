import imaplib
import re
from abc import abstractmethod, ABC
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pyexpat import ExpatError
from typing import Union, AsyncIterable, AsyncGenerator, Any
from xml.dom import minidom
from email import message_from_bytes
import ast


class UserGetStrategy(ABC):
    """
    Базовый класс стратегий получения данных пользователей
    """

    @abstractmethod
    async def get_users_data(self):
        pass


@dataclass
class MailUserHandler(UserGetStrategy):
    email: str
    email_imap: str
    password: str
    _processed_object: dict = None
    _xml_obj: any = None

    @property
    def processed_object(self):
        return self._processed_object

    @processed_object.setter
    def processed_object(self, value):
        self._processed_object = value

    @asynccontextmanager
    async def _mail_connection(self):
        """
        Менеджер контекста для подключения к почте
        """
        mail = imaplib.IMAP4_SSL(self.email_imap)
        mail.login(self.email, self.password)
        try:
            yield mail
        finally:
            mail.close()
            mail.logout()

    @staticmethod
    def delete_letter(letter_id, mail):
        """
        Удаляет письмо по id
        """
        mail.uid('STORE', letter_id, '+FLAGS', '(\Deleted)')

    @staticmethod
    def get_all_letters(mail):
        """
        Получение писем из почты
        """
        mail.list()
        mail.select("INBOX")
        result, data = mail.uid('search', None, "ALL")
        return data[0].split()

    @staticmethod
    def parse_xml_field_value(st: str):
        """
        Метод для обработки значения из xml
        """
        return re.findall(r",\".*\"}|,.*}", st)[0].strip("\"},")

    async def _mail_connection_decorator(self, func):
        """
        Декоратор для подключения к почте
        """

        async def wrapper():
            mail = imaplib.IMAP4_SSL(self.email_imap)
            mail.login(self.email, self.password)
            func(mail)
            mail.close()
            mail.logout()

        return wrapper

    async def parse_letter_to_xml(self, letter_id: str, mail):
        """
        Метод для парсинга письма
        """
        result, email_data = mail.uid('fetch', letter_id, "(RFC822)")
        raw_email = email_data[0][1]
        try:
            email_message = message_from_bytes(raw_email)
            self._xml_obj = email_message.get_payload()[1].get_payload(decode=True)
        except AttributeError:
            pass

    async def parse_xml_to_supplier(self):
        """
        Метод прсинга xml
        """
        try:
            dom = minidom.parseString(self._xml_obj.decode('utf-8'))
            dom.normalize()

            if dom.getElementsByTagName("СведенияОПользователе"):
                node = dom.getElementsByTagName("СведенияОПользователе")[0]

                self._processed_object = {
                    "full_name": self.parse_xml_field_value(node.getAttribute("ФИО")),
                    "email": self.parse_xml_field_value(node.getAttribute("ЭлектронныйАдрес")),
                    "password": self.parse_xml_field_value(node.getAttribute("Пароль")),
                    "counterparty_code": int(self.parse_xml_field_value(node.getAttribute("КодКонтрагента"))),
                    "transaction_type": self.parse_xml_field_value(node.getAttribute("ТипОперации"))
                }
        except AttributeError:
            pass
        except ExpatError:
            pass
        except UnicodeDecodeError:
            pass

    async def get_users_data(self):
        """
        Метод для возвращающий и удаляющий обработанные письма
        """
        async with self._mail_connection() as mail:
            all_letters_ids = self.get_all_letters(mail)

            for i in reversed(all_letters_ids):
                await self.parse_letter_to_xml(i, mail)
                await self.parse_xml_to_supplier()
                if self._processed_object:
                    yield self._processed_object
                    self.delete_letter(i, mail)
                self._processed_object = {}
