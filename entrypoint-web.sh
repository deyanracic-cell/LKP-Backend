#!/bin/sh
# Точка запуска приложения ЛКП

# применение миграций
if python3 ./migrate_db.py; then
    echo "Миграции применены успешно"
else
    echo "Ошибка применения миграций"
    exit 1
fi

# запуск web-сервиса
gunicorn core.app:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind  0.0.0.0:8080

exec "$@"