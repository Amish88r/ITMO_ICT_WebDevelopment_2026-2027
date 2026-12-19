# Аналитические запросы и отчёты (Вариант 11)

Все 6 аналитических запросов из спецификации варианта 11 реализованы в `exchange/views.py` и доступны авторизованным пользователям по префиксу `/api/analytics/`.

## 1. Профессии соискателей, которых нет в вакансиях

- **URL:** `GET /api/analytics/unmatched-professions/`
- **Логика ORM:** `Profession.objects.filter(seeker_professions__isnull=False).exclude(vacancy_professions__isnull=False).distinct()`
- **Пример ответа:**

```json
{
  "count": 1,
  "professions": [
    {"id": 5, "title": "Архивариус"}
  ]
}
```

## 2. Все возможные варианты открытых вакансий для соискателей

- **URL:** `GET /api/analytics/vacancy-matches/`
- **Логика:** для каждого соискателя выполняется подбор открытых вакансий по пересечению профессий, уровню образования (`seeker.education >= required_education`), стажу (`experience_years >= required_experience`) и разряду (`rank >= required_rank`, если разряд задан).
- **Пример ответа:**

```json
{
  "total_matches": 3,
  "results": [
    {
      "seeker_id": 1,
      "seeker_name": "Иванов Алексей Сергеевич",
      "matching_vacancies_count": 1,
      "matching_vacancies": [
        {"id": 1, "title": "Python/Django разработчик", "salary": "58000.00"}
      ]
    }
  ]
}
```

## 3. Количество дней с момента подачи незакрытых вакансий

- **URL:** `GET /api/analytics/open-vacancies-days/`
- **Логика:** выборка `Vacancy.objects.filter(is_open=True)` и вычисление `(today - v.submitted_at).days`.

```json
{
  "as_of_date": "2026-12-20",
  "count": 3,
  "vacancies": [
    {
      "vacancy_id": 1,
      "title": "Python/Django разработчик",
      "employer": "ООО «ТехноСфера»",
      "submitted_at": "2026-12-06",
      "days_open": 14
    }
  ]
}
```

## 4. Количество пособий, выплачиваемых в текущий момент

- **URL:** `GET /api/analytics/active-benefits-count/`
- **Логика ORM:** `Benefit.objects.filter(start_date__lte=today, end_date__gte=today)`

```json
{
  "as_of_date": "2026-12-20",
  "active_benefits_count": 2,
  "benefits": [...]
}
```

## 5. Вакансии с высшим образованием и зарплатой от 5000 до 60000

- **URL:** `GET /api/analytics/higher-edu-salary-vacancies/`
- **Логика ORM:** `Vacancy.objects.filter(required_education=3, salary__gte=5000, salary__lte=60000)`

```json
{
  "count": 2,
  "vacancies": [...]
}
```

## 6. Отчёт: открытые вакансии и их количество для каждого предприятия

- **URL:** `GET /api/analytics/employer-open-vacancies-report/`
- **Логика ORM:** `Employer.objects.annotate(open_vacancies_count=Count("vacancies", filter=Q(vacancies__is_open=True))).prefetch_related(...)`

```json
{
  "employers_count": 2,
  "report": [
    {
      "employer_id": 1,
      "employer_name": "ООО «ТехноСфера»",
      "open_vacancies_count": 2,
      "open_vacancies": [...]
    }
  ]
}
```
