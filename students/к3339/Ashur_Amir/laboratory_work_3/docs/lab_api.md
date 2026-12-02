# Сериализаторы и эндпоинты

Все эндпоинты `/api/...` требуют авторизации (`IsAuthenticated`): в заголовке передаётся
`Authorization: Token <токен>`. Токен выдаёт Djoser.

## Аутентификация (Djoser)

| Метод | URL | Что делает |
|---|---|---|
| POST | `/auth/users/` | регистрация (`username`, `password`) |
| POST | `/auth/token/login/` | получение токена |
| POST | `/auth/token/logout/` | удаление токена |
| GET | `/auth/users/me/` | данные текущего пользователя |

```text
POST /auth/token/login/  ->  {"auth_token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"}
GET  /auth/users/me/     ->  {"email": "", "id": 2, "username": "inspector"}
```

### Настройки DRF, Djoser и почты

В `labor_exchange/labor_exchange/settings.py` настроены токенная и сессионная аутентификация, обязательная авторизация по умолчанию и консольный `EMAIL_BACKEND`:

```python
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_PAGINATION_CLASS": None,
}

DJOSER = {
    "USER_CREATE_PASSWORD_RETYPE": False,
    "SERIALIZERS": {},
}
```

## CRUD

Для каждой сущности зарегистрирован `ModelViewSet` в `DefaultRouter`, поэтому у каждого ресурса есть
`GET` (список и объект), `POST`, `PUT`, `PATCH`, `DELETE`.

| Ресурс | URL |
|---|---|
| Профессии | `/api/professions/` |
| Соискатели | `/api/seekers/` |
| Профессии соискателей (разряд, стаж) | `/api/seeker-professions/` |
| Резюме | `/api/resumes/` |
| Работодатели | `/api/employers/` |
| Вакансии | `/api/vacancies/` (фильтры `?is_open=true`, `?employer=<id>`, `?profession=<id>`) |
| Пособия | `/api/benefits/` |
| Курсы | `/api/courses/` |
| Прохождение курсов | `/api/enrollments/` |

### Действия по логике приложения

| Метод | URL | Что делает |
|---|---|---|
| POST | `/api/vacancies/<id>/close/` | закрыть вакансию, тело `{"hired_seeker": <id>}` (необязательно) |
| GET | `/api/seekers/<id>/vacancies/` | подобрать соискателю подходящие открытые вакансии |
| POST | `/api/enrollments/<id>/complete/` | соискатель окончил курс: статус «окончил», разряд курса записывается в его профессию |

```python
@action(detail=True, methods=['post'])
@transaction.atomic
def complete(self, request, pk=None):
    enrollment = self.get_object()
    if enrollment.status != CourseEnrollment.Status.ENROLLED:
        return Response(
            {'detail': f'Нельзя завершить курс со статусом «{enrollment.get_status_display()}».'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    course = enrollment.course
    enrollment.status = CourseEnrollment.Status.COMPLETED
    enrollment.received_rank = course.awarded_rank
    enrollment.save()
    sp, _ = SeekerProfession.objects.get_or_create(seeker=enrollment.seeker, profession=course.profession)
    if sp.rank is None or sp.rank < course.awarded_rank:
        sp.rank = course.awarded_rank
        sp.save()
    return Response(CourseEnrollmentSerializer(enrollment).data)
```

### Валидация и обработка ошибок

- **Дубли уникальных записей (`HTTP 400`):** повторное добавление пары `(seeker, profession_id)` в `/api/seeker-professions/`, `(seeker, course)` в `/api/enrollments/` или второго резюме в `/api/resumes/` перехватывается в `validate()` сериализаторов и миксине `IntegrityErrorMixin`.
- **Защищённые связи (`HTTP 409 Conflict`):** удаление профессии `DELETE /api/professions/<id>/`, используемой в курсах (`on_delete=PROTECT`), возвращает `409 Conflict` с пояснением вместо `ProtectedError (500)`.
- **Валидация фильтров (`HTTP 400`):** параметры `?employer`, `?profession` и `?is_open` в `VacancyViewSet` проверяются перед передачей в ORM; фильтрация по M2M `professions` выполняется с `.distinct()`.
- **Контроль переходов статусов (`HTTP 400`):** `POST /api/enrollments/<id>/complete/` доступен только для статуса `enrolled`; прямой перевод в `completed` через `PATCH /api/enrollments/<id>/` запрещён, чтобы разряд всегда заносился в `SeekerProfession`.

## Вложенные объекты

### Работодатель → вакансии (1:N) → профессии (M:N)

`GET /api/employers/<id>/` возвращает работодателя, все его вакансии и требуемые профессии каждой
вакансии. Для записи вакансии профессии передаются списком id (`profession_ids`), а при чтении
приходят объектами:

```python
class VacancySerializer(serializers.ModelSerializer):
    professions = ProfessionSerializer(many=True, read_only=True)
    profession_ids = serializers.PrimaryKeyRelatedField(
        queryset=Profession.objects.all(), source='professions', many=True, write_only=True)
    employer_name = serializers.CharField(source='employer.name', read_only=True)
    ...


class EmployerDetailSerializer(EmployerSerializer):
    vacancies = VacancySerializer(many=True, read_only=True)

    class Meta(EmployerSerializer.Meta):
        fields = EmployerSerializer.Meta.fields + ['vacancies']
```

Ответ (по 2 элемента в списках):

```json
{
  "id": 1,
  "name": "ООО «ТехноСофт»",
  "address": "СПб, Кронверкский пр., 49",
  "contact_person": "Волкова И. А.",
  "phone": "+7 812 100-10-10",
  "email": "hr@technosoft.ru",
  "vacancies": [
    {
      "id": 2,
      "employer": 1,
      "employer_name": "ООО «ТехноСофт»",
      "title": "Senior Python-разработчик",
      "professions": [
        {
          "id": 1,
          "title": "Программист"
        }
      ],
      "required_education": 3,
      "required_education_display": "Высшее",
      "required_experience": 5,
      "required_rank": null,
      "salary": "180000.00",
      "submitted_at": "2026-11-19",
      "is_open": true,
      "closed_at": null,
      "hired_seeker": null,
      "extra_info": ""
    },
    {
      "id": 1,
      "employer": 1,
      "employer_name": "ООО «ТехноСофт»",
      "title": "Junior Python-разработчик",
      "professions": [
        {
          "id": 1,
          "title": "Программист"
        }
      ],
      "required_education": 3,
      "required_education_display": "Высшее",
      "required_experience": 1,
      "required_rank": null,
      "salary": "55000.00",
      "submitted_at": "2026-11-01",
      "is_open": true,
      "closed_at": null,
      "hired_seeker": null,
      "extra_info": "Возможна удалённая работа"
    }
  ]
}
```

### Карточка соискателя

`GET /api/seekers/<id>/` — профессии с разрядом и стажем (M:N через `seeker_profession`),
курсы (M:N через `course_enrollment`), пособия (1:N) и резюме (1:1):

```python
class JobSeekerDetailSerializer(JobSeekerSerializer):
    professions = SeekerProfessionSerializer(source='seeker_professions', many=True, read_only=True)
    courses = EnrollmentNestedSerializer(source='enrollments', many=True, read_only=True)
    benefits = BenefitSerializer(many=True, read_only=True)
    resume = ResumeSerializer(read_only=True)
```

Во ViewSet'е для детального просмотра подгружаем связи заранее, чтобы не было N+1 запросов:

```python
def get_queryset(self):
    qs = super().get_queryset()
    if self.action == 'retrieve':
        qs = qs.select_related('resume__desired_profession').prefetch_related(
            'seeker_professions__profession', 'enrollments__course__profession', 'benefits')
    return qs
```

```json
{
  "id": 3,
  "last_name": "Сидоров",
  "first_name": "Олег",
  "patronymic": "Иванович",
  "birth_date": "1985-01-20",
  "passport": "4010111103",
  "phone": "+7 900 000-00-03",
  "email": "4010111103@mail.ru",
  "address": "Санкт-Петербург",
  "education": 2,
  "education_display": "Среднее профессиональное",
  "last_salary": "55000.00",
  "registration_date": "2026-11-16",
  "professions": [
    {
      "id": 4,
      "seeker": 3,
      "profession": {
        "id": 3,
        "title": "Сварщик"
      },
      "rank": 5,
      "experience_years": 12
    },
    {
      "id": 5,
      "seeker": 3,
      "profession": {
        "id": 4,
        "title": "Электромонтажник"
      },
      "rank": 3,
      "experience_years": 2
    }
  ],
  "courses": [
    {
      "id": 1,
      "course": {
        "id": 1,
        "title": "Электромонтаж: повышение разряда",
        "profession": {
          "id": 4,
          "title": "Электромонтажник"
        },
        "start_date": "2026-10-02",
        "end_date": "2026-11-21",
        "hours": 144,
        "awarded_rank": 4
      },
      "status": "enrolled",
      "status_display": "Записан",
      "received_rank": null
    }
  ],
  "benefits": [],
  "resume": {
    "id": 3,
    "seeker": 3,
    "desired_profession": 3,
    "desired_profession_title": "Сварщик",
    "desired_salary": "90000.00",
    "work_history": "Сварщик 5 разряда на судостроительном заводе",
    "skills": "РДС, MIG/MAG",
    "about": "",
    "created_at": "2026-12-01",
    "updated_at": "2026-12-01"
  }
}
```
