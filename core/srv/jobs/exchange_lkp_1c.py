"""
Обмен с 1С:ЛКП
"""
import requests
from ..config import HEADERS, TRANSFER_URL
import ast


async def run_exchange_lkp_1c(url=TRANSFER_URL) -> None:
    r = requests.post(url, headers=HEADERS)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
