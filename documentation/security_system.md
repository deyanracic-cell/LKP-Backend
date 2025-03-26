# Система прав доступа в LKP 

## Обзор

Система прав доступа в проекте реализует многоуровневую проверку доступа к эндпоинтам API. Она включает:
- Аутентификацию через JWT токены
- Проверку прав доступа к конкретным эндпоинтам
- Дополнительную проверку статуса пользователя (например, завершенность регистрации)

## Компоненты системы

### Модели данных

Все модели находятся в `core/api/apps/auth/models.py`:
- `User` - модель пользователя
- `Role` - роль с набором прав
- `Permission` - право на конкретный эндпоинт и метод
- `Service` - сервис с набором прав

### Основные сервисы

#### RequestVerificationService
Расположен в `core/srv/security/dependencies.py`

Основной сервис проверки запросов для методов API. Реализует следующие методы:

```python
class RequestVerificationService:
    @classmethod
    async def verify_token_auth(cls, request: Request):
        """Проверка доступа только по токену"""
        
    @classmethod
    async def verify_token_header(cls, request: Request):
        """Проверка доступа по токену + проверка прав на ресурс"""
        
    @classmethod
    async def verify_token_header_with_user_registration(cls, request: Request):
        """Проверка доступа по токену + права + завершенность регистрации"""
```

#### UserSecurityService
Расположен в `core/srv/services/security/services/user_security.py`

Сервис безопасности для работы с пользователями:

```python
class UserSecurityService:
    async def has_access(self, user: User, endpoint: str, method: str) -> bool:
        """Проверка прав пользователя на эндпоинт"""
        
    async def get_user_by_token(self, token: str) -> User:
        """Получение пользователя по токену"""
        
    def create_token_data_by_user(self, user: User) -> SecurityTokenData:
        """Создание токенов для пользователя"""
```

## Использование

### Защита маршрутов

Пример использования в роутерах (`core/api/apps/your_app/router.py`):

```python
from fastapi import APIRouter, Depends, Security
from core.srv.security.dependencies import RequestVerificationService
from core.srv.security.security import api_key_header

router = APIRouter(
    dependencies=[
        Security(api_key_header),
        Depends(RequestVerificationService.verify_token_header)
    ]
)
```

### Уровни проверки

1. **Базовая аутентификация** (`verify_token_auth`):
   - Проверка наличия токена
   - Валидация JWT токена
   - Проверка срока действия

2. **Проверка прав** (`verify_token_header`):
   - Все проверки базовой аутентификации
   - Проверка прав на эндпоинт и метод

3. **Расширенная проверка** (`verify_token_header_with_user_registration`):
   - Все предыдущие проверки
   - Проверка завершенности регистрации

### Коды ошибок

- `401 Unauthorized`:
  - Отсутствует токен
  - Невалидный токен
  - Истек срок действия токена
  
- `403 Forbidden`:
  - Нет прав на операцию
  - Незавершенная регистрация (где требуется)

## Примеры

### Защита эндпоинта
Пример в файле роутера (`core/api/apps/reports/router.py`):

```python
from fastapi import APIRouter, Depends, Security, Path
from dependency_injector.wiring import inject
from core.srv.security.dependencies import RequestVerificationService
from core.srv.security.security import api_key_header
from core.api.apps.reports.models import TradeTurnoverData, ErrorResponseData
from core.api.apps.reports.containers import ReportContainer
from core.api.apps.reports.services import ReportService

router = APIRouter(
    dependencies=[
        Security(api_key_header),
        Depends(RequestVerificationService.verify_token_header)
    ]
)

@router.get(
    "/trade_turnover/{supplier_id}/{date_start}/{date_end}",
    responses={
        200: {"model": TradeTurnoverData, "description": "Успешное получение отчета"},
        400: {"model": ErrorResponseData, "description": "Ошибка в параметрах запроса"},
        404: {"model": ErrorResponseData, "description": "Данные не найдены"},
        500: {"model": ErrorResponseData, "description": "Ошибка сервера 1С"}
    },
    dependencies=[Depends(RequestVerificationService.verify_token_header)],
    summary="Получение отчета о товарообороте из 1С",
    description="Получает отчет о товарообороте из 1С за указанный период по конкретному поставщику"
)
@inject
async def api_get_trade_turnover_report(
    supplier_id: str = Path(..., description="Код поставщика"),
    date_start: str = Path(..., description="Дата начала в формате YYYY-MM-DD"),
    date_end: str = Path(..., description="Дата окончания в формате YYYY-MM-DD"),
    service: ReportService = Depends(Provide[ReportContainer.report_service]),
):
    # Логика эндпоинта
```

### Проверка прав в коде
Пример использования в сервисах (`core/srv/services/your_service.py`):

```python
user = await user_security_service.get_user_by_token(token)
if await user_security_service.has_access(user, "/api/v1/reports", "GET"):
    # Выполнение операции
else:
    raise HTTPException(status_code=403, detail="Нет прав на операцию")
```

## Безопасность

- Используется JWT для токенов доступа
- Проверка прав на уровне эндпоинтов
- Гранулярный контроль доступа через роли и разрешения
- Защита от несанкционированного доступа через проверку токенов
- Логирование операций безопасности

## Расширение системы

### Добавление нового разрешения

1. Создать запись в коллекции `Permission` (пример для скрипта в `scripts/setup_permissions.py`):
```python
from core.api.apps.auth.models import Permission

permission = Permission(
    method="GET",
    endpoint="/api/v1/reports/trade_turnover",
    description="Получение отчета о товарообороте"
)
await engine.save(permission)
```

2. Добавить разрешение к роли:
```python
from core.api.apps.auth.models import Role

role = await engine.find_one(Role, Role.name == "manager")
role.permissions.append(permission.id)
await engine.save(role)
```

### Создание новой роли

```python
from core.api.apps.auth.models import Role

role = Role(
    name="reports_viewer",
    description="Просмотр отчетов",
    permissions=[permission.id for permission in report_permissions]
)
await engine.save(role)
``` 