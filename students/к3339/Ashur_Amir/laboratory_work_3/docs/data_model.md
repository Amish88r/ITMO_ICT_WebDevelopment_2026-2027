# Модель данных — Вариант 11 «Биржа труда»

Схема базы данных реализована строго в соответствии со спецификацией варианта 11 (нотация IDEF1X, 10 таблиц).

![Схема базы данных IDEF1X](img/schema.png)

## Сущности и связи

| Таблица | Назначение | Ключевые связи и ограничения |
|---|---|---|
| `Profession` | Справочник профессий | `title` (UNIQUE) |
| `JobSeeker` | Соискатель на учёте | `passport` (UNIQUE), `education` (1–3), M:N к `Profession` и `Course` |
| `SeekerProfession` | Профессия соискателя (M:N) | `seeker` (CASCADE), `profession` (PROTECT), UNIQUE `(seeker, profession)` |
| `Resume` | Резюме соискателя | `seeker` (`OneToOneField`, CASCADE), `desired_profession` (SET_NULL, NULL) |
| `Employer` | Предприятие-работодатель | 1:N к `Vacancy` |
| `Vacancy` | Вакансия предприятия | `employer` (CASCADE), `hired_seeker` (SET_NULL, NULL), M:N к `Profession` |
| `VacancyProfession` | Требуемая профессия (M:N) | `vacancy` (CASCADE), `profession` (PROTECT), UNIQUE `(vacancy, profession)` |
| `Benefit` | Пособие по безработице | `seeker` (CASCADE), CHECK `end_date >= start_date` |
| `Course` | Курс переподготовки | `profession` (PROTECT), CHECK `end_date >= start_date` |
| `CourseEnrollment` | Прохождение курса (M:N) | `seeker` (CASCADE), `course` (CASCADE), UNIQUE `(seeker, course)` |

## Ключевые бизнес-правила в коде

1. **Уровень образования** хранится числовым кодом (`1` — среднее общее, `2` — среднее профессиональное, `3` — высшее), что позволяет сравнивать его с `Vacancy.required_education`.
2. **Открытая вакансия** (`is_open=True`) не может иметь заполненных `closed_at` и `hired_seeker` — это проверяется на уровне `Vacancy.clean()` и `VacancySerializer.validate()`.
3. **Завершение курса** (`status="completed"`): в `CourseEnrollmentSerializer` при завершении курса автоматически фиксируется `received_rank` (по умолчанию `course.awarded_rank`) и обновляется/создаётся запись в `SeekerProfession`.
4. **Пособие по безработице**: `Benefit.base_salary` фиксирует снимок `seeker.last_salary` на момент назначения; проверяется условие `end_date >= start_date`.

## Пример реализации моделей (`exchange/models.py`)

```python
class Vacancy(models.Model):
    employer = models.ForeignKey(
        Employer, on_delete=models.CASCADE, related_name="vacancies"
    )
    hired_seeker = models.ForeignKey(
        JobSeeker, on_delete=models.SET_NULL, null=True, blank=True, related_name="hired_vacancies"
    )
    title = models.CharField("Название вакансии", max_length=150)
    required_education = models.SmallIntegerField(choices=JobSeeker.EDUCATION_CHOICES)
    required_experience = models.SmallIntegerField(default=0)
    required_rank = models.SmallIntegerField(null=True, blank=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    submitted_at = models.DateField(default=timezone.localdate)
    is_open = models.BooleanField(default=True)
    closed_at = models.DateField(null=True, blank=True)
    professions = models.ManyToManyField(
        Profession, through="VacancyProfession", related_name="vacancies"
    )
```
