from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework.test import APITestCase

from .models import CourseEnrollment, Employer, JobSeeker, Profession, SeekerProfession, Vacancy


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
            'salary': '30000', 'submitted_at': str(date.today())}, format='json')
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
        past = str(date.today() - timedelta(days=50))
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
