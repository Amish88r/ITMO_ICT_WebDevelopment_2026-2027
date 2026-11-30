from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('professions', views.ProfessionViewSet)
router.register('seekers', views.JobSeekerViewSet)
router.register('seeker-professions', views.SeekerProfessionViewSet)
router.register('resumes', views.ResumeViewSet)
router.register('employers', views.EmployerViewSet)
router.register('vacancies', views.VacancyViewSet, basename='vacancy')
router.register('benefits', views.BenefitViewSet)
router.register('courses', views.CourseViewSet)
router.register('enrollments', views.CourseEnrollmentViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('analytics/professions-without-vacancies/', views.ProfessionsWithoutVacanciesView.as_view()),
    path('analytics/matching-vacancies/', views.MatchingVacanciesView.as_view()),
    path('analytics/open-vacancies-days/', views.OpenVacanciesDaysView.as_view()),
    path('analytics/active-benefits/', views.ActiveBenefitsView.as_view()),
    path('analytics/higher-education-vacancies/', views.HigherEducationVacanciesView.as_view()),
    path('reports/open-vacancies/', views.OpenVacanciesReportView.as_view()),
]
