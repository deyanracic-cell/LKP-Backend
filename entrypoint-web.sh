#!/bin/sh

# применение миграций
python3 ./migrate_db.py

# запуск web-сервиса
supervisord -c /etc/supervisor/conf.d/supervisord.conf

exec "$@"