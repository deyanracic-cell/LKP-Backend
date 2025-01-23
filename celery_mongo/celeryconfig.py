from core.srv.config import MONGODB_IP

result_backend = f'mongodb://{MONGODB_IP}:27017/'

MONGODB_BACKEND_SETTINGS = {
    'database': 'celery',
    'taskmeta_collection': 'celery_tasks',
}
