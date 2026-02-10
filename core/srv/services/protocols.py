"""Протоколы для внешних HTTP сервисов."""

from typing import Any, Dict, List, Optional, Protocol, Union


class HttpClientProtocol(Protocol):
    """Протокол для HTTP клиентов."""

    async def get(self, url: str, headers: Dict[str, str] = None, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Выполнить GET запрос."""
        ...

    async def post(
        self,
        url: str,
        headers: Dict[str, str] = None,
        params: Dict[str, Any] = None,
        data: str = None,
        json: Union[Dict, List] = None,
    ) -> Dict[str, Any]:
        """Выполнить POST запрос."""
        ...

    async def put(
        self,
        url: str,
        headers: Dict[str, str] = None,
        params: Dict[str, Any] = None,
        data: str = None,
        json: Union[Dict, List] = None,
    ) -> Dict[str, Any]:
        """Выполнить PUT запрос."""
        ...

    async def delete(self, url: str, headers: Dict[str, str] = None, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Выполнить DELETE запрос."""
        ...

    async def patch(
        self,
        url: str,
        headers: Dict[str, str] = None,
        params: Dict[str, Any] = None,
        data: str = None,
        json: Union[Dict, List] = None,
    ) -> Dict[str, Any]:
        """Выполнить PATCH запрос."""
        ...


class Client1cProtocol(Protocol):
    """Протокол для 1C клиент сервиса."""

    async def get(self, url: str, method_result=None, params: Dict[str, Any] = None) -> Any:
        """Выполнить GET запрос к 1C сервису."""
        ...

    async def post(self, url: str, data: Union[Dict, List, str] = None, params: Dict[str, Any] = None) -> Any:
        """Выполнить POST запрос к 1C сервису."""
        ...

    async def put(self, url: str, data: Union[Dict, List, str] = None, params: Dict[str, Any] = None) -> Any:
        """Выполнить PUT запрос к 1C сервису."""
        ...

    async def delete(self, url: str, params: Dict[str, Any] = None) -> Any:
        """Выполнить DELETE запрос к 1C сервису."""
        ...

    async def patch(self, url: str, data: Union[Dict, List, str] = None, params: Dict[str, Any] = None) -> Any:
        """Выполнить PATCH запрос к 1C сервису."""
        ...

    # === ОБЩИЕ МЕТОДЫ ДЛЯ УСТРАНЕНИЯ ДУБЛИРОВАНИЯ ===

    async def get_cities(self) -> Any:
        """Получить список городов из 1C."""
        ...

    async def get_user_segments(self, user_id: str) -> Any:
        """Получить сегменты пользователя из 1C."""
        ...

    async def get_user_services(self, user_uuid: str) -> Any:
        """Получить сервисы пользователя из 1C."""
        ...

    async def get_user_suppliers(self, user_uuid: str) -> Any:
        """Получить поставщиков пользователя из 1C."""
        ...

    async def get_stores(self) -> Any:
        """Получить список магазинов из 1C."""
        ...

    async def get_segments(self) -> Any:
        """Получить список сегментов из 1C."""
        ...

    async def get_wares_groups(self) -> Any:
        """Получить список групп товаров из 1C."""
        ...

    async def get_available_stores(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить доступные магазины для поставщика."""
        ...

    async def get_available_segments(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить доступные сегменты для поставщика."""
        ...

    async def get_available_producers(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить доступных производителей для поставщика."""
        ...

    async def get_supplier_wares_groups(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить группы товаров для конкретного поставщика."""
        ...

    async def get_endpoint(self, endpoint: str, method_result=None, params: Dict[str, Any] = None) -> Any:
        """Универсальный GET для любых 1C эндпоинтов."""
        ...

    async def post_endpoint(
        self, endpoint: str, data: Union[Dict, List, str] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный POST для любых 1C эндпоинтов."""
        ...

    async def put_endpoint(
        self, endpoint: str, data: Union[Dict, List, str] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный PUT для любых 1C эндпоинтов."""
        ...

    async def delete_endpoint(self, endpoint: str, params: Dict[str, Any] = None) -> Any:
        """Универсальный DELETE для любых 1C эндпоинтов."""
        ...

    async def patch_endpoint(
        self, endpoint: str, data: Union[Dict, List, str] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный PATCH для любых 1C эндпоинтов."""
        ...


class CorPortalProtocol(Protocol):
    """Протокол для Корпоративного Портала."""

    async def register_partner(self, registration_data: Dict[str, Any], user_id: Optional[str] = None) -> Any:
        """Зарегистрировать партнера в корпоративном портале."""
        ...

    async def check_supplier_exists(self, inn: str = None, email: str = None, phone: str = None) -> Dict[str, bool]:
        """Проверить, существует ли поставщик в корпоративном портале."""
        ...

    async def get_wares_groups(self) -> List[Dict[str, Any]]:
        """Получить группы товаров из корпоративного портала."""
        ...

    async def save_form(self, form_data: Dict[str, Any], user_id: Optional[str] = None) -> Dict[str, Any]:
        """Сохранить данные формы поставщика в корпоративном портале."""
        ...

    async def get(self, url: str, result_type: Any, params: Dict[str, Any] = None) -> Any:
        """Выполнить GET запрос к корпоративному порталу."""
        ...

    async def check_form_status(self, email: str) -> Any:
        """Проверить статус формы поставщика в корпоративном портале."""
        ...

    async def get_password(self, email: str, company: int) -> Optional[str]:
        """Получить пароль пользователя из корпоративного портала."""
        ...

    async def delete_user(
        self,
        inn: str,
        name: str,
        fio: str,
        phone: str,
        email: str,
        user_id: Optional[str] = None,
    ) -> bool:
        """Удалить пользователя из корпоративного портала."""
        ...


class DaDataProtocol(Protocol):
    """Протокол для DaData сервиса."""

    async def suggest_party(self, inn: str, count: int = 10) -> Optional[List[Dict[str, Any]]]:
        """Получить компании по INN из DaData."""
        ...

    async def find_bank(self, bic: str = None, inn: str = None) -> Optional[List[Dict[str, Any]]]:
        """Найти информацию о банке по BIC или INN из DaData."""
        ...


class IdocProtocol(Protocol):
    """Протокол для Idoc 1C сервиса."""

    async def check_supplier_status(self, inn: str) -> Optional[bool]:
        """Проверить статус поставщика в Idoc 1C."""
        ...

    async def get_transport_cities(self) -> Optional[List[Dict[str, Any]]]:
        """Получить города доставки из Idoc 1C."""
        ...


class DiadocProtocol(Protocol):
    """Протокол для Diadoc электронного документооборота."""

    async def authenticate(self) -> str:
        """Аутентифицировать и получить токен доступа."""
        ...

    async def get_counteragents(self, box_id: str, query: str) -> List[Dict[str, Any]]:
        """Получить контрагентов по ID ящика и запросу."""
        ...

    async def get_my_counteragents(self, query: str) -> List[Dict[str, Any]]:
        """Получить моих контрагентов по запросу."""
        ...


class SmsProtocol(Protocol):
    """Протокол для SMS сервиса."""

    async def send_sms(self, phone: str, message: str) -> bool:
        """Отправить SMS сообщение на номер телефона."""
        ...

    async def get_sms_status(self, phone: str, code: str) -> Dict[str, Any]:
        """Получить статус доставки SMS."""
        ...
