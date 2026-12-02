from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import (Course, CourseEnrollment, Education, Employer, JobSeeker, Profession,
                     SeekerProfession, Vacancy)


class ExchangeAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_data', verbosity=0)

    def setUp(self):
        self.client.force_authenticate(get_user_model().objects.get(username='admin'))

    def test_auth_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get('/api/vacancies/').status_code, 401)

    def test_djoser_register_and_token(self):
        self.client.force_authenticate(None)
        r = self.client.post('/auth/users/', {'username': 'inspector', 'password': 'S3cret-pass-123'})
        self.assertEqual(r.status_code, 201)
        r = self.client.post('/auth/token/login/', {'username': 'inspector', 'password': 'S3cret-pass-123'})
        token = r.data['auth_token']
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token)
        self.assertEqual(self.client.get('/auth/users/me/').data['username'], 'inspector')

    def test_employer_detail_nested(self):
        emp = Employer.objects.get(name='ООО «ТехноСофт»')
        data = self.client.get(f'/api/employers/{emp.id}/').data
        self.assertEqual(len(data['vacancies']), 4)                      # 1:N
        self.assertEqual(data['vacancies'][0]['professions'][0].keys(), {'id', 'title'})  # M:N

    def test_seeker_detail_nested(self):
        s = JobSeeker.objects.get(last_name='Сидоров')
        data = self.client.get(f'/api/seekers/{s.id}/').data
        self.assertEqual({p['profession']['title'] for p in data['professions']}, {'Сварщик', 'Электромонтажник'})
        self.assertEqual(data['courses'][0]['course']['profession']['title'], 'Электромонтажник')
        self.assertEqual(data['resume']['desired_profession_title'], 'Сварщик')

    def test_vacancy_crud(self):
        emp = Employer.objects.first()
        p1, p2 = Profession.objects.all()[:2]
        r = self.client.post('/api/vacancies/', {
            'employer': emp.id, 'title': 'Тест', 'profession_ids': [p1.id, p2.id], 'required_education': 2,
            'salary': '30000', 'submitted_at': str(timezone.localdate())}, format='json')
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(len(r.data['professions']), 2)
        vid = r.data['id']
        r = self.client.patch(f'/api/vacancies/{vid}/', {'salary': '35000'}, format='json')
        self.assertEqual(r.data['salary'], '35000.00')
        r = self.client.post(f'/api/vacancies/{vid}/close/', {}, format='json')
        self.assertFalse(r.data['is_open'])
        self.assertEqual(self.client.delete(f'/api/vacancies/{vid}/').status_code, 204)

    def test_course_complete_gives_rank(self):
        e = CourseEnrollment.objects.get(seeker__last_name='Сидоров')
        r = self.client.post(f'/api/enrollments/{e.id}/complete/')
        self.assertEqual(r.data['status'], 'completed')
        sp = SeekerProfession.objects.get(seeker=e.seeker, profession__title='Электромонтажник')
        self.assertEqual(sp.rank, 4)

    # ---------- аналитика ----------

    def test_q1_professions_without_vacancies(self):
        data = self.client.get('/api/analytics/professions-without-vacancies/').data
        self.assertEqual([p['title'] for p in data], ['Дизайнер'])

    def test_q2_matching_vacancies(self):
        data = {row['seeker']: [v['title'] for v in row['vacancies']]
                for row in self.client.get('/api/analytics/matching-vacancies/').data}
        self.assertEqual(data['Иванов Алексей Петрович'], ['Junior Python-разработчик'])
        self.assertEqual(data['Сидоров Олег Иванович'], ['Сварщик 5 разряда'])  # электромонтажник: разряд 3 < 4
        self.assertEqual(data['Смирнов Дмитрий Андреевич'], ['Курьер-водитель'])

    def test_course_completion_opens_new_vacancy(self):
        e = CourseEnrollment.objects.get(seeker__last_name='Сидоров')
        self.client.post(f'/api/enrollments/{e.id}/complete/')
        titles = [v['title'] for v in self.client.get(f'/api/seekers/{e.seeker_id}/vacancies/').data]
        self.assertIn('Электромонтажник 4 разряда', titles)

    def test_q3_days_open(self):
        data = self.client.get('/api/analytics/open-vacancies-days/').data
        self.assertEqual(len(data), 8)
        jun = next(v for v in data if v['title'] == 'Junior Python-разработчик')
        self.assertEqual(jun['days_open'], 30)

    def test_q4_active_benefits(self):
        self.assertEqual(self.client.get('/api/analytics/active-benefits/').data['count'], 3)
        past = str(timezone.localdate() - timedelta(days=50))
        self.assertEqual(self.client.get(f'/api/analytics/active-benefits/?date={past}').data['count'], 2)

    def test_q5_higher_education(self):
        data = self.client.get('/api/analytics/higher-education-vacancies/').data
        self.assertEqual(data['count'], 2)  # Junior 55000 и Бухгалтер 58000

    def test_report(self):
        data = self.client.get('/api/reports/open-vacancies/').data
        counts = {e['name']: e['open_vacancies_count'] for e in data['employers']}
        self.assertEqual(counts['ООО «ТехноСофт»'], 3)
        self.assertEqual(counts['ИП Козлов'], 0)
        self.assertEqual(data['total_open_vacancies'], Vacancy.objects.filter(is_open=True).count())

    # ---------- валидация, дубли, права и граничные случаи ----------

    def test_djoser_token_logout(self):
        self.client.force_authenticate(None)
        self.client.post('/auth/users/', {'username': 'inspector2', 'password': 'S3cret-pass-123'})
        r = self.client.post('/auth/token/login/', {'username': 'inspector2', 'password': 'S3cret-pass-123'})
        token = r.data['auth_token']
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token)
        self.assertEqual(self.client.post('/auth/token/logout/').status_code, 204)
        self.assertEqual(self.client.get('/api/vacancies/').status_code, 401)

    def test_duplicate_seeker_profession_returns_400(self):
        sidorov = JobSeeker.objects.get(last_name='Сидоров')
        welder = Profession.objects.get(title='Сварщик')
        r = self.client.post('/api/seeker-professions/', {
            'seeker': sidorov.id, 'profession_id': welder.id, 'rank': 5, 'experience_years': 1}, format='json')
        self.assertEqual(r.status_code, 400)
        electrician_sp = SeekerProfession.objects.get(seeker=sidorov, profession__title='Электромонтажник')
        r = self.client.patch(f'/api/seeker-professions/{electrician_sp.id}/',
                              {'profession_id': welder.id}, format='json')
        self.assertEqual(r.status_code, 400)

    def test_duplicate_course_enrollment_returns_400(self):
        existing = CourseEnrollment.objects.get(seeker__last_name='Сидоров')
        r = self.client.post('/api/enrollments/', {
            'seeker': existing.seeker_id, 'course': existing.course_id}, format='json')
        self.assertEqual(r.status_code, 400)

    def test_duplicate_resume_returns_400(self):
        sidorov = JobSeeker.objects.get(last_name='Сидоров')
        r = self.client.post('/api/resumes/', {
            'seeker': sidorov.id, 'desired_salary': '80000'}, format='json')
        self.assertEqual(r.status_code, 400)

    def test_delete_protected_profession_returns_409(self):
        prof = Profession.objects.get(title='Электромонтажник')
        r = self.client.delete(f'/api/professions/{prof.id}/')
        self.assertEqual(r.status_code, 409)
        self.assertTrue(Profession.objects.filter(pk=prof.id).exists())

    def test_vacancy_close_with_hired_seeker_and_twice(self):
        v = Vacancy.objects.get(title='Junior Python-разработчик')
        ivanov = JobSeeker.objects.get(last_name='Иванов')
        r = self.client.post(f'/api/vacancies/{v.id}/close/', {'hired_seeker': ivanov.id}, format='json')
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.data['is_open'])
        self.assertEqual(r.data['hired_seeker'], ivanov.id)
        self.assertEqual(r.data['closed_at'], str(timezone.localdate()))
        r2 = self.client.post(f'/api/vacancies/{v.id}/close/', {}, format='json')
        self.assertEqual(r2.status_code, 400)

    def test_vacancy_filters_and_invalid_params(self):
        tech = Employer.objects.get(name='ООО «ТехноСофт»')
        prog = Profession.objects.get(title='Программист')
        self.assertEqual(len(self.client.get(f'/api/vacancies/?is_open=true&employer={tech.id}').data), 3)
        self.assertEqual(len(self.client.get('/api/vacancies/?is_open=false').data), 1)
        self.assertEqual(len(self.client.get(f'/api/vacancies/?profession={prog.id}').data), 2)
        self.assertEqual(self.client.get('/api/vacancies/?is_open=maybe').status_code, 400)
        self.assertEqual(self.client.get('/api/vacancies/?employer=abc').status_code, 400)
        self.assertEqual(self.client.get('/api/vacancies/?profession=xyz').status_code, 400)

    def test_course_complete_status_guards_and_rank_rules(self):
        dropped = CourseEnrollment.objects.get(seeker__last_name='Смирнов')
        self.assertEqual(self.client.post(f'/api/enrollments/{dropped.id}/complete/').status_code, 400)

        sidorov_enr = CourseEnrollment.objects.get(seeker__last_name='Сидоров')
        # прямой перевод в completed через PATCH запрещён
        self.assertEqual(
            self.client.patch(f'/api/enrollments/{sidorov_enr.id}/', {'status': 'completed'}, format='json').status_code,
            400,
        )
        # корректное завершение и запрет повторного завершения / смены статуса
        self.assertEqual(self.client.post(f'/api/enrollments/{sidorov_enr.id}/complete/').status_code, 200)
        self.assertEqual(self.client.post(f'/api/enrollments/{sidorov_enr.id}/complete/').status_code, 400)
        self.assertEqual(
            self.client.patch(f'/api/enrollments/{sidorov_enr.id}/', {'status': 'dropped'}, format='json').status_code,
            400,
        )

        # освоение новой профессии создаёт запись SeekerProfession с разрядом курса
        ivanov = JobSeeker.objects.get(last_name='Иванов')
        cook_course = Course.objects.get(title='Повар-кондитер')
        new_enr = CourseEnrollment.objects.create(seeker=ivanov, course=cook_course)
        self.assertEqual(self.client.post(f'/api/enrollments/{new_enr.id}/complete/').status_code, 200)
        sp_cook = SeekerProfession.objects.get(seeker=ivanov, profession=cook_course.profession)
        self.assertEqual(sp_cook.rank, 5)

        # завершение курса с более низким разрядом не понижает уже имеющийся разряд соискателя
        welder_prof = Profession.objects.get(title='Сварщик')
        today = timezone.localdate()
        low_course = Course.objects.create(
            title='Базовая сварка', profession=welder_prof, start_date=today - timedelta(days=20),
            end_date=today - timedelta(days=1), hours=40, awarded_rank=3)
        sidorov = JobSeeker.objects.get(last_name='Сидоров')
        low_enr = CourseEnrollment.objects.create(seeker=sidorov, course=low_course)
        self.assertEqual(self.client.post(f'/api/enrollments/{low_enr.id}/complete/').status_code, 200)
        sp_welder = SeekerProfession.objects.get(seeker=sidorov, profession=welder_prof)
        self.assertEqual(sp_welder.rank, 5)

    def test_validation_dates_and_empty_professions(self):
        ivanov = JobSeeker.objects.get(last_name='Иванов')
        today = timezone.localdate()
        r = self.client.post('/api/benefits/', {
            'seeker': ivanov.id, 'base_salary': '50000', 'amount': '15000',
            'start_date': str(today), 'end_date': str(today - timedelta(days=1))}, format='json')
        self.assertEqual(r.status_code, 400)

        prof = Profession.objects.first()
        r = self.client.post('/api/courses/', {
            'title': 'Неверный курс', 'profession_id': prof.id,
            'start_date': str(today), 'end_date': str(today - timedelta(days=5)),
            'hours': 40, 'awarded_rank': 2}, format='json')
        self.assertEqual(r.status_code, 400)
        r = self.client.post('/api/courses/', {
            'title': 'Нулевые часы', 'profession_id': prof.id,
            'start_date': str(today), 'end_date': str(today + timedelta(days=5)),
            'hours': 0, 'awarded_rank': 2}, format='json')
        self.assertEqual(r.status_code, 400)

        emp = Employer.objects.first()
        r = self.client.post('/api/vacancies/', {
            'employer': emp.id, 'title': 'Без профессий', 'profession_ids': [],
            'required_education': 1, 'salary': '30000', 'submitted_at': str(today)}, format='json')
        self.assertEqual(r.status_code, 400)

    def test_matching_vacancies_rank_zero_and_empty_seeker(self):
        tech = Employer.objects.get(name='ООО «ТехноСофт»')
        prog = Profession.objects.get(title='Программист')
        v_zero = Vacancy.objects.create(
            employer=tech, title='Стажёр разряда 0', required_education=Education.SECONDARY,
            required_experience=0, required_rank=0, salary=25000, submitted_at=timezone.localdate())
        v_zero.professions.set([prog])

        ivanov = JobSeeker.objects.get(last_name='Иванов')
        titles_single = [v['title'] for v in self.client.get(f'/api/seekers/{ivanov.id}/vacancies/').data]
        self.assertNotIn('Стажёр разряда 0', titles_single)

        all_map = {row['seeker']: [v['title'] for v in row['vacancies']]
                   for row in self.client.get('/api/analytics/matching-vacancies/').data}
        self.assertNotIn('Стажёр разряда 0', all_map['Иванов Алексей Петрович'])

        empty_seeker = JobSeeker.objects.create(
            last_name='Новиков', first_name='Павел', birth_date=date(1995, 1, 1), passport='4010999999',
            phone='+7 900 999-99-99', address='СПб', education=Education.HIGHER,
            registration_date=timezone.localdate())
        detail = self.client.get(f'/api/seekers/{empty_seeker.id}/')
        self.assertEqual(detail.status_code, 200)
        self.assertIsNone(detail.data['resume'])
        self.assertEqual(self.client.get(f'/api/seekers/{empty_seeker.id}/vacancies/').data, [])

    def test_analytics_invalid_query_params(self):
        self.assertEqual(self.client.get('/api/analytics/active-benefits/?date=not-a-date').status_code, 400)
        self.assertEqual(self.client.get('/api/analytics/higher-education-vacancies/?min=abc').status_code, 400)
        self.assertEqual(
            self.client.get('/api/analytics/higher-education-vacancies/?min=70000&max=50000').status_code, 400
        )
