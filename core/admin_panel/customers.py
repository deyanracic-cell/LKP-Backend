from typing import Optional

from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from loguru import logger
from odmantic import ObjectId
from starlette.exceptions import HTTPException

from core.api.apps.auth.models import User
from core.api.apps.customer.models import Customer
from core.api.apps.form_supplier.models import FormSupplier
from core.srv.config import PREFIX_ADMIN, TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get("/")
async def customers_get(
    request: Request,
    code: Optional[str] = None,
    name: Optional[str] = None,
    inn: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
):
    """Список контрагентов с фильтрацией и пагинацией"""
    logger.info(f"customers_get: code={code}, name={name}, inn={inn}, page={page}")

    params = {}
    if code:
        params["code"] = {"$regex": code, "$options": "i"}
    if name:
        params["name"] = {"$regex": name, "$options": "i"}
    if inn:
        params["inn"] = {"$regex": inn, "$options": "i"}

    total_customers = await engine.count(Customer, params)
    skip = (page - 1) * page_size if page > 0 else 0

    customers = await engine.find(Customer, params, skip=skip, limit=page_size, sort=Customer.code)
    user_auth = await get_item_user(request)

    total_pages = (total_customers + page_size - 1) // page_size

    return templates.TemplateResponse(
        "customers.html",
        {
            "request": request,
            "customers": customers,
            "user_auth": user_auth,
            "total_customers": total_customers,
            "current_page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "filters": {
                "code": code or "",
                "name": name or "",
                "inn": inn or "",
            },
        },
    )


@router.get("/{customer_id}")
async def customer_get(request: Request, customer_id: str):
    """Получение детальной информации по контрагенту с связанными данными"""
    user_auth = await get_item_user(request)

    if customer_id == "new":
        customer = None
        related_users = []
        related_forms = []
    else:
        try:
            customer = await engine.find_one(Customer, Customer.id == ObjectId(customer_id))
            if not customer:
                raise HTTPException(404, detail="Контрагент не найден")

            # Загружаем связанных пользователей (у которых этот customer в списке customers)
            related_users = await engine.find(User, {"customers": ObjectId(customer_id)})
            logger.debug(f"Найдено {len(related_users)} пользователей для контрагента {customer_id}")

            # Загружаем связанные анкеты FormSupplier
            related_forms = await engine.find(FormSupplier, FormSupplier.customer == ObjectId(customer_id))
            logger.debug(f"Найдено {len(related_forms)} анкет для контрагента {customer_id}")

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Ошибка при получении контрагента {customer_id}: {e}")
            raise HTTPException(400, detail=f"Ошибка загрузки данных: {e}") from e

    return templates.TemplateResponse(
        "customer.html",
        {
            "request": request,
            "data": customer,
            "customer_id": customer_id,
            "user_auth": user_auth,
            "related_users": related_users,
            "related_forms": related_forms,
        },
    )


@router.post("/{customer_id}")
async def customer_post(request: Request, customer_id: str):
    """Сохранение данных контрагента"""
    form = await request.form()

    try:
        if customer_id == "new":
            code = form.get("code")
            if not code:
                raise HTTPException(400, detail="Код контрагента обязателен")

            existing = await engine.find_one(Customer, Customer.code == code)
            if existing:
                raise HTTPException(400, detail=f"Контрагент с кодом {code} уже существует")

            customer = Customer(code=code)
        else:
            customer = await engine.find_one(Customer, Customer.id == ObjectId(customer_id))
            if not customer:
                raise HTTPException(400, detail="Контрагент не найден")

        customer.name = form.get("name") or f"Контрагент {customer.code}"
        customer.inn = form.get("inn") or None
        customer.kpp = form.get("kpp") or None
        customer.address = form.get("address") or None

        await engine.save(customer)
        logger.info(f"Контрагент {customer.code} успешно сохранен")

        return {"resultCode": 0, "messages": [], "data": []}

    except HTTPException as e:
        raise HTTPException(400, detail=e.detail) from e
    except Exception as e:
        logger.error(f"Ошибка при сохранении контрагента: {e}")
        raise HTTPException(400, detail=f"Ошибка сохранения: {e}") from e


@router.get("/delete/{customer_id}")
async def customer_delete(customer_id: str):
    """Удаление контрагента"""
    try:
        customer = await engine.find_one(Customer, Customer.id == ObjectId(customer_id))
        if not customer:
            raise HTTPException(400, detail="Контрагент не найден")

        await engine.delete(customer)
        logger.info(f"Контрагент {customer.code} успешно удален")

    except HTTPException as e:
        raise HTTPException(400, detail=e.detail) from e
    except Exception as e:
        logger.error(f"Ошибка при удалении контрагента: {e}")
        raise HTTPException(400, detail=f"Ошибка удаления: {e}") from e

    return RedirectResponse(f"{PREFIX_ADMIN}/customers")


@router.post("/{customer_id}/toggle_main_user")
async def toggle_main_user(customer_id: str, request: Request):
    """Переключение признака main_user на противоположное значение"""
    try:
        form = await request.form()
        user_login = form.get("user_login")

        if not user_login:
            raise HTTPException(400, detail="user_login обязателен")

        # Проверяем существование контрагента
        customer = await engine.find_one(Customer, Customer.id == ObjectId(customer_id))
        if not customer:
            raise HTTPException(404, detail="Контрагент не найден")

        # Проверяем существование пользователя
        user = await engine.find_one(User, User.login == user_login)
        if not user:
            raise HTTPException(404, detail="Пользователь не найден")

        # Проверяем, что пользователь связан с этим контрагентом
        if ObjectId(customer_id) not in user.customers:
            raise HTTPException(400, detail="Пользователь не связан с этим контрагентом")

        # Переключаем значение main_user на противоположное
        new_value = not user.main_user
        user.main_user = new_value
        await engine.save(user)

        status_text = "главным" if new_value else "обычным"
        logger.info(f"Пользователь {user_login} установлен как {status_text} для контрагента {customer.code}")

        return {
            "resultCode": 0,
            "messages": [f"Пользователь установлен как {status_text}"],
            "data": {"main_user": new_value},
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка при переключении главного пользователя: {e}")
        raise HTTPException(400, detail=f"Ошибка переключения: {e}") from e
