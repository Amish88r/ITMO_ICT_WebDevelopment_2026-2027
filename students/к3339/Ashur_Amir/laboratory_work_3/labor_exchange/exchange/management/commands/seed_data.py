from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from exchange.models import (
    Benefit,
    Course,
    CourseEnrollment,
    Employer,
    JobSeeker,
    Profession,
    Resume,
    SeekerProfession,
    Vacancy,
    VacancyProfession,
)


class Command(BaseCommand):
    help = "Заполняет базу данных демонстрационными данными для ЛР3 (Вариант 11 — Биржа труда)."

    def handle(self, *args, **options):
        today = timezone.localdate()

        # Создаём сотрудника биржи труда (для быстрого теста Djoser)
        User = get_user_model()
        if not User.objects.filter(username="staff_demo").exists():
            User.objects.create_user(
                username="staff_demo",
                email="staff@exchange.local",
                password="StaffPassword123!",
            )

        # Профессии
        p_prog, _ = Profession.objects.get_or_create(title="Программист")
        p_elec, _ = Profession.objects.get_or_create(title="Электрик")
        p_weld, _ = Profession.objects.get_or_create(title="Сварщик")
        p_acc, _ = Profession.objects.get_or_create(title="Бухгалтер")
        p_arch, _ = Profession.objects.get_or_create(title="Архивариус")  # нет в вакансиях

        # Соискатели
        s1, _ = JobSeeker.objects.get_or_create(
            passport="4011 123456",
            defaults=dict(
                last_name="Иванов",
                first_name="Алексей",
                patronymic="Сергеевич",
                birth_date=date(1994, 5, 12),
                phone="+79110001122",
                email="ivanov@example.com",
                address="Санкт-Петербург, ул. Ломоносова, д. 9",
                education=JobSeeker.EDUCATION_HIGHER,
                last_salary=Decimal("85000.00"),
                registration_date=today - timedelta(days=20),
            ),
        )
        s2, _ = JobSeeker.objects.get_or_create(
            passport="4012 654321",
            defaults=dict(
                last_name="Петров",
                first_name="Дмитрий",
                patronymic="Игоревич",
                birth_date=date(1988, 10, 3),
                phone="+79110002233",
                email="petrov@example.com",
                address="Санкт-Петербург, пр. Ветеранов, д. 45",
                education=JobSeeker.EDUCATION_VOCATIONAL,
                last_salary=Decimal("55000.00"),
                registration_date=today - timedelta(days=35),
            ),
        )
        s3, _ = JobSeeker.objects.get_or_create(
            passport="4013 777888",
            defaults=dict(
                last_name="Смирнова",
                first_name="Елена",
                patronymic="Андреевна",
                birth_date=date(1991, 2, 19),
                phone="+79110003344",
                email="smirnova@example.com",
                address="Санкт-Петербург, ул. Садовая, д. 12",
                education=JobSeeker.EDUCATION_HIGHER,
                last_salary=Decimal("48000.00"),
                registration_date=today - timedelta(days=10),
            ),
        )

        # Профессии соискателей
        SeekerProfession.objects.get_or_create(
            seeker=s1, profession=p_prog, defaults={"rank": None, "experience_years": 3}
        )
        SeekerProfession.objects.get_or_create(
            seeker=s2, profession=p_elec, defaults={"rank": 4, "experience_years": 6}
        )
        SeekerProfession.objects.get_or_create(
            seeker=s2, profession=p_weld, defaults={"rank": 3, "experience_years": 2}
        )
        SeekerProfession.objects.get_or_create(
            seeker=s3, profession=p_acc, defaults={"rank": None, "experience_years": 5}
        )
        SeekerProfession.objects.get_or_create(
            seeker=s3, profession=p_arch, defaults={"rank": None, "experience_years": 4}
        )

        # Резюме (1:1)
        Resume.objects.get_or_create(
            seeker=s1,
            defaults=dict(
                desired_profession=p_prog,
                desired_salary=Decimal("90000.00"),
                work_history="3 года backend-разработки на Python/Django",
                skills="Python, Django, DRF, PostgreSQL",
                about="Ищу стабильную команду",
            ),
        )
        Resume.objects.get_or_create(
            seeker=s3,
            defaults=dict(
                desired_profession=p_acc,
                desired_salary=Decimal("55000.00"),
                work_history="5 лет ведения бухгалтерского учёта",
                skills="1С, налоговый учёт, Excel",
            ),
        )

        # Работодатели
        e1, _ = Employer.objects.get_or_create(
            name="ООО «ТехноСфера»",
            defaults=dict(
                address="Санкт-Петербург, Невский пр., д. 100",
                contact_person="Козлова Ольга",
                phone="+78123334455",
                email="hr@technosphere.ru",
            ),
        )
        e2, _ = Employer.objects.get_or_create(
            name="АО «Балтийский Завод»",
            defaults=dict(
                address="Санкт-Петербург, Косая линия, д. 16",
                contact_person="Морозов Виктор",
                phone="+78124445566",
                email="jobs@baltzavod.ru",
            ),
        )

        # Вакансии
        v1, _ = Vacancy.objects.get_or_create(
            employer=e1,
            title="Python/Django разработчик",
            defaults=dict(
                required_education=JobSeeker.EDUCATION_HIGHER,
                required_experience=2,
                required_rank=None,
                salary=Decimal("58000.00"),
                submitted_at=today - timedelta(days=14),
                is_open=True,
                extra_info="Гибридный график",
            ),
        )
        VacancyProfession.objects.get_or_create(vacancy=v1, profession=p_prog)

        v2, _ = Vacancy.objects.get_or_create(
            employer=e1,
            title="Бухгалтер на первичную документацию",
            defaults=dict(
                required_education=JobSeeker.EDUCATION_HIGHER,
                required_experience=1,
                required_rank=None,
                salary=Decimal("45000.00"),
                submitted_at=today - timedelta(days=7),
                is_open=True,
            ),
        )
        VacancyProfession.objects.get_or_create(vacancy=v2, profession=p_acc)

        v3, _ = Vacancy.objects.get_or_create(
            employer=e2,
            title="Электромонтёр 4 разряда",
            defaults=dict(
                required_education=JobSeeker.EDUCATION_VOCATIONAL,
                required_experience=3,
                required_rank=4,
                salary=Decimal("65000.00"),
                submitted_at=today - timedelta(days=25),
                is_open=True,
            ),
        )
        VacancyProfession.objects.get_or_create(vacancy=v3, profession=p_elec)

        v4, _ = Vacancy.objects.get_or_create(
            employer=e2,
            title="Сварщик (архивная закрытая)",
            defaults=dict(
                required_education=JobSeeker.EDUCATION_VOCATIONAL,
                required_experience=2,
                required_rank=3,
                salary=Decimal("70000.00"),
                submitted_at=today - timedelta(days=40),
                is_open=False,
                closed_at=today - timedelta(days=5),
                hired_seeker=s2,
            ),
        )
        VacancyProfession.objects.get_or_create(vacancy=v4, profession=p_weld)

        # Пособия (2 активных на сегодня, 1 завершённое)
        Benefit.objects.get_or_create(
            seeker=s1,
            start_date=today - timedelta(days=15),
            end_date=today + timedelta(days=45),
            defaults=dict(base_salary=Decimal("85000.00"), amount=Decimal("12792.00")),
        )
        Benefit.objects.get_or_create(
            seeker=s3,
            start_date=today - timedelta(days=5),
            end_date=today + timedelta(days=60),
            defaults=dict(base_salary=Decimal("48000.00"), amount=Decimal("12792.00")),
        )
        Benefit.objects.get_or_create(
            seeker=s2,
            start_date=today - timedelta(days=90),
            end_date=today - timedelta(days=30),
            defaults=dict(base_salary=Decimal("55000.00"), amount=Decimal("12792.00")),
        )

        # Курсы переподготовки и записи
        c1, _ = Course.objects.get_or_create(
            title="Повышение квалификации электриков до 5 разряда",
            defaults=dict(
                profession=p_elec,
                start_date=today - timedelta(days=30),
                end_date=today + timedelta(days=15),
                hours=120,
                awarded_rank=5,
            ),
        )
        CourseEnrollment.objects.get_or_create(
            seeker=s2,
            course=c1,
            defaults=dict(status=CourseEnrollment.STATUS_ENROLLED, received_rank=None),
        )

        self.stdout.write(self.style.SUCCESS("Демонстрационные данные успешно загружены!"))
