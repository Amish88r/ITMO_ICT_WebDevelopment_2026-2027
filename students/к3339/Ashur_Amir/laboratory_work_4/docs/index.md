# Лабораторная работа №4 — Реализация клиентской части средствами Vue.js (Вариант 11 «Биржа труда»)

**Студент:** Ашур Амир Куссаевич  
**Группа:** К3339  
**Вариант:** 11 — «Биржа труда»

**Цель работы:** овладеть практическими навыками разработки одностраничного клиентского приложения (SPA) средствами **Vue 3**, **Vuetify 3**, **Vue Router** и **Axios**, настроить **CORS** на серверной части (Django REST Framework + Djoser) и подготовить документацию в **MkDocs**.

## Стек технологий

- **Vue 3** (`<script setup>`, Composition API)
- **Vuetify 3** + `@mdi/font` — библиотека UI-компонентов Material Design
- **Vue Router 4** — клиентская маршрутизация и навигационные гарды (`beforeEach`)
- **Axios** — HTTP-клиент с перехватчиками токенов авторизации Djoser (`Authorization: Token <token>`)
- **Vite 6** — сборщик и сервер разработки
- **django-cors-headers** — поддержка Cross-Origin Resource Sharing на серверной части ЛР №3
- **MkDocs + Material** — документация клиентских интерфейсов

## Структура проекта

```text
laboratory_work_4/
├── frontend/                   # Клиентское SPA-приложение (Вариант 11 — Биржа труда)
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── main.js
│       ├── App.vue             # Каркас приложения (v-app-bar + v-navigation-drawer)
│       ├── api/client.js       # Axios-инстанс, подстановка Token и обработка ошибок DRF
│       ├── plugins/vuetify.js  # Конфигурация темы Vuetify 3
│       ├── router/index.js     # Маршруты и защита приватных страниц
│       └── views/              # Представления всех разделов системы
│           ├── LoginView.vue
│           ├── RegisterView.vue
│           ├── ProfileView.vue
│           ├── VacanciesView.vue
│           ├── SeekersView.vue
│           ├── EmployersView.vue
│           ├── ProfessionsView.vue
│           ├── BenefitsView.vue
│           ├── CoursesView.vue
│           └── AnalyticsView.vue
├── practice_4_2/               # Практическая работа 4.2 (компоненты Hello и портал воинов)
├── docs/                       # Исходники документации MkDocs
├── mkdocs.yml                  # Конфигурация MkDocs
└── .gitignore
```

## Быстрый запуск

### 1. Запуск серверной части (из `laboratory_work_3`)

```bash
cd ../laboratory_work_3
pip install -r requirements.txt
cd labor_exchange
USE_SQLITE=1 python manage.py migrate
USE_SQLITE=1 python manage.py seed_data
USE_SQLITE=1 python manage.py runserver
```

> Команда `seed_data` создаёт демо-пользователя **`staff_demo`** с паролем **`StaffPassword123!`** и наполняет базу профессиями, соискателями, резюме, предприятиями, вакансиями, пособиями и курсами.

### 2. Запуск клиентской части Vue 3 + Vuetify 3

```bash
cd frontend
npm install
npm run dev
```

Приложение откроется по адресу `http://localhost:5173` и будет обращаться к API `http://127.0.0.1:8000` (можно переопределить через переменную окружения `VITE_API_URL`).

### 3. Сборка для продакшена и документация MkDocs

```bash
# Проверка production-сборки фронтенда
cd frontend && npm run build

# Запуск локального сайта документации MkDocs
cd .. && mkdocs serve
```
