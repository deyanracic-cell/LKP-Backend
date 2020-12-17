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
Перед установкой нужно создать файл 
```bash
sudo nano /etc/yum.repos.d/mongodb-org.repo
```
со следующим содержимым
```bash
[mongodb-org]
name=MongoDB Repository
baseurl=https://repo.mongodb.org/yum/redhat/$releasever/mongodb-org/4.4/x86_64/
gpgcheck=1
enabled=1
gpgkey=https://www.mongodb.org/static/pgp/server-4.4.asc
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
- Установим все зависимости для приложения

```bash
pip install -r requirements.txt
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
Модель пользователя
```python
class User(Model):
    login: str
    disabled: Optional[bool] = None
    hashed_password: Optional[str] = None
    access_token: Optional[str] = None
    roles: Optional[List[ObjectId]]
```
fdgdfgdfgdfgdf