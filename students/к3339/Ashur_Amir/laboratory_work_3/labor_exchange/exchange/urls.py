from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ActiveBenefitsCountView,
    AllVacancyMatchesView,
    BenefitViewSet,
    CourseEnrollmentViewSet,
    CourseViewSet,
    EmployerOpenVacanciesReportView,
    EmployerViewSet,
    HigherEduSalaryVacanciesView,
    JobSeekerViewSet,
    OpenVacanciesDaysView,
    ProfessionViewSet,
    ResumeViewSet,
    SeekerProfessionViewSet,
    UnmatchedSeekerProfessionsView,
    VacancyProfessionViewSet,
    VacancyViewSet,
)

router = DefaultRouter()
router.register("professions", ProfessionViewSet, basename="profession")
router.register("seekers", JobSeekerViewSet, basename="seeker")
router.register("seeker-professions", SeekerProfessionViewSet, basename="seeker-profession")
router.register("resumes", ResumeViewSet, basename="resume")
router.register("employers", EmployerViewSet, basename="employer")
router.register("vacancies", VacancyViewSet, basename="vacancy")
router.register("vacancy-professions", VacancyProfessionViewSet, basename="vacancy-profession")
router.register("benefits", BenefitViewSet, basename="benefit")
router.register("courses", CourseViewSet, basename="course")
router.register("course-enrollments", CourseEnrollmentViewSet, basename="course-enrollment")

urlpatterns = [
    path("", include(router.urls)),
    path(
        "analytics/unmatched-professions/",
        UnmatchedSeekerProfessionsView.as_view(),
        name="analytics-unmatched-professions",
    ),
    path(
        "analytics/vacancy-matches/",
        AllVacancyMatchesView.as_view(),
        name="analytics-vacancy-matches",
    ),
    path(
        "analytics/open-vacancies-days/",
        OpenVacanciesDaysView.as_view(),
        name="analytics-open-vacancies-days",
    ),
    path(
        "analytics/active-benefits-count/",
        ActiveBenefitsCountView.as_view(),
        name="analytics-active-benefits-count",
    ),
    path(
        "analytics/higher-edu-salary-vacancies/",
        HigherEduSalaryVacanciesView.as_view(),
        name="analytics-higher-edu-salary-vacancies",
    ),
    path(
        "analytics/employer-open-vacancies-report/",
        EmployerOpenVacanciesReportView.as_view(),
        name="analytics-employer-open-vacancies-report",
    ),
]
