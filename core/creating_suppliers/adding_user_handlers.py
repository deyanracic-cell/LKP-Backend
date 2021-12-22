import imaplib
from abc import abstractmethod, ABC
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pyexpat import ExpatError
from xml.dom import minidom
from email import message_from_bytes


class UserGetStrategy(ABC):
    """
    Базовый класс стратегий получения данных пользователей
    """
    @abstractmethod
    async def get_adding_user_object(self):
        pass


@dataclass
class MailUserHandler(UserGetStrategy):
    email: str
    email_imap: str
    password: str
    _xml_obj: any = None
    _processed_object: dict = None

    @property
    def processed_object(self):
        return self._processed_object

    @processed_object.setter
    def processed_object(self, value):
        self._processed_object = value

    @asynccontextmanager
    def _mail_connection(self):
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
                    "ФИО": node.getAttribute("ФИО"),
                    "ЭлектронныйАдрес": node.getAttribute("ЭлектронныйАдрес"),
                    "Пароль": node.getAttribute("Пароль"),
                    "КодКонтрагента": node.getAttribute("КодКонтрагента"),
                    "ТипОперации": node.getAttribute("ТипОперации")
                }
        except AttributeError:
            pass
        except ExpatError:
            pass
        except UnicodeDecodeError:
            pass

    async def get_adding_user_object(self):
        """
        Метод для возвращающий обработанные объекты добавления
        """
        async with self._mail_connection() as mail:
            mail.list()
            mail.select("INBOX")
            result, data = mail.uid('search', None, "ALL")
            latest_email_uid = data[0].split()

            for i in reversed(latest_email_uid):
                await self.parse_letter_to_xml(i, mail)
                await self.parse_xml_to_supplier()

                yield self._processed_object
