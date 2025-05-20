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
supervisord -c /etc/supervisor/conf.d/supervisord.conf

exec "$@"