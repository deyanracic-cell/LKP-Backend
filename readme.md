# FastAPI + MongoDB: Проект LKP

Личный кабинт поставщика

## Оглавление
- [FastAPI + MongoDB: Проект LKP](#fastapi--mongodb-проект-lkp)
  - [Оглавление](#оглавление)
  - [Описание проекта](#описание-проекта)
  - [Технический стек](#технический-стек)
  - [Структура проекта](#структура-проекта)
  - [Управление зависимостями с UV](#управление-зависимостями-с-uv)
    - [Что такое UV?](#что-такое-uv)
    - [Преимущества UV](#преимущества-uv)
    - [Структура зависимостей в pyproject.toml](#структура-зависимостей-в-pyprojecttoml)
  - [Установка и настройка](#установка-и-настройка)
    - [Установка MongoDB](#установка-mongodb)
    - [Настройка Python-окружения](#настройка-python-окружения)
    - [Установка зависимостей](#установка-зависимостей)
    - [Первоначальная настройка](#первоначальная-настройка)
  - [Процесс разработки](#процесс-разработки)
    - [Добавление новых зависимостей](#добавление-новых-зависимостей)
    - [Синхронизация зависимостей](#синхронизация-зависимостей)
    - [Создание lock-файлов](#создание-lock-файлов)
    - [Pre-commit хуки](#pre-commit-хуки)
  - [Docker и контейнеризация](#docker-и-контейнеризация)
    - [Оптимизированный Dockerfile](#оптимизированный-dockerfile)
    - [Сборка и запуск Docker-образа](#сборка-и-запуск-docker-образа)
    - [Запуск с Docker Compose](#запуск-с-docker-compose)
  - [Использование приложения](#использование-приложения)
    - [Запуск в режиме разработки](#запуск-в-режиме-разработки)
    - [Доступ к документации API](#доступ-к-документации-api)
    - [Административная панель](#административная-панель)
    - [Модель пользователя](#модель-пользователя)
  - [Миграции базы данных](#миграции-базы-данных)
    - [Создание миграций](#создание-миграций)
    - [Применение миграций](#применение-миграций)
    - [Отмена миграций](#отмена-миграций)
  - [Запуск тестов](#запуск-тестов)
  - [CI/CD процессы](#cicd-процессы)
    - [GitLab CI/CD пайплайн](#gitlab-cicd-пайплайн)
    - [Деплой на серверы](#деплой-на-серверы)
  - [Дополнительная информация](#дополнительная-информация)

## Описание проекта

Проект представляет собой API для системы личного кабинета, разработанный с использованием FastAPI и MongoDB. 
Архитектура проекта основана на:

- Управление зависимостями через UV и pyproject.toml
- Многоэтапную сборку Docker-образов для оптимизации производительности
- MongoDB для гибкого хранения данных
- FastAPI для высокопроизводительного API с автоматической документацией
- Celery для асинхронной обработки задач
- Redis в качестве брокера сообщений и кэша
- Kafka в качестве шины данных для связи с внутренними сервисами компании

## Технический стек

- **Python 3.10+** - современный язык программирования
- **FastAPI** - высокопроизводительный веб-фреймворк
- **MongoDB** - NoSQL база данных
- **Celery** - асинхронная очередь задач
- **Redis** - брокер сообщений и кэш
- **Kafka** - шина данных
- **Docker** - контейнеризация приложения
- **UV** - быстрый менеджер зависимостей Python, написанный на Rust

## Структура проекта

```
lkp_fa_2/
├── celery_mongo/           # Модуль для работы с Celery и MongoDB
│   ├── __init__.py
│   ├── celery_app.py       # Конфигурация Celery
│   └── tasks.py            # Определение асинхронных задач
├── core/                   # Основной код приложения
│   ├── admin_panel/        # Административная панель
│   │   ├── __init__.py
│   │   ├── routes.py       # Маршруты админки
│   │   └── templates/      # Шаблоны для админки
│   ├── api/                # API эндпоинты
│   │   ├── __init__.py
│   │   ├── deps.py         # Зависимости для API
│   │   ├── routes/         # Маршруты API
│   │   └── schemas/        # Pydantic-модели для валидации
│   ├── base/               # Базовые классы и функции
│   │   ├── __init__.py
│   │   └── models.py       # Базовые модели данных
│   ├── srv/                # Сервисные функции и утилиты
│   │   ├── __init__.py
│   │   ├── config.py       # Загрузка конфигурации
│   │   └── utils.py        # Вспомогательные функции
│   ├── app.py              # Основное приложение FastAPI
│   └── __init__.py
├── docs/                   # Медиа-файлы, загружаемые пользователями
├── documentation/          # Документация
├── media/                  # Медиа-файлы, загружаемые пользователями
├── migrations/             # Миграции базы данных
│   ├── __init__.py
│   └── 20231010120000.py   # Пример миграции
├── static/                 # Статические файлы (CSS, JS)
├── tests/                  # Тесты
│   ├── __init__.py
│   ├── conftest.py         # Конфигурация для тестов
│   ├── test_api/           # Тесты API
│   └── test_core/          # Тесты базовой функциональности
├── .gitlab-ci.yml          # Конфигурация GitLab CI/CD
├── Dockerfile              # Файл для сборки Docker-образа
├── docker-compose.yml      # Конфигурация Docker Compose
├── entrypoint-web.sh       # Скрипт запуска для контейнера
├── main.py                 # Точка входа в приложение
├── migrate_db.py           # Скрипт для запуска миграций
├── pyproject.toml          # Конфигурация проекта и зависимости
├── README.md               # Документация проекта
└── supervisord.conf        # Конфигурация для supervisor
```

## Управление зависимостями с UV

### Что такое UV?

UV - это быстрая замена инструментам pip/pip-tools, написанная на Rust. UV может устанавливать зависимости до 10-100 раз быстрее, чем pip, что ускоряет сборку Docker-образов и настройку окружения разработки.

### Преимущества UV

- Значительно более быстрая установка зависимостей (до 100 раз быстрее pip)
- Улучшенное кэширование пакетов для повторного использования
- Нативная поддержка современных инструментов (pyproject.toml)
- Полная совместимость с pip/requirements.txt
- Встроенная поддержка виртуальных окружений
- Генерация lock-файлов для гарантии воспроизводимости окружения

### Структура зависимостей в pyproject.toml

Проект использует современный формат pyproject.toml для управления зависимостями:

```toml
[project]
dependencies = [
    "fastapi==0.110.0",
    "pydantic==2.10.6",
    "uvicorn==0.29.0",
    # Другие основные зависимости
]

[project.optional-dependencies]
dev = [
    "pytest==8.0.2",
    "black==24.10.0",
    # Зависимости для разработки
]

prod = [
    "gunicorn==21.2.0",
    "confluent-kafka==2.8.2",
    # Дополнительные зависимости для продакшена
]
```

## Установка и настройка

### Установка MongoDB

Сначала обновим систему и установим MongoDB:

```bash
sudo dnf update
sudo dnf -y install mongodb-org
```

Проверяем установку MongoDB:

```bash
mongo -version
```

Добавляем MongoDB в автозагрузку и запускаем:

```bash
systemctl enable mongod
systemctl start mongod
```

### Настройка Python-окружения

Установка Python (если не установлен):

```bash
sudo apt install python3.10 -y
```

Создание виртуального окружения с помощью UV:

```bash
python3.10 -m venv venv
source .venv/bin/activate  # Linux/MacOS
.venv\Scripts\activate     # Windows
pip install uv
uv venv
```

Клонирование репозитория:

```bash
git clone -b develop <ссылка с гитлаба>
cd lkp_fa_2
```

### Установка зависимостей

Установка основных зависимостей:

```bash
uv pip install -e .
```

Установка зависимостей для разработки:

```bash
uv pip install -e ".[dev]"
```

Установка продакшн зависимостей:

```bash
uv pip install -e ".[prod]"
```

### Первоначальная настройка

Создание начальных записей в базе данных:

```bash
python db_create.py
```

Настройка приложения происходит в файле `core/srv/config.py`:
- Создать в MongoDB базу с наименованием 'fastapi', к примеру.
- Прописать адрес СУБД, название базы данных.

## Процесс разработки

### Добавление новых зависимостей

Для добавления новых зависимостей:

1. Вручную добавьте пакет в соответствующий раздел pyproject.toml
2. Затем выполните синхронизацию с помощью `uv pip sync`

Получение последней версии пакета:

```bash
uv pip compile <имя_пакета> -o temp.txt
cat temp.txt  # Показать версию пакета
rm temp.txt   # Удалить временный файл
```

### Синхронизация зависимостей

Если вы изменили pyproject.toml, синхронизируйте окружение:

```bash
uv pip sync
```

### Создание lock-файлов

Для создания lock-файлов из pyproject.toml:

```bash
# Основные зависимости
uv pip compile pyproject.toml -o requirements-lock.txt

# С dev-зависимостями
uv pip compile pyproject.toml --extra=dev -o requirements-dev-lock.txt

# С prod-зависимостями
uv pip compile pyproject.toml --extra=prod -o requirements-prod-lock.txt
```

### Pre-commit хуки

Для включения pre-commit хуков для проверки стилей (black, mypy, flake8, isort):

```bash
pre-commit install
```

## Docker и контейнеризация

### Оптимизированный Dockerfile

Проект использует единый Dockerfile с многоэтапной сборкой, который оптимизирован для быстрой и эффективной сборки образов:

```dockerfile
# Определение аргумента окружения (dev/prod)
ARG ENV_TYPE=prod

# Базовый этап
FROM python:3.10-slim AS base

# Установка минимальных зависимостей и UV
RUN apt-get update && apt-get install -y curl supervisor \
    && curl -LsSf https://astral.sh/uv/install.sh | sh \
    && apt-get purge -y curl && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*

ENV PATH="/root/.cargo/bin:$PATH"

WORKDIR /app

# Этап: установка зависимостей
FROM base AS builder

COPY pyproject.toml ./

# Установка зависимостей с кэшированием
ARG ENV_TYPE
RUN if [ "${ENV_TYPE}" = "dev" ]; then \
        uv pip install --system --no-cache -e ".[dev]" ; \
    elif [ "${ENV_TYPE}" = "prod" ]; then \
        uv pip install --system --no-cache -e ".[prod]" ; \
    else \
        uv pip install --system --no-cache -e . ; \
    fi

# Финальный этап
FROM base

# Создание необходимых директорий
RUN mkdir -p /var/log/supervisor \
    && mkdir -p /app/media \
    && mkdir -p /app/logs \
    && mkdir -p /app/docs

# Копирование supervisord конфигурации
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Копирование установленных пакетов
COPY --from=builder /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Копирование кода приложения
COPY ./ /app

# Делаем entrypoint исполняемым
RUN chmod +x /app/entrypoint-web.sh

EXPOSE 8080

CMD ["/app/entrypoint-web.sh"]
```

Этот подход обеспечивает:
- Минимальный размер финального образа за счет использования slim-образа
- Эффективное кэширование слоев Docker (зависимости отделены от кода)
- Использование UV для быстрой установки зависимостей 
- Изоляцию инструментов сборки от финального образа (повышение безопасности)
- Гибкую настройку разных сред (dev/prod) через аргументы сборки

### Сборка и запуск Docker-образа

```bash
# Сборка с основными зависимостями
docker build -t lkp_fa:latest .

# Сборка с dev-зависимостями
docker build --build-arg ENV_TYPE=dev -t lkp_fa:dev .

# Сборка с prod-зависимостями
docker build --build-arg ENV_TYPE=prod -t lkp_fa:prod .

# Запуск образа
docker run -p 8080:8080 lkp_fa:latest
```

### Запуск с Docker Compose

Для запуска всего стека приложения с MongoDB, Redis и другими сервисами:

```bash
# Создаем необходимые директории для хранения данных
mkdir -p logs docs data/mongo admin_banners

# Запуск всего стека
docker-compose up -d

# Запуск в режиме разработки
ENV_TYPE=dev docker-compose up -d

# Запуск с указанием определенного тега образа
TAG=v1.0.0 docker-compose up -d
```

Docker Compose включает следующие сервисы:
- **lkp_fa_docker** - основное FastAPI приложение
- **redis** - брокер сообщений и кэш
- **mongodb** - база данных
- **nginx** - обратный прокси-сервер

## Использование приложения

### Запуск в режиме разработки

Для запуска нужно активировать окружение и запустить приложение:

```bash
source .venv/bin/activate
python main.py
```

По умолчанию API будет доступно по адресу: http://localhost:8080

### Доступ к документации API

Автоматически сгенерированная документация доступна по адресам:
- Swagger UI: http://localhost:8080/docs
- ReDoc: http://localhost:8080/redoc

### Административная панель

Для начала войдите в админку и добавьте пользователю права на нужную группу эндпоинтов:

```
/admin
```

### Модель пользователя

```python
class User(Model):
    login: str
    disabled: Optional[bool] = None
    hashed_password: Optional[str] = None
    access_token: Optional[str] = None
    roles: Optional[List[ObjectId]]
```

## Миграции базы данных

Проект использует [mongodb-migrations](https://github.com/DoubleCiti/mongodb-migrations) для управления миграциями базы данных.

### Создание миграций

В каталоге **`./migrations`** создайте файлы миграций по образцу:

```python
# migrations/20160320180710.py
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        self.db.test_collection.insert_one({"new_column": "value"})

    def downgrade(self):
        self.db.test_collection.drop()
```

Создание пустой миграции для добавления данных:

```bash
mongodb-migrate-create --description commercial_terms_rules
```

### Применение миграций

Запуск с текущими настройками проекта:

```bash
python3 ./migrate_db.py
```

Типовой вариант запуска миграций:

```bash
mongodb-migrate --url mongodb://127.0.0.1:27017/fastapi
```

### Отмена миграций

```bash
mongodb-migrate --url mongodb://127.0.0.1:27017/fastapi --downgrade
```

или 

```bash
mongodb-migrate --url mongodb://127.0.0.1:27017/fastapi --downgrade --to_datetime 20250221101541
```

## Запуск тестов

```bash
python -m pytest core --cov=core --cov-report=term --cov-config=.coveragerc -v
```

## CI/CD процессы

### GitLab CI/CD пайплайн

Проект настроен на автоматическую сборку и тестирование при коммитах в GitLab. Основные этапы CI/CD:

1. Запуск тестов с установкой зависимостей через UV
2. Сборка образа Docker с использованием многоэтапной сборки и BuildKit для кэширования
3. Деплой на соответствующие серверы

### Деплой на серверы

Деплой осуществляется с помощью Ansible и GitLab CI/CD:

- Для ветки `develop` - деплой на тестовый сервер
- Для ветки `master` - деплой на продакшн-сервер

## Дополнительная информация

Для получения дополнительной информации обратитесь к документации в директории `docs/` или свяжитесь с командой разработки.
