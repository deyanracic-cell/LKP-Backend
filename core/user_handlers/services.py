from core.auth.models import User
from core.srv.db.mongodb import engine
from core.user_handlers.schemes import NewUserSupplierScheme


async def update_user_service(user_data: NewUserSupplierScheme):
    """Функция для изменения пользователя"""
    edited_user = await engine.find_one(User, User.email == user_data.email)
    edited_user.email = user_data.email
    edited_user.counterparty_code = user_data.counterparty_code
    edited_user.password = user_data.password
    edited_user.full_name = user_data.full_name
    await engine.save(edited_user)


async def create_users_service(user_date):
    """Функция дли создания пользователя"""
    users_list = [User.parse_doc(dict(u)) for u in user_date]
    await engine.save_all(users_list)
