from dataclasses import dataclass
from xml.dom import minidom
import imaplib
from email.header import Header, decode_header, make_header


@dataclass
class MailHandler():
    xml_obj: any
    processed_object: dict

    async def parse_xml(self):
        dom = minidom.parseString(self.xml_obj.decode('utf-8'))
        dom.normalize()

        node1 = dom.getElementsByTagName("СведенияОПользователе")[0]

        self.processed_object = {"name": + node1.nodeName,
                                 "ФИО": node1.getAttribute("ФИО"),
                                 "ЭлектронныйАдрес=": node1.getAttribute("ЭлектронныйАдрес"),
                                 "Пароль": node1.getAttribute("Пароль"),
                                 "КодКонтрагента": node1.getAttribute("КодКонтрагента"),
                                 "ТипОперации": node1.getAttribute("ТипОперации")}
