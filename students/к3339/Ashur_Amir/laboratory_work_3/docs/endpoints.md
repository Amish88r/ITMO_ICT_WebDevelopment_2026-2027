# Эндпоинты REST API и авторизация Djoser

Все эндпоинты `/api/...` требуют авторизации по токену (`Authorization: Token <auth_token>`).

## 1. Авторизация и регистрация (Djoser)

| Метод | URL | Описание |
|---|---|---|
| `POST` | `/auth/users/` | Регистрация нового сотрудника биржи труда |
| `POST` | `/auth/token/login/` | Получение токена авторизации (`username`, `password`) |
| `POST` | `/auth/token/logout/` | Выход и удаление текущего токена |
| `GET` | `/auth/users/me/` | Информация о текущем авторизованном пользователе |

### Пример получения токена

```http
POST /auth/token/login/
Content-Type: application/json

{
  "username": "staff_demo",
  "password": "StaffPassword123!"
}
```

Ответ:

```json
{
  "auth_token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"
}
```

## 2. CRUD-эндпоинты основных сущностей

Для каждой сущности поддерживаются стандартные операции `GET` (список и по `id`), `POST`, `PUT`, `PATCH`, `DELETE`:

| Ресурс | Базовый URL |
|---|---|
| Профессии | `/api/professions/` |
| Соискатели | `/api/seekers/` |
| Профессии соискателей (M:N) | `/api/seeker-professions/` |
| Резюме (1:1) | `/api/resumes/` |
| Работодатели | `/api/employers/` |
| Вакансии | `/api/vacancies/` |
| Требуемые профессии вакансий (M:N) | `/api/vacancy-professions/` |
| Пособия по безработице | `/api/benefits/` |
| Курсы переподготовки | `/api/courses/` |
| Записи на курсы (M:N) | `/api/course-enrollments/` |

## 3. Вложенные GET-запросы (1:N и M:N)

| Связь | Метод и URL | Что возвращает |
|---|---|---|
| 1:N | `GET /api/employers/<id>/` | Работодатель + вложенный список `open_vacancies` и их количество |
| 1:N | `GET /api/employers/<id>/open-vacancies/` | Открытые вакансии выбранного предприятия |
| 1:N | `GET /api/seekers/<id>/benefits/` | Список пособий конкретного соискателя |
| M:N | `GET /api/vacancies/<id>/` | Вакансия + вложенный список требуемых профессий `professions` |
| M:N + 1:N + 1:1 | `GET /api/seekers/<id>/` | Соискатель + `resume`, `benefits`, `seeker_professions`, `course_enrollments` |
| M:N | `GET /api/seekers/<id>/professions/` | Профессии соискателя с разрядом и стажем |
| M:N | `GET /api/seekers/<id>/courses/` | Курсы переподготовки соискателя со статусом и присвоенным разрядом |

## 4. Бизнес-операции

### Закрытие вакансии

```http
POST /api/vacancies/<id>/close/
Authorization: Token <auth_token>
Content-Type: application/json

{
  "hired_seeker": 2,
  "closed_at": "2026-12-20"
}
```

Переводит `is_open` в `false`, проставляет `hired_seeker` и `closed_at` (по умолчанию текущая дата). Повторное закрытие уже закрытой вакансии возвращает `400 Bad Request`.

### Подбор подходящих вакансий для соискателя

```http
GET /api/seekers/<id>/matching-vacancies/
Authorization: Token <auth_token>
```

Возвращает открытые вакансии, соответствующие профессии соискателя, уровню его образования, стажу и (при необходимости) разряду.
