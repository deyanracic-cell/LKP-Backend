import imaplib

from core.srv.config import EMAIL_LKP, EMAIL_PSW, EMAIL_LKP_IMAP

import imaplib, email

from email.header import Header, decode_header, make_header
import email


async def creating_suppliers():
    mail = imaplib.IMAP4_SSL(EMAIL_LKP_IMAP)
    # mail.login(EMAIL_LKP, EMAIL_PSW)
    mail.login('kozel.ai@samberi.com', "")
    mail.list()
    mail.select("INBOX")
    result, data = mail.uid('search', None, "ALL")
    latest_email_uid = data[0].split()[-1]
    result, data = mail.uid('fetch', latest_email_uid, '(RFC822)')
    raw_email = data[0][1]
    email_message = email.message_from_bytes(raw_email)

    # print(email_message['To'])
    print(email.utils.parseaddr(email_message['From']))
    # print(get_first_text_block(email_message))
    # print(email_message['Subject'])
    print(str(make_header(decode_header(email_message['Subject']))))
    for i in email_message.items():
        print(i)
    # for num in data[0].split():
    #     # typ, data = mail.fetch(num, "(BODY[HEADER.FIELDS (FROM)])")
    #     typ, data = mail.fetch(num, "(RFC822)")
    #
    #     msg = email.message_from_string(str(data[0][1]))
    #     print(msg)

    mail.close()
    mail.logout()

    # with MailBox('mail.samberi.com').login('undersupply@samberi.com', 'pzt3VoDE2m', 'INBOX') as mailbox:
    #     for msg in mailbox.fetch(A(all=True)):
    #         sender = msg.from_
    #         body = msg.text or msg.html
    #         print(msg.html)

