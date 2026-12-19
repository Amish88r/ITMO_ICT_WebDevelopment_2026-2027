from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class Profession(models.Model):
    """Справочник профессий."""

    title = models.CharField("Название профессии", max_length=100, unique=True)

    class Meta:
        verbose_name = "Профессия"
        verbose_name_plural = "Профессии"
        ordering = ["title"]

    def __str__(self):
        return self.title


class JobSeeker(models.Model):
    """Соискатель, вставший на учёт на бирже труда."""

    EDUCATION_SECONDARY = 1
    EDUCATION_VOCATIONAL = 2
    EDUCATION_HIGHER = 3
    EDUCATION_CHOICES = (
        (EDUCATION_SECONDARY, "Среднее общее"),
        (EDUCATION_VOCATIONAL, "Среднее профессиональное"),
        (EDUCATION_HIGHER, "Высшее"),
    )

    last_name = models.CharField("Фамилия", max_length=50)
    first_name = models.CharField("Имя", max_length=50)
    patronymic = models.CharField("Отчество", max_length=50, null=True, blank=True)
    birth_date = models.DateField("Дата рождения")
    passport = models.CharField("Паспортные данные", max_length=20, unique=True)
    phone = models.CharField("Телефон", max_length=20)
    email = models.EmailField("Email", max_length=254)
    address = models.CharField("Адрес", max_length=200)
    education = models.SmallIntegerField("Уровень образования", choices=EDUCATION_CHOICES)
    last_salary = models.DecimalField(
        "Последняя заработная плата",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )
    registration_date = models.DateField("Дата постановки на учёт", default=timezone.localdate)

    professions = models.ManyToManyField(
        Profession,
        through="SeekerProfession",
        related_name="seekers",
        verbose_name="Профессии соискателя",
    )
    courses = models.ManyToManyField(
        "Course",
        through="CourseEnrollment",
        related_name="seekers",
        verbose_name="Курсы переподготовки",
    )

    class Meta:
        verbose_name = "Соискатель"
        verbose_name_plural = "Соискатели"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        parts = [self.last_name, self.first_name]
        if self.patronymic:
            parts.append(self.patronymic)
        return " ".join(parts)


class SeekerProfession(models.Model):
    """Связь соискателя и его профессии (с указанием разряда и стажа)."""

    seeker = models.ForeignKey(
        JobSeeker,
        on_delete=models.CASCADE,
        related_name="seeker_professions",
        verbose_name="Соискатель",
    )
    profession = models.ForeignKey(
        Profession,
        on_delete=models.PROTECT,
        related_name="seeker_professions",
        verbose_name="Профессия",
    )
    rank = models.SmallIntegerField("Разряд", null=True, blank=True)
    experience_years = models.SmallIntegerField("Стаж (лет)", default=0)

    class Meta:
        verbose_name = "Профессия соискателя"
        verbose_name_plural = "Профессии соискателей"
        constraints = [
            models.UniqueConstraint(
                fields=["seeker", "profession"], name="uq_seeker_profession"
            )
        ]

    def __str__(self):
        return f"{self.seeker} — {self.profession} (разряд: {self.rank}, стаж: {self.experience_years})"


class Resume(models.Model):
    """Резюме соискателя (связь 1:1 с JobSeeker)."""

    seeker = models.OneToOneField(
        JobSeeker,
        on_delete=models.CASCADE,
        related_name="resume",
        verbose_name="Соискатель",
    )
    desired_profession = models.ForeignKey(
        Profession,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="desired_resumes",
        verbose_name="Желаемая профессия",
    )
    desired_salary = models.DecimalField(
        "Желаемая зарплата",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )
    work_history = models.TextField("Опыт работы", null=True, blank=True)
    skills = models.TextField("Навыки", null=True, blank=True)
    about = models.TextField("О себе", null=True, blank=True)
    created_at = models.DateField("Дата создания", auto_now_add=True)
    updated_at = models.DateField("Дата обновления", auto_now=True)

    class Meta:
        verbose_name = "Резюме"
        verbose_name_plural = "Резюме"

    def __str__(self):
        return f"Резюме: {self.seeker}"


class Employer(models.Model):
    """Предприятие-работодатель."""

    name = models.CharField("Наименование предприятия", max_length=150)
    address = models.CharField("Адрес", max_length=200)
    contact_person = models.CharField("Контактное лицо", max_length=100)
    phone = models.CharField("Телефон", max_length=20)
    email = models.EmailField("Email", max_length=254)

    class Meta:
        verbose_name = "Работодатель"
        verbose_name_plural = "Работодатели"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Vacancy(models.Model):
    """Вакансия предприятия."""

    employer = models.ForeignKey(
        Employer,
        on_delete=models.CASCADE,
        related_name="vacancies",
        verbose_name="Работодатель",
    )
    hired_seeker = models.ForeignKey(
        JobSeeker,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="hired_vacancies",
        verbose_name="Принятый соискатель",
    )
    title = models.CharField("Название вакансии", max_length=150)
    required_education = models.SmallIntegerField(
        "Требуемое образование", choices=JobSeeker.EDUCATION_CHOICES
    )
    required_experience = models.SmallIntegerField("Требуемый стаж (лет)", default=0)
    required_rank = models.SmallIntegerField("Требуемый разряд", null=True, blank=True)
    salary = models.DecimalField("Заработная плата", max_digits=10, decimal_places=2)
    submitted_at = models.DateField("Дата подачи", default=timezone.localdate)
    is_open = models.BooleanField("Открыта", default=True)
    closed_at = models.DateField("Дата закрытия", null=True, blank=True)
    extra_info = models.TextField("Дополнительная информация", null=True, blank=True)

    professions = models.ManyToManyField(
        Profession,
        through="VacancyProfession",
        related_name="vacancies",
        verbose_name="Требуемые профессии",
    )

    class Meta:
        verbose_name = "Вакансия"
        verbose_name_plural = "Вакансии"
        ordering = ["-submitted_at", "title"]

    def clean(self):
        if self.is_open and (self.closed_at is not None or self.hired_seeker_id is not None):
            raise ValidationError(
                "Для открытой вакансии поля closed_at и hired_seeker должны быть пустыми."
            )

    def __str__(self):
        status = "открыта" if self.is_open else "закрыта"
        return f"{self.title} ({self.employer.name}, {status})"


class VacancyProfession(models.Model):
    """Связь вакансии и требуемой профессии (M:N)."""

    vacancy = models.ForeignKey(
        Vacancy,
        on_delete=models.CASCADE,
        related_name="vacancy_professions",
        verbose_name="Вакансия",
    )
    profession = models.ForeignKey(
        Profession,
        on_delete=models.PROTECT,
        related_name="vacancy_professions",
        verbose_name="Профессия",
    )

    class Meta:
        verbose_name = "Требуемая профессия вакансии"
        verbose_name_plural = "Требуемые профессии вакансий"
        constraints = [
            models.UniqueConstraint(
                fields=["vacancy", "profession"], name="uq_vacancy_profession"
            )
        ]

    def __str__(self):
        return f"{self.vacancy.title} — {self.profession.title}"


class Benefit(models.Model):
    """Пособие по безработице, начисленное соискателю."""

    seeker = models.ForeignKey(
        JobSeeker,
        on_delete=models.CASCADE,
        related_name="benefits",
        verbose_name="Соискатель",
    )
    base_salary = models.DecimalField(
        "Базовая зарплата (снимок)", max_digits=10, decimal_places=2
    )
    amount = models.DecimalField("Размер пособия", max_digits=10, decimal_places=2)
    start_date = models.DateField("Дата начала выплат")
    end_date = models.DateField("Дата окончания выплат")

    class Meta:
        verbose_name = "Пособие"
        verbose_name_plural = "Пособия"
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__gte=F("start_date")),
                name="chk_benefit_dates",
            )
        ]

    def clean(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError("Дата окончания пособия не может быть раньше даты начала.")

    def __str__(self):
        return f"Пособие {self.amount} руб. — {self.seeker} ({self.start_date}..{self.end_date})"


class Course(models.Model):
    """Курс переподготовки, проводимый биржей труда."""

    profession = models.ForeignKey(
        Profession,
        on_delete=models.PROTECT,
        related_name="courses",
        verbose_name="Профессия",
    )
    title = models.CharField("Название курса", max_length=150)
    start_date = models.DateField("Дата начала")
    end_date = models.DateField("Дата окончания")
    hours = models.SmallIntegerField("Количество часов")
    awarded_rank = models.SmallIntegerField("Присваиваемый разряд")

    class Meta:
        verbose_name = "Курс переподготовки"
        verbose_name_plural = "Курсы переподготовки"
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__gte=F("start_date")),
                name="chk_course_dates",
            )
        ]

    def __str__(self):
        return f"{self.title} ({self.profession.title}, разряд {self.awarded_rank})"


class CourseEnrollment(models.Model):
    """Прохождение курса переподготовки соискателем (M:N)."""

    STATUS_ENROLLED = "enrolled"
    STATUS_COMPLETED = "completed"
    STATUS_EXPELLED = "expelled"
    STATUS_CHOICES = (
        (STATUS_ENROLLED, "Зачислен"),
        (STATUS_COMPLETED, "Завершён"),
        (STATUS_EXPELLED, "Отчислен"),
    )

    seeker = models.ForeignKey(
        JobSeeker,
        on_delete=models.CASCADE,
        related_name="course_enrollments",
        verbose_name="Соискатель",
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="enrollments",
        verbose_name="Курс",
    )
    status = models.CharField(
        "Статус обучения",
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_ENROLLED,
    )
    received_rank = models.SmallIntegerField(
        "Присвоенный разряд", null=True, blank=True
    )

    class Meta:
        verbose_name = "Запись на курс"
        verbose_name_plural = "Записи на курсы"
        constraints = [
            models.UniqueConstraint(
                fields=["seeker", "course"], name="uq_seeker_course"
            )
        ]

    def __str__(self):
        return f"{self.seeker} -> {self.course.title} [{self.status}]"
