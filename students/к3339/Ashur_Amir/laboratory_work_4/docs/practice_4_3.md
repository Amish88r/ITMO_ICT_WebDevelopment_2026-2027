# Практическая работа №4.3 — Настройка CORS в Django REST Framework

## Цель работы

Изучить механизм **Cross-Origin Resource Sharing (CORS)**, причину блокировки браузером кросс-доменных запросов (Same-Origin Policy и preflight-запросы `OPTIONS`) и настроить серверную часть из ЛР №3 для работы с фронтендом Vue.js (`http://localhost:5173`).

## Выполненная настройка серверной части

1. В `laboratory_work_3/requirements.txt` добавлен пакет:

```text
django-cors-headers>=4.4
```

2. В `laboratory_work_3/labor_exchange/labor_exchange/settings.py` (а также в `practice_3_2/warriors_project/settings.py`):

- в `INSTALLED_APPS` подключено приложение `"corsheaders"`;
- в самый верх списка `MIDDLEWARE` (перед `SecurityMiddleware` и `CommonMiddleware`) добавлен `"corsheaders.middleware.CorsMiddleware"`;
- разрешены кросс-доменные запросы с клиентского приложения:

```python
CORS_ALLOW_ALL_ORIGINS = True
```

Благодаря этому preflight-запросы `OPTIONS` с заголовками `Content-Type: application/json` и `Authorization: Token ...` успешно получают заголовки `Access-Control-Allow-Origin`, `Access-Control-Allow-Methods` и `Access-Control-Allow-Headers`.
