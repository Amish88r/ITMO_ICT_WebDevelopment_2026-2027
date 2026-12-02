"""Заполнение БД тестовыми данными: python manage.py seed_data"""
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from exchange.models import (Benefit, Course, CourseEnrollment, Education, Employer, JobSeeker, Profession,
                             Resume, SeekerProfession, Vacancy)


class Command(BaseCommand):
    help = 'Заполняет базу тестовыми данными биржи труда (старые данные удаляются)'

    @transaction.atomic
    def handle(self, *args, **options):
        for model in (CourseEnrollment, Course, Benefit, Vacancy, Employer, Resume, SeekerProfession,
                      JobSeeker, Profession):
            model.objects.all().delete()

        today = timezone.localdate()
        d = lambda days: today - timedelta(days=days)  # noqa: E731

        P = {t: Profession.objects.create(title=t) for t in [
            'Программист', 'Бухгалтер', 'Сварщик', 'Электромонтажник', 'Повар', 'Водитель', 'Дизайнер',
            'Менеджер по продажам', 'Курьер']}

        def seeker(last, first, patr, born, passport, edu, salary, reg, profs):
            s = JobSeeker.objects.create(
                last_name=last, first_name=first, patronymic=patr, birth_date=born, passport=passport,
                phone='+7 900 000-00-' + passport[-2:], email=f'{passport}@mail.ru', address='Санкт-Петербург',
                education=edu, last_salary=salary, registration_date=reg)
            for title, rank, exp in profs:
                SeekerProfession.objects.create(seeker=s, profession=P[title], rank=rank, experience_years=exp)
            return s

        ivanov = seeker('Иванов', 'Алексей', 'Петрович', date(1994, 3, 12), '4010111101', Education.HIGHER,
                        85000, d(40), [('Программист', None, 4), ('Менеджер по продажам', None, 1)])
        petrova = seeker('Петрова', 'Мария', 'Сергеевна', date(1988, 7, 2), '4010111102', Education.HIGHER,
                         60000, d(70), [('Бухгалтер', None, 9)])
        sidorov = seeker('Сидоров', 'Олег', 'Иванович', date(1985, 1, 20), '4010111103', Education.VOCATIONAL,
                         55000, d(15), [('Сварщик', 5, 12), ('Электромонтажник', 3, 2)])
        kuznetsova = seeker('Кузнецова', 'Анна', 'Викторовна', date(2000, 11, 5), '4010111104',
                            Education.VOCATIONAL, 38000, d(100), [('Повар', 4, 3)])
        smirnov = seeker('Смирнов', 'Дмитрий', 'Андреевич', date(1999, 5, 30), '4010111105',
                         Education.SECONDARY, 32000, d(5), [('Курьер', None, 2), ('Водитель', None, 1)])
        morozova = seeker('Морозова', 'Елена', 'Игоревна', date(1996, 9, 14), '4010111106', Education.HIGHER,
                          70000, d(25), [('Дизайнер', None, 3)])

        Resume.objects.create(seeker=ivanov, desired_profession=P['Программист'], desired_salary=120000,
                              work_history='Backend-разработчик (Python, Django), 4 года',
                              skills='Python, Django, PostgreSQL, Docker', about='Ищу удалённую работу')
        Resume.objects.create(seeker=petrova, desired_profession=P['Бухгалтер'], desired_salary=70000,
                              work_history='Главный бухгалтер в ООО «Север», 9 лет', skills='1С, МСФО')
        Resume.objects.create(seeker=sidorov, desired_profession=P['Сварщик'], desired_salary=90000,
                              work_history='Сварщик 5 разряда на судостроительном заводе', skills='РДС, MIG/MAG')
        Resume.objects.create(seeker=kuznetsova, desired_profession=P['Повар'], desired_salary=50000,
                              work_history='Повар в кафе, 3 года')
        Resume.objects.create(seeker=smirnov, desired_profession=P['Водитель'], desired_salary=45000)
        Resume.objects.create(seeker=morozova, desired_profession=P['Дизайнер'], desired_salary=80000,
                              skills='Figma, Adobe Illustrator')

        tech = Employer.objects.create(name='ООО «ТехноСофт»', address='СПб, Кронверкский пр., 49',
                                       contact_person='Волкова И. А.', phone='+7 812 100-10-10',
                                       email='hr@technosoft.ru')
        zavod = Employer.objects.create(name='АО «Балтийский завод»', address='СПб, Косая линия, 16',
                                        contact_person='Орлов П. Н.', phone='+7 812 200-20-20',
                                        email='kadry@baltzavod.ru')
        cafe = Employer.objects.create(name='Сеть кафе «Пышка»', address='СПб, Невский пр., 10',
                                       contact_person='Лебедева О. В.', phone='+7 812 300-30-30',
                                       email='job@pyshka.ru')
        Employer.objects.create(name='ИП Козлов', address='СПб, ул. Садовая, 5', contact_person='Козлов А. А.',
                                phone='+7 812 400-40-40', email='kozlov@mail.ru')

        def vacancy(emp, title, profs, edu, salary, days_ago, exp=0, rank=None, is_open=True, hired=None,
                    extra=''):
            v = Vacancy.objects.create(employer=emp, title=title, required_education=edu, salary=salary,
                                       submitted_at=d(days_ago), required_experience=exp, required_rank=rank,
                                       is_open=is_open, closed_at=None if is_open else d(2),
                                       hired_seeker=hired, extra_info=extra)
            v.professions.set([P[t] for t in profs])
            return v

        vacancy(tech, 'Junior Python-разработчик', ['Программист'], Education.HIGHER, 55000, 30, exp=1,
                extra='Возможна удалённая работа')
        vacancy(tech, 'Senior Python-разработчик', ['Программист'], Education.HIGHER, 180000, 12, exp=5)
        vacancy(tech, 'Бухгалтер', ['Бухгалтер'], Education.HIGHER, 58000, 45, exp=3)
        vacancy(tech, 'Менеджер по работе с клиентами', ['Менеджер по продажам'], Education.VOCATIONAL,
                50000, 90, is_open=False, hired=ivanov)
        vacancy(zavod, 'Сварщик 5 разряда', ['Сварщик'], Education.VOCATIONAL, 95000, 8, exp=3, rank=5)
        vacancy(zavod, 'Электромонтажник 4 разряда', ['Электромонтажник'], Education.VOCATIONAL, 75000, 20,
                exp=2, rank=4)
        vacancy(zavod, 'Инженер-сметчик', ['Бухгалтер'], Education.HIGHER, 65000, 60)
        vacancy(cafe, 'Повар горячего цеха', ['Повар'], Education.VOCATIONAL, 48000, 3, exp=1, rank=3)
        vacancy(cafe, 'Курьер-водитель', ['Курьер', 'Водитель'], Education.SECONDARY, 42000, 1)

        Benefit.objects.create(seeker=ivanov, base_salary=85000, amount=25500, start_date=d(30),
                               end_date=today + timedelta(days=150))
        Benefit.objects.create(seeker=petrova, base_salary=60000, amount=18000, start_date=d(60),
                               end_date=today + timedelta(days=120))
        Benefit.objects.create(seeker=kuznetsova, base_salary=38000, amount=11400, start_date=d(95),
                               end_date=d(5))
        Benefit.objects.create(seeker=morozova, base_salary=70000, amount=21000, start_date=d(20),
                               end_date=today + timedelta(days=160))

        c1 = Course.objects.create(title='Электромонтаж: повышение разряда', profession=P['Электромонтажник'],
                                   start_date=d(60), end_date=d(10), hours=144, awarded_rank=4)
        c2 = Course.objects.create(title='Основы веб-дизайна', profession=P['Дизайнер'],
                                   start_date=today + timedelta(days=10), end_date=today + timedelta(days=70),
                                   hours=72, awarded_rank=3)
        c3 = Course.objects.create(title='Повар-кондитер', profession=P['Повар'], start_date=d(30),
                                   end_date=today + timedelta(days=30), hours=120, awarded_rank=5)
        CourseEnrollment.objects.create(seeker=sidorov, course=c1)  # окончил — можно вызвать /complete/
        CourseEnrollment.objects.create(seeker=morozova, course=c2)
        CourseEnrollment.objects.create(seeker=kuznetsova, course=c3)
        CourseEnrollment.objects.create(seeker=smirnov, course=c3, status=CourseEnrollment.Status.DROPPED)

        User = get_user_model()
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin')

        if options['verbosity'] > 0:
            self.stdout.write(self.style.SUCCESS(
                f'Готово: {JobSeeker.objects.count()} соискателей, {Vacancy.objects.count()} вакансий, '
                f'{Employer.objects.count()} работодателей, {Course.objects.count()} курса. '
                f'Суперпользователь admin / admin'))
