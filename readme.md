# FastAPI + Mongo base project

API для системы лояльности

## Зависимости
- Python, не ниже 3.6 версии.
- Mongo DB, или другая СУБД.

## Установка
Сначала обновим систему
```bash
sudo dnf update
```

Далее установим Mongo
```bash
sudo dnf -y install mongodb-org
```
Проверяем установился ли монго
```bash
mongo -version
```
Добавим в автозагрузку и запустим
```bash
systemctl enable mongod
systemctl start mongod
```
Установим питон, если его нет.
```bash
dnf install python3 -y
```

Создаем окружение
```bash
 python3 -m venv lkp_fa
```
```bash
source env/bin/activate
```

Склонируем 
```bash
git clone -b develop <ссылка с гитлаба>
```

- Установим все зависимости для приложения

```bash
pip install -r requirements.txt
```

Создадим первые записи в БД
```bash
python db_create.py
```
## Настройка
Настройка приложения происходит в файле core/srv/config.py
- Создать в монго базу с наименованием 'fastapi', к примеру.
- Прописать адрес СУБД, название базы данных.
## Использование
Для запуска нужно активировать окружение
```bash
source env/bin/activate
```
И запустим приложение 
```bash
python main.py
```

Для начала зайдем в админку и добавим пользователю права на 
нужную группу эндпоинтов

/admin


Модель пользователя
```python
class User(Model):
    login: str
    disabled: Optional[bool] = None
    hashed_password: Optional[str] = None
    access_token: Optional[str] = None
    roles: Optional[List[ObjectId]]
```
dfg

**Для разработки**

- Необходимо установить дополнительные зависимости
```commandline
pip install -r requirements-dev.txt
```

- И включить pre-commit хуки для проверки стилей (black, mypy, flake8, isort)
```commandline
pre-commit install
```


## Миграции

(https://github.com/DoubleCiti/mongodb-migrations)

### 1. В каталоге **`./migrations`** создать файлы миграций по образцу: 

- 1-ая миграция:

    ```python
    #migrations/20160320180710.py
    from mongodb_migrations.base import BaseMigration
    
    
    class Migration(BaseMigration):
        def upgrade(self):
            self.db.test_collection.insert_one({"new_column": "value"})
    
        def downgrade(self):
            self.db.test_collection.drop()
    ```

- следующие миграции:

    ```python
    #migrations/20171017000000_mytest.py
    from mongodb_migrations.base import BaseMigration

    
    class Migration(BaseMigration):
        def upgrade(self):
            for item in self.db.test_collection.find():
                self.db.test_collection.insert_one({"new_column1": "fake_value"})
    
        def downgrade(self):
            self.db.test_collection.update_many({}, {"$unset": {"new_column1": ""}})
    ```

### 2. Применение миграций

```bash
mongodb-migrate --url mongodb://127.0.0.1:27017/fastapi
```

### 3. Отмена миграций

```bash
mongodb-migrate --url mongodb://127.0.0.1:27017/fastapi --downgrade
```
