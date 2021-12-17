from dataclasses import dataclass

from core.auth.models import User
from core.base.models import Suppliers
from core.srv.func.http_client import AsyncBaseApi
from core.srv.db.mongo_utils import engine


@dataclass
class SuppliersHandler:
    suppliers_dict: dict
    user: dict

    async def create_suppliers(self):
        suppliers = Suppliers(

        )

        await engine.save(suppliers)

    async def add_suppliers_to_user(self):
        user = User(

        )
        await engine.save(user)