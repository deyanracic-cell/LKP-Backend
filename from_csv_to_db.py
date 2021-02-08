from core.srv.db.mongodb import engine
from core.auth.models import User, Role
import pandas as pd
import asyncio

async def to_db():
    df = pd.read_csv("users.csv", delimiter='\t')
    users = df.to_dict('records')
    role = await engine.find_one(Role, Role.name == 'common')
    for user in users[1:]:
        dbuser = User(login=user.get('E-mail'),
                      hashed_password=user.get('Пароль'),
                      roles=[role.id],
                      name=user.get('Имя'),
                      surname=user.get('Фамилия'),
                      patronymic=user.get('Отчество'),
                      email=user.get('E-mail'),
                      company=user.get('Организация').replace('"', ''),
                      UUID=user.get('UUID'))
        await engine.save(dbuser)


loop = asyncio.get_event_loop()
loop.run_until_complete(to_db())
loop.close()