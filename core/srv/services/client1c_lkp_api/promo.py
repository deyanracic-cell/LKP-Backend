"""Promo-специфичный сервис для работы с 1C API (раздел promo/ и cells/)."""

from typing import Any, Dict, Optional

from core.srv.services.client_1c.services.client_1c import Client1cService, MethodResult
from core.srv.services.client1c_lkp_api.core import CitiesApiClient


class Client1cPromoService(Client1cService):
    """Специализированный сервис для работы с promo эндпоинтами 1C API.

    Инкапсулирует префиксы "promo/" и "cells/" и предоставляет методы для работы
    с предложениями на промо, промосоглашениями и доступными ячейками.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._promo_prefix = "promo/"
        self._cells_prefix = "cells/"

        # Композиция API-клиентов для общих сущностей
        self._cities = CitiesApiClient(*args, **kwargs)

    def _build_promo_url(self, endpoint: str) -> str:
        """Построить URL с префиксом promo/."""
        if endpoint.startswith(self._promo_prefix):
            return endpoint
        return f"{self._promo_prefix}{endpoint}"

    def _build_cells_url(self, endpoint: str) -> str:
        """Построить URL с префиксом cells/."""
        if endpoint.startswith(self._cells_prefix):
            return endpoint
        return f"{self._cells_prefix}{endpoint}"

    async def get_cells_available(
        self, supplier_id: str, date_to: str, params: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Получить настройки промо и доступные ячейки за период."""
        return await self.get(
            self._build_cells_url(f"available/{supplier_id}/{date_to}/"), MethodResult.Data, params
        )

    async def get_proposal_status(self, proposal_id: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Получить статус заявки на промо."""
        return await self.get(
            self._build_promo_url(f"proposal/status/{proposal_id}/"), MethodResult.Data, params
        )

    async def get_agreement(self, proposal_id: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Получить документ промосоглашения."""
        return await self.get(self._build_promo_url(f"agreement/{proposal_id}/"), MethodResult.Data, params)

    async def send_for_approval(self, user_id: str, data: Dict[str, Any]) -> Any:
        """Отправить предложение на согласование."""
        return await self.post(self._build_promo_url(f"proposal/sendForApproval/{user_id}"), data)

    async def create_proposal(self, user_id: str, data: Dict[str, Any]) -> Any:
        """Создать предложение на промо."""
        return await self.post(self._build_promo_url(f"proposal/creating/{user_id}"), data)

    async def edit_proposal(self, user_id: str, data: Dict[str, Any]) -> Any:
        """Редактировать предложение на промо."""
        return await self.post(self._build_promo_url(f"proposal/editing/{user_id}"), data)
