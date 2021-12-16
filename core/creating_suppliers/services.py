import imaplib, email
from email.header import Header, decode_header, make_header
import email
from xml.dom import minidom


async def creating_suppliers():
    mail = imaplib.IMAP4_SSL('mail.samberi.com')
    # mail.login('undersupply@samberi.com', 'pzt3VoDE2m')
    mail.login('kozel.ai@samberi.com', 'Uebermailru24102410')
    mail.list()
    mail.select("INBOX")
    result, data = mail.uid('search', None, "ALL")
    latest_email_uid = data[0].split()[-1]

    result, data = mail.uid('fetch', latest_email_uid, "(RFC822)")

    raw_email = data[0][1]
    email_message = email.message_from_bytes(raw_email)

    for payload in email_message.walk():
        if payload.get_content_type().lower() == 'text/plain':
            print(payload.get_payload())
    print(email_message['To'])
    print(email.utils.parseaddr(email_message['From']))
    print(email_message.get_payload(decode=True))
    print(str(make_header(decode_header(email_message['Subject']))))

    for item in email_message.items():
        print(item)

    data_xml = email_message.get_payload()[1].get_payload(decode=True)
    dom = minidom.parseString(data.decode('utf-8'))
    dom.normalize()

    node1 = dom.getElementsByTagName("СведенияОПользователе")[0]
    print("name=" + node1.nodeName)
    print("ФИО=" + node1.getAttribute("ФИО"))
    print("ЭлектронныйАдрес=" + node1.getAttribute("ЭлектронныйАдрес"))
    print("Пароль=" + node1.getAttribute("Пароль"))
    print("КодКонтрагента=" + node1.getAttribute("КодКонтрагента"))
    print("ТипОперации=" + node1.getAttribute("ТипОперации"))

    mail.close()
    mail.logout()
