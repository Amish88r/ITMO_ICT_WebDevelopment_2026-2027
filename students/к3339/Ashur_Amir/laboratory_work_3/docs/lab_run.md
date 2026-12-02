# Запуск проекта

## 1. Зависимости

```bash
python -m venv venv
venv\Scripts\activate            # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
```

## 2. База данных PostgreSQL

Создайте базу (через pgAdmin или psql):

```sql
CREATE DATABASE labor_exchange;
```

Параметры подключения берутся из переменных окружения. Значения по умолчанию:
`DB_NAME=labor_exchange`, `DB_USER=postgres`, `DB_PASSWORD=postgres`, `DB_HOST=localhost`, `DB_PORT=5432`.

Для быстрой проверки без PostgreSQL можно задать `DB_ENGINE=sqlite`:

```bash
# macOS / Linux
DB_ENGINE=sqlite python manage.py test exchange

# Windows PowerShell
$env:DB_ENGINE="sqlite"; python manage.py test exchange
```

## 3. Миграции, тестовые данные, запуск

```bash
cd labor_exchange
python manage.py migrate
python manage.py seed_data        # тестовые данные + суперпользователь admin / admin
python manage.py runserver
```

- API: <http://127.0.0.1:8000/api/> (browsable API DRF, вход — <http://127.0.0.1:8000/api-auth/login/>)
- админка: <http://127.0.0.1:8000/admin/>

## 4. Получение токена

```bash
curl -X POST http://127.0.0.1:8000/auth/users/ -H "Content-Type: application/json" \
     -d '{"username": "inspector", "password": "Birzha-2026!"}'
curl -X POST http://127.0.0.1:8000/auth/token/login/ -H "Content-Type: application/json" \
     -d '{"username": "inspector", "password": "Birzha-2026!"}'
curl http://127.0.0.1:8000/api/reports/open-vacancies/ -H "Authorization: Token <токен>"
```

## 5. Тесты

```bash
python manage.py test exchange
```

## 6. Практические работы

```bash
cd practice/practice_3_1
python manage.py migrate
python task1_create.py
python task2_3_queries.py

cd ../warriors_project
python manage.py migrate
python manage.py runserver        # эндпоинты под /war/
```

## 7. Документация

```bash
mkdocs serve -a 127.0.0.1:8001   # http://127.0.0.1:8001
mkdocs build --strict            # проверка сборки без ошибок и предупреждений
```
