# Авторизация (Djoser) и маршрутизация (Vue Router)

## 1. HTTP-клиент Axios и работа с токеном

В модуле `frontend/src/api/client.js` настроен единый экземпляр `axios` с базовым адресом сервера Django (`http://127.0.0.1:8000`):

- **Request Interceptor** автоматически считывает токен из `localStorage.getItem('auth_token')` и добавляет заголовок `Authorization: Token <ключ>` ко всем запросам.
- **Response Interceptor** отслеживает ответ `401 Unauthorized`: если токен истёк или был отозван, локальное хранилище очищается и пользователь перенаправляется на `/login`.
- Функция `extractErrorMessage(err)` преобразует ошибки валидации Django REST Framework (`detail`, `non_field_errors` и словари ошибок полей) в понятные сообщения внутри `v-alert`.

## 2. Защита маршрутов во Vue Router

В `frontend/src/router/index.js` настроены мета-признаки маршрутов:

- `meta: { guest: true }` — страницы `/login` и `/register` (авторизованный сотрудник автоматически перенаправляется на `/vacancies`);
- `meta: { requiresAuth: true }` — все рабочие разделы АИС биржи труда (неавторизованный пользователь перенаправляется на `/login`).

## 3. Интерфейсы учётной записи

| Экран | Маршрут | Эндпоинт Djoser | Описание |
|---|---|---|---|
| **Вход** (`LoginView.vue`) | `/login` | `POST /auth/token/login/` | Аутентификация по `username` и `password`, сохранение `auth_token` в `localStorage`. |
| **Регистрация** (`RegisterView.vue`) | `/register` | `POST /auth/users/` | Создание новой учётной записи сотрудника (`username`, `email`, `password`). |
| **Профиль** (`ProfileView.vue`) | `/profile` | `GET /auth/users/me/`, `PATCH /auth/users/me/`, `POST /auth/users/set_password/` | Просмотр и изменение логина/email текущего пользователя, а также смена пароля (`current_password` → `new_password`). |
| **Выход** (`App.vue`) | Кнопка в шапке | `POST /auth/token/logout/` | Отзыв токена на сервере и очистка `localStorage`. |
