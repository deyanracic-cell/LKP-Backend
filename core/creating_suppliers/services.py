import imaplib

from core.srv.config import EMAIL_LKP, EMAIL_PSW, EMAIL_LKP_IMAP


async def creating_suppliers():
    mail = imaplib.IMAP4_SSL(EMAIL_LKP_IMAP)
    mail.login(EMAIL_LKP, EMAIL_PSW)
    mail.list()
    mail.select("inbox")
    result, data = mail.search(None, "ALL")

    ids = data[0]  # Получаем сроку номеров писем
    id_list = ids.split()
    latest_email_id = id_list[-1]
    result, data = mail.fetch(latest_email_id, "(RFC822)")
