import pytest
from motor.motor_asyncio import AsyncIOMotorClient
from odmantic import AIOEngine

from core.creating_suppliers.suppliers_handlers import UserSuppliersDBHandler
from core.srv.config import MONGODB_URL, MONGODB_IP, MONGODB_PORT, DB_NAME
from celery_mongo.tasks import user_creation_task


@pytest.fixture(scope='session')
def celery_config():
    return {
        'broker_url': 'redis://localhost:6379/0',
        'result_backend': MONGODB_URL
    }


@pytest.fixture()
def engine():
    client_db = AsyncIOMotorClient(MONGODB_IP, MONGODB_PORT)
    engine = AIOEngine(motor_client=client_db, database=DB_NAME)
    return engine


# def test_get_products_task(celery_config):
#     assert user_creation_task.delay().get() is True

@pytest.mark.asyncio
async def test_get_and_save_user(engine):
    user_suppliers_db_handler = UserSuppliersDBHandler()
    await user_suppliers_db_handler.create_or_update_user()
