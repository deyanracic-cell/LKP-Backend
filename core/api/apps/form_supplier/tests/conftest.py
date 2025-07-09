"""Конфигурация pytest и фикстуры для тестов form_supplier."""

from unittest.mock import AsyncMock, Mock

import pytest
from odmantic import ObjectId

from core.api.apps.auth.models import User
from core.api.apps.form_supplier.models import (
    CommercialOfferFile,
    CommercialTermsRule,
    FormSupplier,
    FormSupplierStatuses,
    ProviderEDO,
    StandardFormContract,
)


@pytest.fixture
def sample_user() -> User:
    """Создание примера пользователя для тестирования."""
    return User(login="test_user", email="test@test.com")


@pytest.fixture
def sample_form_supplier() -> FormSupplier:
    """Создание примера FormSupplier для тестирования."""
    return FormSupplier(
        id=ObjectId(),
        user_login="test_user",
        status=FormSupplierStatuses.ACTIVE.value,
        first_step=Mock(),
    )


@pytest.fixture
def sample_commercial_offer_file() -> CommercialOfferFile:
    """Создание примера CommercialOfferFile для тестирования."""
    return CommercialOfferFile(
        code="commercial_offer",
        title="Коммерческое предложение",
        required=True,
    )


@pytest.fixture
def sample_standard_form_contract() -> StandardFormContract:
    """Создание примера StandardFormContract для тестирования."""
    return StandardFormContract(
        title="Типовой договор поставки",
        segments=["food", "non_food"],
        link="http://example.com/contract.pdf",
    )


@pytest.fixture
def sample_provider_edo() -> ProviderEDO:
    """Создание примера ProviderEDO для тестирования."""
    return ProviderEDO(
        name="Контур.Диадок",
        code="Контур.Диадок",
    )


@pytest.fixture
def sample_commercial_terms_rule() -> CommercialTermsRule:
    """Создание примера CommercialTermsRule для тестирования."""
    return CommercialTermsRule(
        name="deferment_of_payment",
        title="Отсрочка платежа",
        min=0,
        max=30,
        initial_value=7.0,
        typical_condition_min=7.0,
        typical_condition_max=14.0,
    )


@pytest.fixture
def mock_engine():
    """Мок ODM движка."""
    engine = AsyncMock()
    engine.find = AsyncMock()
    engine.find_one = AsyncMock()
    engine.save = AsyncMock()
    engine.save_all = AsyncMock()
    engine.delete = AsyncMock()
    return engine


@pytest.fixture
def mock_dadata():
    """Мок клиента Dadata."""
    dadata = Mock()
    dadata.suggest = Mock()
    return dadata


@pytest.fixture
def mock_diadoc():
    """Мок клиента Diadoc."""
    diadoc = Mock()
    diadoc.get_my_counteragents = Mock()
    return diadoc


@pytest.fixture
def mock_idoc1c():
    """Мок клиента Idoc1C."""
    idoc = Mock()
    idoc.get_transport_cities = Mock()
    return idoc
