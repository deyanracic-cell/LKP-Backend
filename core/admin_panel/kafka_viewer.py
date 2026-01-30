from typing import Optional

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from loguru import logger

from core.api.apps.auth.models import Role
from core.srv.config import KAFKA_PASSWORD, KAFKA_URL, KAFKA_USER, TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user
from core.srv.loggers.loggers import AppLogger
from core.srv.services.kafka.admin_service import KafkaAdminConfiguration, KafkaAdminService
from core.srv.services.kafka.consumer import ConsumerConfiguration, KafkaConsumerService
from core.srv.services.kafka.schemas.messages import KafkaMessageData

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


async def check_admin_role(request: Request):
    """Проверка наличия роли администратора у пользователя."""
    user = await get_item_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Не авторизован")

    user_roles = await engine.find(Role, Role.id.in_(user.roles))
    role_names = [r.name.lower() for r in user_roles]

    if "admin" not in role_names:
        raise HTTPException(status_code=403, detail="Требуется роль администратора")

    return user


@router.get("/kafka/topics", response_class=HTMLResponse)
async def kafka_topics_list(request: Request):
    """Отображение всех топиков Kafka с метаданными (только для администраторов)."""
    user = await check_admin_role(request)

    admin_config = KafkaAdminConfiguration(bootstrap_servers=KAFKA_URL, user=KAFKA_USER, password=KAFKA_PASSWORD)
    admin_service = KafkaAdminService(_configuration=admin_config)

    try:
        await admin_service.connect()
        topics = await admin_service.list_topics()
    except Exception as e:
        topics = []
        logger.error(f"Ошибка получения топиков Kafka: {e}")

    return templates.TemplateResponse(
        "kafka_topics.html",
        {
            "request": request,
            "topics": topics,
            "user_auth": user,
            "active_nav": "kafka_topics",
            "error": None if topics else "Не удалось подключиться к Kafka",
        },
    )


@router.get("/kafka/topics/{topic_name}", response_class=HTMLResponse)
async def kafka_topic_details(request: Request, topic_name: str, limit: Optional[int] = 100):
    """Отображение сообщений из конкретного топика (только для администраторов)."""
    user = await check_admin_role(request)

    admin_config = KafkaAdminConfiguration(bootstrap_servers=KAFKA_URL, user=KAFKA_USER, password=KAFKA_PASSWORD)
    admin_service = KafkaAdminService(_configuration=admin_config)

    consumer_config = ConsumerConfiguration(
        bootstrap_servers=KAFKA_URL,
        user=KAFKA_USER,
        password=KAFKA_PASSWORD,
        topic=topic_name,
        group_id=f"admin_viewer_{user.login}",
    )

    app_logger = AppLogger(name="KafkaAdminViewer")
    consumer_service = KafkaConsumerService(
        app_logger=app_logger,
        _configuration=consumer_config,
        _model=KafkaMessageData,
    )

    try:
        await admin_service.connect()
        topic_info = await admin_service.get_topic_info(topic_name)

        if not topic_info:
            raise HTTPException(status_code=404, detail=f"Топик {topic_name} не найден")

        await consumer_service.connect()
        messages = await consumer_service.peek_messages(limit=min(limit, 500))

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка получения сообщений из топика {topic_name}: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка чтения топика: {str(e)}")

    return templates.TemplateResponse(
        "kafka_topic_details.html",
        {
            "request": request,
            "topic_name": topic_name,
            "topic_info": topic_info,
            "messages": messages,
            "user_auth": user,
            "active_nav": "kafka_topics",
            "limit": limit,
        },
    )
