# Лабораторная работа №3 — Реализация серверной части приложения (Вариант 11 «Биржа труда»)

**Цель работы:** овладеть практическими навыками реализации REST API средствами Django, Django REST Framework (DRF), Djoser и СУБД PostgreSQL, а также подготовить документацию средствами MkDocs.

## Стек технологий

- **Python 3.11+**, **Django 5**
- **Django REST Framework (DRF)** — сериализация, CRUD, вложенные представления, аналитика
- **Djoser + TokenAuthentication** — регистрация, вход/выход по токенам, просмотр текущего пользователя
- **PostgreSQL** (через `psycopg2-binary`, с готовым `docker-compose.yml`)
- **MkDocs + Material** — документация проекта

## Структура проекта

```text
laboratory_work_3/
├── labor_exchange/        # Основной проект ЛР3 (Вариант 11 — Биржа труда)
│   ├── labor_exchange/    # settings.py, urls.py, wsgi.py
│   └── exchange/          # models.py, serializers.py, views.py, urls.py, tests.py, seed_data
├── practice_3_1/          # Практическая работа 3.1 (Автовладельцы, ORM-запросы)
├── practice_3_2/          # Практическая работа 3.2 (Warriors DRF API)
├── docs/                  # Исходники документации MkDocs
├── mkdocs.yml             # Конфигурация MkDocs
├── docker-compose.yml     # Контейнер PostgreSQL 16
├── requirements.txt       # Зависимости Python
└── .gitignore
```

## Быстрый запуск ЛР3

### 1. Установка зависимостей

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Запуск PostgreSQL

Через Docker Compose:

```bash
docker compose up -d
```

Или укажите свои параметры подключения через переменные окружения: `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`.

> Для локального теста без поднятого PostgreSQL можно добавить `USE_SQLITE=1` перед командой `python manage.py ...`.

### 3. Миграции, загрузка демо-данных и запуск сервера

```bash
cd labor_exchange
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

Команда `seed_data` создаёт тестового сотрудника (`staff_demo` / `StaffPassword123!`), профессии, соискателей, резюме, работодателей, вакансии, пособия и курсы переподготовки.

### 4. Запуск тестов и документации

```bash
# Тесты ЛР3
USE_SQLITE=1 python labor_exchange/manage.py test exchange

# Тесты практики 3.2
python practice_3_2/manage.py test warriors_app

# Скрипт практики 3.1
python practice_3_1/queries.py

# Локальный просмотр документации MkDocs
mkdocs serve
```
