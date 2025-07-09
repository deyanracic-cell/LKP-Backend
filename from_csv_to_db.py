import asyncio

import pandas as pd

from core.api.apps.auth.models import Role, User
from core.srv.db.mongodb import engine


async def to_db():
    df = pd.read_csv("users.csv", delimiter="\t")
    users = df.to_dict("records")
    role = await engine.find_one(Role, Role.name == "comm")
    for user in users[1:]:
        surname = (None if user.get("Фамилия") == "0" else user.get("Фамилия"),)
        first_name = (None if user.get("Имя") == "0" else user.get("Имя"),)

        dbuser = (
            User(
                disabled=user.get("Недействителен"),
                login=None if user.get("E-mail") == "0" else user.get("E-mail").lower(),
                hashed_password=None if user.get("Пароль") == "0" else user.get("Пароль"),
                roles=[role.id],
                name=str(first_name[0]) + " " + str(surname[0]) if surname else first_name,
                email=None if user.get("E-mail") == "0" else user.get("E-mail"),
                company=None if user.get("Организация") == "0" else user.get("Организация"),
                UUID=None if user.get("UUID") == "0" else user.get("UUID"),
            ),
        )
        await engine.save(dbuser[0])


loop = asyncio.get_event_loop()
loop.run_until_complete(to_db())
loop.close()
