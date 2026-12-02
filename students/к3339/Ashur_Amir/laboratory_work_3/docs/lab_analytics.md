# Аналитические запросы и отчёт

Запросы вынесены в `exchange/analytics.py`, представления в `exchange/views.py` только формируют ответ.

| № | Запрос | URL |
|---|---|---|
| 1 | Профессии соискателей, которых нет в вакансиях | `GET /api/analytics/professions-without-vacancies/` |
| 2 | Все возможные варианты вакансий для соискателей | `GET /api/analytics/matching-vacancies/` |
| 3 | Дней с момента подачи для незакрытых вакансий | `GET /api/analytics/open-vacancies-days/` |
| 4 | Количество пособий, выплачиваемых сейчас | `GET /api/analytics/active-benefits/?date=YYYY-MM-DD` |
| 5 | Количество вакансий с высшим образованием и зарплатой 5000–60000 | `GET /api/analytics/higher-education-vacancies/?min=5000&max=60000` |
| — | Отчёт: открытые вакансии по предприятиям | `GET /api/reports/open-vacancies/` |

Примеры ответов получены на данных из `python manage.py seed_data`.

## 1. Профессии соискателей, которых нет в вакансиях

Профессия должна быть хотя бы у одного соискателя (`seekers__isnull=False`) и не встречаться ни в одной
вакансии. Для каждой профессии считается число соискателей (`Count`).

```python
def professions_without_vacancies():
    """1. Профессии соискателей, которых нет в таблице «Вакансии»."""
    return (Profession.objects
            .filter(seekers__isnull=False)      # есть хотя бы у одного соискателя
            .exclude(vacancies__isnull=False)   # и не требуется ни в одной вакансии
            .annotate(seekers_count=Count('seekers', distinct=True))
            .order_by('title'))
```

```json
[
  {
    "id": 7,
    "title": "Дизайнер",
    "seekers_count": 1
  }
]
```

## 2. Все возможные варианты вакансий для соискателей

Вакансия подходит, если она открыта, образование соискателя не ниже требуемого и хотя бы одна его
профессия входит в вакансию со стажем и разрядом не ниже требуемых (если у соискателя разряд не указан,
подходят только вакансии с `required_rank = NULL`). Для эндпоинта одного соискателя условие собирается
из `Q`-объектов, а в `all_matching_vacancies()` открытые вакансии и профессии соискателей предзагружаются
заранее (4 запроса к БД вместо N+1):

```python
def matching_vacancies_q(seeker):
    """
    Условие подбора вакансий для соискателя: вакансия открыта, образование соискателя
    не ниже требуемого, и хотя бы одна его профессия есть в вакансии со стажем и разрядом
    не ниже требуемых.
    """
    by_profession = Q(pk__in=[])  # пустое условие: нет профессий — нет вакансий
    for sp in seeker.seeker_professions.all():
        cond = Q(professions=sp.profession_id, required_experience__lte=sp.experience_years)
        if sp.rank is None:
            cond &= Q(required_rank__isnull=True)
        else:
            cond &= Q(required_rank__isnull=True) | Q(required_rank__lte=sp.rank)
        by_profession |= cond
    return Q(is_open=True, required_education__lte=seeker.education) & by_profession
```

Фрагмент ответа (показаны первые 2 соискателя):

```json
[
  {
    "seeker_id": 1,
    "seeker": "Иванов Алексей Петрович",
    "vacancies_count": 1,
    "vacancies": [
      {
        "id": 1,
        "title": "Junior Python-разработчик",
        "employer": "ООО «ТехноСофт»",
        "salary": 55000.0,
        "submitted_at": "2026-11-01"
      }
    ]
  },
  {
    "seeker_id": 4,
    "seeker": "Кузнецова Анна Викторовна",
    "vacancies_count": 1,
    "vacancies": [
      {
        "id": 8,
        "title": "Повар горячего цеха",
        "employer": "Сеть кафе «Пышка»",
        "salary": 48000.0,
        "submitted_at": "2026-11-28"
      }
    ]
  }
]
```

## 3. Дней с момента подачи незакрытых вакансий

Разность дат вычисляется в СУБД через аннотацию:

```python
def open_vacancies_with_days(today=None):
    """3. Количество дней с момента подачи для незакрытых вакансий (считается в СУБД)."""
    today = today or timezone.localdate()
    return (Vacancy.objects.filter(is_open=True)
            .annotate(days_open=ExpressionWrapper(Value(today, output_field=DateField()) - F('submitted_at'),
                                                  output_field=DurationField()))
            .select_related('employer')
            .order_by('submitted_at'))
```

Фрагмент ответа (показаны первые 2 из 8 открытых вакансий):

```json
[
  {
    "id": 7,
    "title": "Инженер-сметчик",
    "employer": "АО «Балтийский завод»",
    "salary": 65000.0,
    "submitted_at": "2026-10-02",
    "days_open": 60
  },
  {
    "id": 3,
    "title": "Бухгалтер",
    "employer": "ООО «ТехноСофт»",
    "salary": 58000.0,
    "submitted_at": "2026-10-17",
    "days_open": 45
  }
]
```

## 4. Пособия, выплачиваемые в текущий момент

Пособие выплачивается, если дата попадает в период выплаты. Агрегация: количество и общая сумма.

```python
def active_benefits(on_date=None):
    """4. Пособия, которые выплачиваются на дату (по умолчанию — сегодня)."""
    on_date = on_date or timezone.localdate()
    qs = Benefit.objects.filter(start_date__lte=on_date, end_date__gte=on_date).select_related('seeker')
    return qs, qs.aggregate(count=Count('id'), total_amount=Sum('amount'))
```

Фрагмент ответа (в массиве `benefits` показаны первые 2 из 3 активных пособий):

```json
{
  "date": "2026-12-01",
  "count": 3,
  "total_amount": 64500.0,
  "benefits": [
    {
      "id": 4,
      "seeker": "Морозова Елена Игоревна",
      "amount": 21000.0,
      "start_date": "2026-11-11",
      "end_date": "2027-05-10"
    },
    {
      "id": 1,
      "seeker": "Иванов Алексей Петрович",
      "amount": 25500.0,
      "start_date": "2026-11-01",
      "end_date": "2027-04-30"
    }
  ]
}
```

## 5. Вакансии с высшим образованием и зарплатой 5000–60000

```python
def higher_education_vacancies(min_salary=5000, max_salary=60000):
    """5. Вакансии, где требуется высшее образование и зарплата в диапазоне."""
    qs = (Vacancy.objects
          .filter(required_education=Education.HIGHER, salary__gte=min_salary, salary__lte=max_salary)
          .select_related('employer'))
    return qs, qs.aggregate(count=Count('id'), avg_salary=Avg('salary'))
```

```json
{
  "min_salary": 5000,
  "max_salary": 60000,
  "count": 2,
  "avg_salary": 56500.0,
  "vacancies": [
    {
      "id": 1,
      "title": "Junior Python-разработчик",
      "employer": "ООО «ТехноСофт»",
      "salary": 55000.0,
      "submitted_at": "2026-11-01"
    },
    {
      "id": 3,
      "title": "Бухгалтер",
      "employer": "ООО «ТехноСофт»",
      "salary": 58000.0,
      "submitted_at": "2026-10-17"
    }
  ]
}
```

## Отчёт по открытым вакансиям

Для каждого предприятия — количество открытых вакансий (`Count` с `filter`) и их список (`Prefetch`
в атрибут `open_vacancies`), а в конце — общее количество открытых вакансий.

```python
def open_vacancies_report():
    """
    Отчёт: для каждого предприятия — список открытых вакансий и их количество,
    плюс итог по всем предприятиям.
    """
    open_qs = Vacancy.objects.filter(is_open=True).prefetch_related('professions').order_by('submitted_at')
    employers = (Employer.objects
                 .annotate(open_count=Count('vacancies', filter=Q(vacancies__is_open=True)))
                 .prefetch_related(Prefetch('vacancies', queryset=open_qs, to_attr='open_vacancies'))
                 .order_by('name'))
    total = Vacancy.objects.filter(is_open=True).count()
    return employers, total
```

Фрагмент ответа (показаны 2 из 4 работодателей и первые 2 вакансии АО «Балтийский завод»):

```json
{
  "employers": [
    {
      "id": 2,
      "name": "АО «Балтийский завод»",
      "open_vacancies_count": 3,
      "open_vacancies": [
        {
          "id": 7,
          "title": "Инженер-сметчик",
          "salary": 65000.0,
          "submitted_at": "2026-10-02",
          "professions": [
            "Бухгалтер"
          ]
        },
        {
          "id": 6,
          "title": "Электромонтажник 4 разряда",
          "salary": 75000.0,
          "submitted_at": "2026-11-11",
          "professions": [
            "Электромонтажник"
          ]
        }
      ]
    },
    {
      "id": 4,
      "name": "ИП Козлов",
      "open_vacancies_count": 0,
      "open_vacancies": []
    }
  ],
  "total_open_vacancies": 8
}
```

## Автотесты

В `exchange/tests.py` 24 теста: авторизация и выход по токену (Djoser), вложенные GET, CRUD и фильтры
вакансий (включая невалидные query-параметры), закрытие вакансии и запрет повторного закрытия, завершение
курса (проверка статусов `enrolled`/`dropped`/`completed`, добавление новой профессии и сохранение более
высокого разряда), обработка дублей (`SeekerProfession`, `CourseEnrollment`, `Resume`), защита `PROTECT`
при удалении профессии (`409 Conflict`), валидация дат и пустых профессий, крайний случай `required_rank=0`,
все 5 аналитических запросов и отчёт.

```text
$ python manage.py test exchange
Found 24 test(s).
........................
----------------------------------------------------------------------
Ran 24 tests

OK
```
