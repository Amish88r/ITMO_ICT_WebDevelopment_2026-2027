from datetime import date, timedelta
from decimal import Decimal

from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import (
    Benefit,
    Course,
    CourseEnrollment,
    Employer,
    JobSeeker,
    Profession,
    SeekerProfession,
    Vacancy,
)


class LaborExchangeAPITests(APITestCase):
    def setUp(self):
        # Регистрация, логин и получение токена через Djoser
        reg = self.client.post(
            "/auth/users/",
            {
                "username": "officer1",
                "email": "officer1@exchange.local",
                "password": "StrongPassword123!",
            },
            format="json",
        )
        self.assertEqual(reg.status_code, 201)

        login = self.client.post(
            "/auth/token/login/",
            {"username": "officer1", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login.status_code, 200)
        self.token = login.data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token}")

    def test_djoser_me_and_auth_required(self):
        me = self.client.get("/auth/users/me/")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["username"], "officer1")

        self.client.credentials()  # без токена
        resp = self.client.get("/api/professions/")
        self.assertEqual(resp.status_code, 401)

    def test_crud_nested_business_rules_and_analytics(self):
        call_command("seed_data")

        # 1. Вложенный GET 1:N — работодатель и его открытые вакансии
        emp = Employer.objects.get(name="ООО «ТехноСфера»")
        resp_emp = self.client.get(f"/api/employers/{emp.id}/")
        self.assertEqual(resp_emp.status_code, 200)
        self.assertEqual(resp_emp.data["open_vacancies_count"], 2)
        self.assertEqual(len(resp_emp.data["open_vacancies"]), 2)

        resp_emp_ov = self.client.get(f"/api/employers/{emp.id}/open-vacancies/")
        self.assertEqual(resp_emp_ov.status_code, 200)
        self.assertEqual(resp_emp_ov.data["open_vacancies_count"], 2)

        # 2. Вложенный GET 1:N и M:N — соискатель с резюме, пособиями, профессиями и курсами
        seeker = JobSeeker.objects.get(last_name="Петров")
        resp_seeker = self.client.get(f"/api/seekers/{seeker.id}/")
        self.assertEqual(resp_seeker.status_code, 200)
        self.assertEqual(len(resp_seeker.data["seeker_professions"]), 2)
        self.assertEqual(len(resp_seeker.data["course_enrollments"]), 1)
        self.assertEqual(len(resp_seeker.data["benefits"]), 1)

        # 3. Завершение курса обновляет разряд в SeekerProfession
        enrollment = CourseEnrollment.objects.get(seeker=seeker)
        resp_upd = self.client.patch(
            f"/api/course-enrollments/{enrollment.id}/",
            {"status": "completed"},
            format="json",
        )
        self.assertEqual(resp_upd.status_code, 200)
        self.assertEqual(resp_upd.data["received_rank"], 5)
        sp_elec = SeekerProfession.objects.get(
            seeker=seeker, profession__title="Электрик"
        )
        self.assertEqual(sp_elec.rank, 5)

        # 4. Подбор подходящих вакансий для конкретного соискателя
        resp_match = self.client.get(f"/api/seekers/{seeker.id}/matching-vacancies/")
        self.assertEqual(resp_match.status_code, 200)
        self.assertEqual(resp_match.data["matching_vacancies_count"], 1)
        self.assertEqual(
            resp_match.data["matching_vacancies"][0]["title"], "Электромонтёр 4 разряда"
        )

        # 5. Аналитический запрос 1: профессии соискателей, которых нет в вакансиях
        a1 = self.client.get("/api/analytics/unmatched-professions/")
        self.assertEqual(a1.status_code, 200)
        titles_a1 = [p["title"] for p in a1.data["professions"]]
        self.assertEqual(titles_a1, ["Архивариус"])

        # 6. Аналитический запрос 2: все варианты открытых вакансий для соискателей
        a2 = self.client.get("/api/analytics/vacancy-matches/")
        self.assertEqual(a2.status_code, 200)
        self.assertEqual(a2.data["total_matches"], 3)

        # 7. Аналитический запрос 3: количество дней с момента подачи незакрытых вакансий
        a3 = self.client.get("/api/analytics/open-vacancies-days/")
        self.assertEqual(a3.status_code, 200)
        self.assertEqual(a3.data["count"], 3)
        days_by_title = {v["title"]: v["days_open"] for v in a3.data["vacancies"]}
        self.assertEqual(days_by_title["Python/Django разработчик"], 14)

        # 8. Аналитический запрос 4: количество активных пособий
        a4 = self.client.get("/api/analytics/active-benefits-count/")
        self.assertEqual(a4.status_code, 200)
        self.assertEqual(a4.data["active_benefits_count"], 2)

        # 9. Аналитический запрос 5: вакансии с высшим образованием и з/п 5000..60000
        a5 = self.client.get("/api/analytics/higher-edu-salary-vacancies/")
        self.assertEqual(a5.status_code, 200)
        self.assertEqual(a5.data["count"], 2)

        # 10. Аналитический запрос 6: отчёт по предприятиям и открытым вакансиям
        a6 = self.client.get("/api/analytics/employer-open-vacancies-report/")
        self.assertEqual(a6.status_code, 200)
        report_map = {
            r["employer_name"]: r["open_vacancies_count"] for r in a6.data["report"]
        }
        self.assertEqual(report_map["ООО «ТехноСфера»"], 2)
        self.assertEqual(report_map["АО «Балтийский Завод»"], 1)

        # 11. Закрытие вакансии через action /close/
        vac = Vacancy.objects.get(title="Электромонтёр 4 разряда")
        resp_close = self.client.post(
            f"/api/vacancies/{vac.id}/close/",
            {"hired_seeker": seeker.id},
            format="json",
        )
        self.assertEqual(resp_close.status_code, 200)
        self.assertFalse(resp_close.data["is_open"])
        self.assertEqual(resp_close.data["hired_seeker"], seeker.id)
        self.assertIsNotNone(resp_close.data["closed_at"])

        # Повторное закрытие должно вернуть 400
        resp_close_again = self.client.post(
            f"/api/vacancies/{vac.id}/close/",
            {"hired_seeker": seeker.id},
            format="json",
        )
        self.assertEqual(resp_close_again.status_code, 400)

        # 12. Назначение пособия с автоматическим снимком base_salary
        today = timezone.localdate()
        resp_ben = self.client.post(
            "/api/benefits/",
            {
                "seeker": seeker.id,
                "amount": "12792.00",
                "start_date": str(today),
                "end_date": str(today + timedelta(days=30)),
            },
            format="json",
        )
        self.assertEqual(resp_ben.status_code, 201)
        self.assertEqual(Decimal(resp_ben.data["base_salary"]), Decimal("55000.00"))
