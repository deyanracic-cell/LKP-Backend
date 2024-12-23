from typing import Optional

from fastapi import APIRouter, Depends, Query, Path, Body
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.api.apps.notifications.containers import NotificationsContainer
from core.api.apps.notifications.exceptions import NotificationException
from core.api.apps.notifications.schemas.responses import NotificationListResponseData
from core.api.apps.notifications.schemas.body import NotificationUpdateBody
from core.api.apps.notifications.service_v1 import NotificationsService
from dependency_injector.wiring import inject, Provide
from core.api.apps.auth.models import User
from core.srv.dependencies import get_user


v1_0 = APIRouter()


@v1_0.get("/notifications",
          responses={
              200: {"model": NotificationListResponseData, "description": "Success show list of notifications"},
              400: {"model": ErrorResponseData, "description": "Notifications error"}
          }
)
@inject
async def api_get_notifications(
        user: User = Depends(get_user),
        page_num: Optional[int] = Query(1, description="Номер страницы"),
        page_size: Optional[int] = Query(20, description="Размер страницы"),
        is_read: Optional[bool] = Query(False, description="Отобразить прочитанные"),
        service: NotificationsService = Depends(Provide[NotificationsContainer.notifications_service])
):
    """
    Получение списка уведомлений пользователя
    """
    try:
        data = await service.get_notifications(user=user, page_num=page_num, page_size=page_size, is_read=is_read)
    except NotificationException as e:
        return ErrorResponseData(messages=e.args)

    return NotificationListResponseData(data=data)


@v1_0.post("/notifications/set_read",
          responses={
              200: {"model": SuccessResponseData, "description": "Successfully updated"},
              400: {"model": ErrorResponseData, "description": "Notifications error"}
          }
)
@inject
async def api_set_read_all_notifications(
        user: User = Depends(get_user),
        service: NotificationsService = Depends(Provide[NotificationsContainer.notifications_service])
):
    """
    Отмечает все уведомления прочитанными
    """
    try:
        await service.set_all_read(user=user)
    except NotificationException as e:
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()



@v1_0.patch("/notifications/{id}",
          responses={
              200: {"model": SuccessResponseData, "description": "Successfully updated"},
              400: {"model": ErrorResponseData, "description": "Notifications error"}
          }
)
@inject
async def api_set_read_all_notifications(
        user: User = Depends(get_user),
        id: str = Path(..., description="ID уведомления"),
        body: NotificationUpdateBody = Body(...),
        service: NotificationsService = Depends(Provide[NotificationsContainer.notifications_service])
):
    """
     Обновляет признак прочитано
    """
    try:
        await service.set_notification(user, id, body)
    except NotificationException as e:
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()
