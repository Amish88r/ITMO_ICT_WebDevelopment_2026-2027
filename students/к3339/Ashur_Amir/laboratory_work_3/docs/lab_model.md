# Задание и модель данных

## Вариант 11. Биржа труда

Создать программную систему для сотрудника биржи труда. Система хранит сведения о соискателях и
вакансиях, формирует резюме соискателей, выводит данные о работодателях, состоянии вакансий и
проводимых курсах. Соискателю подбирается вакансия по профессии и образованию, начисляется пособие
(размер зависит от последней зарплаты), он может пройти курсы и получить разряд по профессии.

Полное описание предметной области — в файле `Описание_предметной_области_вариант_11.pdf`.

## ER-диаграмма

Нотация Чена–Кириллова: линия идёт от `id` родительской таблицы к полю FK дочерней; точка — сторона
«многие» (линия без точки — связь 1:1 `job_seeker` — `resume`); сплошная линия — обязательная связь,
пунктир — необязательная; скруглённые таблицы — ассоциативные сущности для связей M:N.

![ER-диаграмма](img/er_diagram.png)

## Сущности

| Таблица | Назначение | Связи |
|---|---|---|
| `profession` | справочник профессий | — |
| `job_seeker` | соискатель: ФИО, паспорт, контакты, образование, последняя зарплата | M:N с `profession`, M:N с `course` |
| `seeker_profession` | профессия соискателя: разряд и стаж | FK → `job_seeker`, `profession` |
| `resume` | резюме соискателя | 1:1 с `job_seeker`, FK → `profession` |
| `employer` | работодатель | 1:N с `vacancy` |
| `vacancy` | вакансия: требования, зарплата, дата подачи, состояние | FK → `employer`, M:N с `profession`, FK → `job_seeker` (принятый) |
| `vacancy_profession` | перечень профессий вакансии (создаётся Django автоматически) | FK → `vacancy`, `profession` |
| `benefit` | пособие: размер и период выплаты | FK → `job_seeker` |
| `course` | курс переподготовки и присваиваемый разряд | FK → `profession` |
| `course_enrollment` | прохождение курса: статус и полученный разряд | FK → `job_seeker`, `course` |

Образование хранится числом (`IntegerChoices`: 1 — среднее общее, 2 — среднее профессиональное,
3 — высшее), чтобы при подборе вакансий сравнивать «образование соискателя ≥ требуемого».

## Бизнес-правила и ограничения целостности

- **Одно резюме на соискателя:** `Resume.seeker` реализовано через `OneToOneField`; повторная попытка создать резюме для того же соискателя возвращает `HTTP 400`.
- **Уникальность связей M:N:** в `SeekerProfession` и `CourseEnrollment` заданы `UniqueConstraint` на пары `(seeker, profession)` и `(seeker, course)` соответственно; дубли перехватываются на уровне сериализаторов и вьюсетов (`HTTP 400` вместо `IntegrityError`).
- **Защита справочника профессий:** `Course.profession` использует `on_delete=models.PROTECT`; попытка удалить профессию, на которую ссылается курс, возвращает `HTTP 409 Conflict`.
- **Жизненный цикл вакансии:** для открытой вакансии (`is_open=True`) поля `closed_at` и `hired_seeker` остаются `NULL` и доступны только для чтения в CRUD-сериализаторе; закрытие выполняется исключительно через `POST /api/vacancies/<id>/close/`.
- **Завершение курса:** перевод записи `CourseEnrollment` в статус `completed` выполняется только через `POST /api/enrollments/<id>/complete/` из статуса `enrolled` и атомарно (`@transaction.atomic`) обновляет разряд соискателя в `SeekerProfession` (не понижая уже имеющийся более высокий разряд).
- **Проверка дат и значений:** в сериализаторах проверяется `end_date >= start_date` для пособий и курсов, `hours > 0` для курсов, непустой список профессий вакансии (`allow_empty=False`) и неотрицательность денежных сумм.

## Модели Django ORM

Файл `labor_exchange/exchange/models.py`:

```python
from django.db import models


class Education(models.IntegerChoices):
    """Уровень образования. Хранится числом, чтобы сравнивать «не ниже требуемого»."""
    SECONDARY = 1, 'Среднее общее'
    VOCATIONAL = 2, 'Среднее профессиональное'
    HIGHER = 3, 'Высшее'


class Profession(models.Model):
    """Справочник профессий"""
    title = models.CharField('Название', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Профессия'
        verbose_name_plural = 'Профессии'
        ordering = ['title']

    def __str__(self):
        return self.title


class JobSeeker(models.Model):
    """Соискатель, вставший на учёт на бирже труда"""
    last_name = models.CharField('Фамилия', max_length=50)
    first_name = models.CharField('Имя', max_length=50)
    patronymic = models.CharField('Отчество', max_length=50, blank=True)
    birth_date = models.DateField('Дата рождения')
    passport = models.CharField('Паспорт', max_length=20, unique=True)
    phone = models.CharField('Телефон', max_length=20)
    email = models.EmailField('Email', blank=True)
    address = models.CharField('Адрес', max_length=200)
    education = models.PositiveSmallIntegerField('Образование', choices=Education.choices)
    last_salary = models.DecimalField('Последняя зарплата', max_digits=10, decimal_places=2,
                                      null=True, blank=True)
    registration_date = models.DateField('Дата постановки на учёт')
    professions = models.ManyToManyField(Profession, through='SeekerProfession',
                                         related_name='seekers', verbose_name='Профессии')
    courses = models.ManyToManyField('Course', through='CourseEnrollment',
                                     related_name='students', verbose_name='Курсы')

    class Meta:
        verbose_name = 'Соискатель'
        verbose_name_plural = 'Соискатели'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.last_name} {self.first_name} {self.patronymic}'.strip()


class SeekerProfession(models.Model):
    """Профессия соискателя: разряд и стаж (M:N соискатель — профессия)"""
    seeker = models.ForeignKey(JobSeeker, on_delete=models.CASCADE,
                               related_name='seeker_professions', verbose_name='Соискатель')
    profession = models.ForeignKey(Profession, on_delete=models.CASCADE,
                                   related_name='seeker_professions', verbose_name='Профессия')
    rank = models.PositiveSmallIntegerField('Разряд', null=True, blank=True)
    experience_years = models.PositiveSmallIntegerField('Стаж, лет', default=0)

    class Meta:
        verbose_name = 'Профессия соискателя'
        verbose_name_plural = 'Профессии соискателей'
        constraints = [
            models.UniqueConstraint(fields=['seeker', 'profession'], name='unique_seeker_profession'),
        ]

    def __str__(self):
        return f'{self.seeker} — {self.profession}'


class Resume(models.Model):
    """Резюме соискателя (одно на соискателя)"""
    seeker = models.OneToOneField(JobSeeker, on_delete=models.CASCADE,
                                  related_name='resume', verbose_name='Соискатель')
    desired_profession = models.ForeignKey(Profession, on_delete=models.SET_NULL, null=True, blank=True,
                                           related_name='resumes', verbose_name='Желаемая профессия')
    desired_salary = models.DecimalField('Желаемая зарплата', max_digits=10, decimal_places=2,
                                         null=True, blank=True)
    work_history = models.TextField('Опыт работы', blank=True)
    skills = models.TextField('Навыки', blank=True)
    about = models.TextField('О себе', blank=True)
    created_at = models.DateField('Создано', auto_now_add=True)
    updated_at = models.DateField('Изменено', auto_now=True)

    class Meta:
        verbose_name = 'Резюме'
        verbose_name_plural = 'Резюме'

    def __str__(self):
        return f'Резюме: {self.seeker}'


class Employer(models.Model):
    """Работодатель (предприятие)"""
    name = models.CharField('Название', max_length=150)
    address = models.CharField('Адрес', max_length=200)
    contact_person = models.CharField('Контактное лицо', max_length=100)
    phone = models.CharField('Телефон', max_length=20)
    email = models.EmailField('Email')

    class Meta:
        verbose_name = 'Работодатель'
        verbose_name_plural = 'Работодатели'
        ordering = ['name']

    def __str__(self):
        return self.name


class Vacancy(models.Model):
    """Вакансия, поданная работодателем"""
    employer = models.ForeignKey(Employer, on_delete=models.CASCADE,
                                 related_name='vacancies', verbose_name='Работодатель')
    title = models.CharField('Должность', max_length=150)
    professions = models.ManyToManyField(Profession, related_name='vacancies',
                                         verbose_name='Требуемые профессии')
    required_education = models.PositiveSmallIntegerField('Требуемое образование', choices=Education.choices)
    required_experience = models.PositiveSmallIntegerField('Требуемый стаж, лет', default=0)
    required_rank = models.PositiveSmallIntegerField('Требуемый разряд', null=True, blank=True)
    salary = models.DecimalField('Зарплата', max_digits=10, decimal_places=2)
    submitted_at = models.DateField('Дата подачи')
    is_open = models.BooleanField('Открыта', default=True)
    closed_at = models.DateField('Дата закрытия', null=True, blank=True)
    hired_seeker = models.ForeignKey(JobSeeker, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='taken_vacancies', verbose_name='Принятый соискатель')
    extra_info = models.TextField('Дополнительно', blank=True)

    class Meta:
        verbose_name = 'Вакансия'
        verbose_name_plural = 'Вакансии'
        ordering = ['-submitted_at']

    def __str__(self):
        return f'{self.title} ({self.employer})'


class Benefit(models.Model):
    """Пособие по безработице"""
    seeker = models.ForeignKey(JobSeeker, on_delete=models.CASCADE,
                               related_name='benefits', verbose_name='Соискатель')
    base_salary = models.DecimalField('Зарплата-основание', max_digits=10, decimal_places=2)
    amount = models.DecimalField('Размер пособия', max_digits=10, decimal_places=2)
    start_date = models.DateField('Начало выплаты')
    end_date = models.DateField('Окончание выплаты')

    class Meta:
        verbose_name = 'Пособие'
        verbose_name_plural = 'Пособия'
        ordering = ['-start_date']

    def __str__(self):
        return f'{self.seeker}: {self.amount} ({self.start_date} — {self.end_date})'


class Course(models.Model):
    """Курс переподготовки"""
    title = models.CharField('Название', max_length=150)
    profession = models.ForeignKey(Profession, on_delete=models.PROTECT,
                                   related_name='courses', verbose_name='Профессия')
    start_date = models.DateField('Начало')
    end_date = models.DateField('Окончание')
    hours = models.PositiveSmallIntegerField('Часов')
    awarded_rank = models.PositiveSmallIntegerField('Присваиваемый разряд')

    class Meta:
        verbose_name = 'Курс'
        verbose_name_plural = 'Курсы'
        ordering = ['start_date']

    def __str__(self):
        return self.title


class CourseEnrollment(models.Model):
    """Прохождение курса соискателем (M:N соискатель — курс)"""

    class Status(models.TextChoices):
        ENROLLED = 'enrolled', 'Записан'
        COMPLETED = 'completed', 'Окончил'
        DROPPED = 'dropped', 'Отчислен'

    seeker = models.ForeignKey(JobSeeker, on_delete=models.CASCADE,
                               related_name='enrollments', verbose_name='Соискатель')
    course = models.ForeignKey(Course, on_delete=models.CASCADE,
                               related_name='enrollments', verbose_name='Курс')
    status = models.CharField('Статус', max_length=10, choices=Status.choices, default=Status.ENROLLED)
    received_rank = models.PositiveSmallIntegerField('Полученный разряд', null=True, blank=True)

    class Meta:
        verbose_name = 'Прохождение курса'
        verbose_name_plural = 'Прохождения курсов'
        constraints = [
            models.UniqueConstraint(fields=['seeker', 'course'], name='unique_seeker_course'),
        ]

    def __str__(self):
        return f'{self.seeker} — {self.course} ({self.get_status_display()})'
```
