import os
import re
from typing import Optional

from dependency_injector.wiring import Provide, inject
from email_validator import EmailNotValidError, validate_email
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from loguru import logger
from odmantic import ObjectId, query

from core.api.apps.auth.models import Permission, Role, Service, User
from core.api.apps.customer.models import Customer
from core.api.apps.form_supplier.models import FormSupplier, FormSupplierHistory
from core.api.apps.user_managers.user_services_managers import UserServiceRoleDBManger
from core.base.schemas.responses import SuccessResponseData
from core.models import get_item_from_id
from core.srv.config import PREFIX_ADMIN, TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user, get_user_from_login
from core.srv.security.security import get_password_hash
from core.srv.services.external_services_container import ExternalServicesContainer
from core.srv.services.security.containers import SecurityContainer
from core.srv.services.tasks.containers import UpdateUserIn1CTasksContainer
from core.srv.services.tasks.models import UploadUserTo1CTaskData
from core.srv.services.users.containers import UsersAppContainer
from core.srv.services.users.services.user import UserService

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get("/users")
async def users_get(
    request: Request,
    login: Optional[str] = None,
    name: Optional[str] = None,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    role: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
    sort_column: Optional[str] = None,
    sort_direction: Optional[str] = "asc",
):
    """Список пользователей"""
    logger.info(
        f"users_get: {login}, {name}, {email}, {phone}, {role}, "
        f"{page}, {page_size}, {sort_column}, {sort_direction}"
    )

    params = {}

    if login and login != "":
        params["_id"] = {"$regex": re.escape(login), "$options": "i"}
    if name and name != "":
        params["name"] = {"$regex": re.escape(name), "$options": "i"}
    if email and email != "":
        params["email"] = {"$regex": re.escape(email), "$options": "i"}
    if phone and phone != "":
        params["phone"] = phone.replace(r"[^\d]", "")
    if role and role != "":
        try:
            role_id = ObjectId(role)
            params["roles"] = role_id
        except Exception as e:
            logger.error(f"Invalid role ID: {e}")

    total_users = await engine.count(User, params)

    skip = (page - 1) * page_size if page > 0 else 0

    sort_expr = None
    if sort_column:
        if sort_direction == "asc":
            if sort_column == "name":
                sort_expr = query.asc(User.name)
            elif sort_column == "login":
                sort_expr = query.asc(User.login)
            elif sort_column == "phone":
                sort_expr = query.asc(User.phone)
            elif sort_column == "email":
                sort_expr = query.asc(User.email)
        else:
            if sort_column == "name":
                sort_expr = query.desc(User.name)
            elif sort_column == "login":
                sort_expr = query.desc(User.login)
            elif sort_column == "phone":
                sort_expr = query.desc(User.phone)
            elif sort_column == "email":
                sort_expr = query.desc(User.email)

    users = await engine.find(User, params, skip=skip, limit=page_size, sort=sort_expr)

    roles = await engine.find(Role)
    user_auth = await get_item_user(request)

    total_pages = (total_users + page_size - 1) // page_size

    logger.info(f"users_get: {total_pages}")

    return templates.TemplateResponse(
        "users.html",
        {
            "request": request,
            "users": users,
            "roles": roles,
            "user_auth": user_auth,
            "total_users": total_users,
            "current_page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "filters": {
                "login": login or "",
                "name": name or "",
                "email": email or "",
                "phone": phone or "",
                "role": role or "",
            },
            "sort": {"column": sort_column, "direction": sort_direction},
        },
    )


async def roles_with_selected(selected_roles):
    roles = []
    _roles = await engine.find(Role)
    for role in _roles:
        selected = False
        for selected_role in selected_roles:
            if selected_role == role.id:
                selected = True
                break
        roles.append({"id": role.id, "name": role.name, "selected": selected})

    return roles


async def permissions_with_selected(selected_permissions):
    permissions = []

    _permissions = await engine.find(Permission)
    for permission in _permissions:
        selected = False
        for selected_permission in selected_permissions:
            if selected_permission == permission.id:
                selected = True
                break
        permissions.append(
            {
                "id": permission.id,
                "method": permission.method,
                "endpoint": permission.endpoint,
                "selected": selected,
            }
        )

    return permissions


async def services_with_selected(selected_services):
    """Подготовка списка сервисов с отметкой выбранных"""
    services = []
    _services = await engine.find(Service)
    user_service_names = set()

    if selected_services:
        for svc in selected_services:
            if isinstance(svc, str):
                user_service_names.add(svc)

    for service in _services:
        selected = service.name in user_service_names
        services.append({"name": service.name, "title": service.title or service.name, "selected": selected})

    return services


@router.get("/users/{login}")
@inject
async def user_get(
    request: Request,
    login: str,
    user_service: UserService = Depends(Provide[UsersAppContainer.user_service]),
):
    user = await user_service.get_user_by_id(login)
    roles = await roles_with_selected(user.roles if user else [])
    services = await services_with_selected(user.services if user else [])
    user_auth = await get_item_user(request)

    # Загружаем данные контрагентов для отображения в админке
    customers_data = []
    if user and user.customers:
        try:
            # pylint: disable=no-member
            customers_data = await engine.find(Customer, Customer.id.in_(user.customers))
            logger.debug(f"Загружено {len(customers_data)} контрагентов для пользователя {login}")
        except Exception as e:
            logger.error(f"Ошибка загрузки контрагентов для пользователя {login}: {e}")

    return templates.TemplateResponse(
        "user.html",
        {
            "request": request,
            "data": user,
            "roles": roles,
            "services": services,
            "login_old": login,
            "user_auth": user_auth,
            "customers_data": customers_data,
        },
    )


@router.post("/users/{login}")
async def user_post(request: Request, login: str):
    form = await request.form()
    if login == "new":
        new_login = form.get("login")
        old_user = await get_user_from_login(new_login)
        if old_user:
            raise HTTPException(400, detail=f"User {new_login} exist")
        user = User(login=new_login.lower())
    else:
        user = await get_user_from_login(login)
    if user is None:
        raise HTTPException(400, detail="User not found")

    try:
        user.name = form.get("name")
        user.email = form.get("email")
        user.phone = form.get("phone")
        user.UUID = form.get("UUID")

        # Обработка not_use_phone checkbox
        not_use_phone_value = form.get("not_use_phone")
        user.not_use_phone = not_use_phone_value in ("1", 1, True, "true", "on")

        logger.info(
            f"Сохранение пользователя {login}: not_use_phone получено={not_use_phone_value}, "
            f"установлено={user.not_use_phone}"
        )

        # Обработка сервисов
        services_list = []
        form_services = form.getlist("services[]")
        logger.info(f"Получены сервисы из формы для пользователя {login}: {form_services}")

        # Собираем уникальные роли из всех выбранных сервисов
        all_roles_from_services = set()

        for service_name in form_services:
            if service_name:
                service = await engine.find_one(Service, Service.name == service_name)
                if service:
                    services_list.append(service_name)
                    # Добавляем роли этого сервиса в общий набор
                    if service.roles:
                        all_roles_from_services.update(service.roles)
                else:
                    logger.warning(f"Сервис {service_name} не найден в БД")

        user.services = services_list
        logger.info(f"Установлены сервисы для пользователя {login}: {services_list}")

        # Устанавливаем роли из всех выбранных сервисов
        user.roles = list(all_roles_from_services)
        logger.info(f"Установлены роли из сервисов для пользователя {login}: {len(user.roles)} ролей")

        psw = form.get("password")
        if psw is not None and psw != "":
            user.hashed_password = get_password_hash(psw)

        if user.email:
            try:
                validate_email(user.email, check_deliverability=False)
            except EmailNotValidError as e:
                raise HTTPException(400, detail=f"Invalid email: {e}")

        await engine.save(user)
        logger.info(f"Пользователь {login} успешно сохранён в БД с сервисами: {user.services}")

        # Создаём задачу для отправки изменений в 1С
        update_user_tasks_service = UpdateUserIn1CTasksContainer().service()
        await update_user_tasks_service.add(UploadUserTo1CTaskData(user_login=user.login))
        logger.info(f"Создана задача отправки пользователя {login} в 1С")

        # Редирект на список пользователей
        return RedirectResponse(url=f"{PREFIX_ADMIN}/users", status_code=303)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to add data: {e}")


@router.post("/users/{login}/repeat-registration")
@inject
async def user_repeat_registration(
    request: Request,
    login: str,
    user_service: UserService = Depends(Provide[UsersAppContainer.user_service]),
):
    """Повторная регистрация пользователя на CorePortal."""
    try:
        user = await user_service.get_user_by_id(login)
        if not user:
            raise HTTPException(404, detail="Пользователь не найден")

        customer = None
        if user.current_customer:
            customer = await engine.find_one(Customer, Customer.id == user.current_customer)

        if not customer:
            raise HTTPException(400, detail="Контрагент не найден для пользователя")

        registration_data = {
            "inn": customer.inn or "",
            "name": customer.name or "",
            "user": {
                "fio": user.name or "",
                "phone": user.phone or "",
                "email": user.login or "",
            },
        }

        external_services = ExternalServicesContainer()
        corportal_service = external_services.corportal_service()

        try:
            await corportal_service.delete_user(
                inn=customer.inn or "",
                name=customer.name or "",
                fio=user.name or "",
                phone=user.phone or "",
                email=user.login or "",
                user_id=user.login,
            )
            logger.info(f"Удалена существующая регистрация для пользователя {login}")
        except Exception as e:
            logger.warning(f"Не удалось удалить существующую регистрацию: {e}")

        result = await corportal_service.register_partner(registration_data=registration_data, user_id=user.login)

        logger.info(f"Повторная регистрация успешна для пользователя {login}")

        return SuccessResponseData(
            status=True,
            messages=["Регистрация успешно отправлена повторно"],
            data=result,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка при повторной регистрации пользователя {login}: {e}")
        raise HTTPException(500, detail=f"Не удалось повторить регистрацию: {str(e)}")


async def delete_user_supplier_forms(user_login: str, login_service=None) -> None:
    """Удаляет анкеты поставщика, связанные файлы и Redis кэш"""
    try:
        if login_service:
            try:
                deleted_redis = await login_service.clear_failed_logins_by_login(user_login)
                if deleted_redis > 0:
                    logger.info(f"Cleared {deleted_redis} failed login records from Redis for {user_login}")
            except Exception as e:
                logger.warning(f"Failed to clear Redis failed logins for {user_login}: {e}")

        forms = await engine.find(FormSupplier, FormSupplier.user_login == user_login)

        deleted_forms = 0
        deleted_files = 0
        deleted_history = 0

        for form in forms:
            if form.fourth_step and form.fourth_step.file_list:
                for file_record in form.fourth_step.file_list:
                    if file_record.path_real and os.path.isfile(file_record.path_real):
                        try:
                            os.remove(file_record.path_real)
                            deleted_files += 1
                            logger.info(f"Deleted file: {file_record.path_real}")
                        except OSError as e:
                            logger.warning(f"Failed to delete file {file_record.path_real}: {e}")

            history_records = await engine.find(FormSupplierHistory, FormSupplierHistory.form_id == str(form.id))
            for history in history_records:
                await engine.delete(history)
                deleted_history += 1

            await engine.delete(form)
            deleted_forms += 1

        logger.info(
            f"User {user_login} cleanup: {deleted_forms} forms, {deleted_files} files,"
            f" {deleted_history} history records"
        )

    except Exception as e:
        logger.error(f"Error deleting supplier forms for user {user_login}: {e}")
        raise


@router.get("/user-delete/{elm_id}")
@inject
async def user_delete(
    request: Request,
    elm_id: str,
    login_service=Depends(Provide[SecurityContainer.login_service]),
    corportal_service=Depends(Provide[ExternalServicesContainer.corportal_service]),
):
    """Удаление пользователя с отправкой запроса в CorPortal"""
    try:
        user = await engine.find_one(User, User.login == elm_id)
        if user is None:
            raise HTTPException(400, detail="User not found")

        # Извлекаем данные пользователя и первого контрагента для отправки в CorPortal
        customer_inn = ""
        customer_name = ""

        if user.customers and len(user.customers) > 0:
            try:
                first_customer_id = user.customers[0]
                customer = await engine.find_one(Customer, Customer.id == first_customer_id)
                if customer:
                    customer_inn = customer.inn or ""
                    customer_name = customer.name or ""
                    logger.info(
                        f"Найден контрагент для пользователя {elm_id}: inn={customer_inn}, name={customer_name}"
                    )
                else:
                    logger.warning(f"Контрагент с id {first_customer_id} не найден для пользователя {elm_id}")
            except Exception as e:
                logger.error(f"Ошибка при получении контрагента для пользователя {elm_id}: {e}")

        # Отправляем запрос на удаление в CorPortal
        user_fio = user.name or ""
        user_phone = user.phone or ""
        user_email = user.email or ""

        logger.info(f"Отправка запроса на удаление пользователя {elm_id} в CorPortal")
        delete_success = await corportal_service.delete_user(
            inn=customer_inn,
            name=customer_name,
            fio=user_fio,
            phone=user_phone,
            email=user_email,
        )

        if not delete_success:
            logger.error(f"Не удалось удалить пользователя {elm_id} из CorPortal")
            raise HTTPException(
                500,
                detail="Failed to delete user from CorPortal. User not deleted from local database.",
            )

        await delete_user_supplier_forms(user.login, login_service=login_service)
        await engine.delete(user)
        logger.info(f"User deleted from local database: {user.login}")

    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to user delete: {e}")

    return RedirectResponse(f"{PREFIX_ADMIN}/users")


@router.get("/user-delete-local/{elm_id}")
@inject
async def user_delete_local(
    request: Request,
    elm_id: str,
    login_service=Depends(Provide[SecurityContainer.login_service]),
):
    """Удаление пользователя только из MongoDB БЕЗ отправки в CorPortal"""
    try:
        user = await engine.find_one(User, User.login == elm_id)
        if user is None:
            raise HTTPException(400, detail="User not found")

        logger.info(f"Локальное удаление пользователя {elm_id} без отправки в CorPortal")

        try:
            await delete_user_supplier_forms(user.login, login_service=login_service)
        except Exception as e:
            logger.error(f"Ошибка при удалении форм поставщика для {elm_id}: {e}")
            raise HTTPException(500, detail=f"Failed to delete user supplier forms: {e}")

        await engine.delete(user)
        logger.info(f"User deleted from local MongoDB: {user.login}")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to delete user locally: {e}")

    return RedirectResponse(f"{PREFIX_ADMIN}/users")


@router.get("/roles")
async def roles_get(request: Request):
    items = await engine.find(Role)
    permissions = await engine.find(Permission)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse(
        "roles.html",
        {"request": request, "items": items, "permissions": permissions, "user_auth": user_auth},
    )


@router.get("/role_list")
async def roles_list():
    """
    Список ролей
    """
    roles = await engine.find(Role)
    return roles


# TODO: Сделать отображение уже выбранных пермишенов
@router.get("/roles/{id}")
async def role_get(request: Request, id):
    item = await get_item_from_id(request, Role)
    if item is not None and item.disabled is None:
        item.disabled = False

    permissions = await permissions_with_selected(item.access if item else [])
    user_auth = await get_item_user(request)

    return templates.TemplateResponse(
        "role.html",
        {
            "request": request,
            "data": item,
            "role_old": id,
            "permissions": permissions,
            "user_auth": user_auth,
        },
    )


@router.post("/roles/{id}")
async def role_post(request: Request, id):
    item = await get_item_from_id(request, Role)
    form = await request.form()

    if item is None:
        if id == "new":
            item = Role(name=form.get("name"), access=[], disabled=False)
        else:
            raise HTTPException(400, detail="Role not found")
    try:
        perms_list = []
        form_perms = form.getlist("permissions[]")
        for i in form_perms:
            perms = await engine.find_one(Permission, Permission.id == ObjectId(i))
            perms_list.append(perms.id)

        if len(perms_list) == 0:
            raise HTTPException(400, detail="Permissions not changed")

        item.name = form.get("name")
        item.access = perms_list
        item.disabled = form.get("disabled")

        await engine.save(item)
        return {"resultCode": 0, "messages": [], "data": []}
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to add data: {e}")


@router.get("/role-delete/{id}")
async def role_delete(request: Request):
    try:
        item = await get_item_from_id(request, Role)

        if item is None:
            raise HTTPException(400, detail="Role not found")

        await engine.delete(item)
        # Дальше костыль для обновления юзеров, у которых была эта роль
        users = await engine.find(User)
        for user in users:
            for role in user.roles:
                if role == item.id:
                    index = user.roles.index(role)
                    user.roles.pop(index)
                    await engine.save(user)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to add data: {e}")

    return RedirectResponse(f"{PREFIX_ADMIN}/roles")


@router.get("/permissions")
async def permissions_get(request: Request):
    items = await engine.find(Permission, sort=Permission.endpoint)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("permissions.html", {"request": request, "items": items, "user_auth": user_auth})


@router.get("/permissions/{id}")
async def permission_get(request: Request):
    item = await get_item_from_id(request, Permission)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("permission.html", {"request": request, "data": item, "user_auth": user_auth})


@router.post("/permissions/{id}")
async def permissions_post(request: Request):
    item = await get_item_from_id(request, Permission)

    if item is None:
        if request.path_params["id"] == "new":
            item = Permission(endpoint="", method="")
        else:
            raise HTTPException(400, detail="Permission not found")

    if request.method == "POST":
        try:
            form = await request.form()
            form_fields = form._dict
            item.endpoint = form_fields["endpoint"]
            item.method = form_fields["method"].upper()

            await engine.save(item)

            return RedirectResponse(f"{PREFIX_ADMIN}/permissions", status_code=303)
        except HTTPException as e:
            raise HTTPException(400, detail=e.detail)
        except Exception as e:
            raise HTTPException(400, detail=f"Failed to add data: {e}")


@router.get("/permission-delete/{id}")
async def permissions_delete(request: Request):
    try:
        item = await engine.find_one(Permission, Permission.id == ObjectId(request.path_params["id"]))
        if item is None:
            raise HTTPException(400, detail="Permission not found")

        await engine.delete(item)
        roles = await engine.find(Role)
        for role in roles:
            for permis in role.access:
                if permis == item.id:
                    index = role.access.index(permis)
                    role.access.pop(index)
                    await engine.save(role)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to permission delete: {e}")

    return RedirectResponse(f"{PREFIX_ADMIN}/permissions")


@router.get("/services")
async def services_get(request: Request):
    services = await engine.find(Service)
    roles = await engine.find(Role)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse(
        "services.html",
        {"request": request, "services": services, "roles": roles, "user_auth": user_auth},
    )


@router.get("/services/{service_name}")
async def service_get(request: Request, service_name):
    service = await engine.find_one(Service, Service.name == service_name)

    selected_roles = await roles_with_selected(service.roles if service else [])
    user_auth = await get_item_user(request)
    return templates.TemplateResponse(
        "service.html",
        {
            "request": request,
            "roles": selected_roles,
            "service": service,
            "service_name": service_name,
            "user_auth": user_auth,
        },
    )


@router.post("/services/{service_name}")
async def services_post(request: Request, service_name):
    try:
        form = await request.form()
        service = await engine.find_one(Service, Service.name == service_name)

        if service is None:
            if service_name == "new":
                service = Service(name=form.get("name").strip())
            else:
                raise HTTPException(400, detail="service not found")

        role_list = list(map(ObjectId, form.getlist("roles[]")))
        user_service_role_db_manger = UserServiceRoleDBManger(new_roles=role_list, service=service)
        await user_service_role_db_manger.change_user_roles_by_service_v1()

        if not role_list:
            raise HTTPException(400, detail="Roles not changed")
        service.roles = role_list
        service.title = form.get("title").strip()
        service.description = form.get("description").strip()
        service.code = form.get("code").strip()
        service.partner_view = form.get("partner_view")
        await engine.save(service)

        return SuccessResponseData()
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to add data: {e}")


@router.get("/services/delete/{service_name}")
async def delete_service(request: Request, service_name):
    try:
        service = await engine.find_one(Service, Service.name == service_name)
        user_service_role_db_manger = UserServiceRoleDBManger(new_roles=[], service=service)
        await user_service_role_db_manger.change_user_roles_by_service_v1()
        await user_service_role_db_manger.delete_services_of_user()

        if service is None:
            raise HTTPException(400, detail="Service not found")

        await engine.delete(service)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to add data: {e}")
    return RedirectResponse(f"{PREFIX_ADMIN}/services")
