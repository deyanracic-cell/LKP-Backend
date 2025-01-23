"""
Обмен с порталом Bitrix
"""

import xml.etree.ElementTree as ET

from exchangelib import Account, Credentials

from core.srv.config import EMAIL_LKP, EMAIL_PSW, EMAIL_USER


async def set_email_read(item) -> bool:
    try:
        item.is_read = True
        # item.save(update_fields=['is_read'])
    except Exception as e:
        print(f"email read error: {str(e)}")
        return False

    return True


async def read_items(account: Account):
    try:
        return account.inbox.filter(is_read=False).order_by("-datetime_received")[:1000]
    except Exception as e:
        print(f"email read error: {str(e)}")
        return None


def load_user(root_node: ET.Element):
    for child in root_node:
        print("oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo", child.tag, child.attrib)


def pars_manager(root_node: ET.Element):
    tags = root_node.tag.split("{urn:oasis:names:tc:entity:xmlns:xml:catalog}")
    if len(tags) > 1:
        load_user(root_node)

    for neighbor in root_node.iter("catalog"):
        print("tttttttttttttttttttttttttttttttttttt", neighbor.attrib)


async def run_load_user_from_portal() -> None:
    print(f'Start email "{EMAIL_LKP}" read...')

    credentials = Credentials(EMAIL_USER, EMAIL_PSW)
    account = Account(EMAIL_LKP, credentials=credentials, autodiscover=True)

    items = await read_items(account)
    if items is None:
        return

    for item in items:
        print(item.subject, item.sender, item.datetime_received)
        for attachment in item.attachments:
            if attachment.content_type == "text/xml":
                print(attachment.name, attachment.content_type, attachment.content.decode("utf-8"))

                root_node = ET.fromstring(attachment.content.decode("utf-8"))
                pars_manager(root_node)

                for country in root_node.findall("delegatePublic"):
                    print("iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", country)

                for tag in root_node.findall("catalog/delegatePublic"):
                    h_value = tag.get("heading")
                    if h_value is not None:
                        print(h_value)
                        t_value = tag.get("publicIdStartString")
                        if t_value is not None:
                            print(t_value)

        await set_email_read(item)
