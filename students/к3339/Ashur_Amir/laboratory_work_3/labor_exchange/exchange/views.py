from datetime import date

from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from . import analytics
from .models import (Benefit, Course, CourseEnrollment, Employer, JobSeeker, Profession, Resume,
                     SeekerProfession, Vacancy)
from .serializers import (BenefitSerializer, CourseEnrollmentSerializer, CourseSerializer,
                          EmployerDetailSerializer, EmployerSerializer, JobSeekerDetailSerializer,
                          JobSeekerSerializer, ProfessionSerializer, ResumeSerializer,
                          SeekerProfessionSerializer, VacancyCloseSerializer, VacancySerializer)


# ======================= CRUD =======================

class ProfessionViewSet(viewsets.ModelViewSet):
    queryset = Profession.objects.all()
    serializer_class = ProfessionSerializer


class JobSeekerViewSet(viewsets.ModelViewSet):
    """Соискатели. GET /seekers/{id}/ — карточка со всеми вложенными объектами."""
    queryset = JobSeeker.objects.all()

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action == 'retrieve':
            qs = qs.select_related('resume__desired_profession').prefetch_related(
                'seeker_professions__profession', 'enrollments__course__profession', 'benefits')
        return qs

    def get_serializer_class(self):
        return JobSeekerDetailSerializer if self.action == 'retrieve' else JobSeekerSerializer

    @action(detail=True, methods=['get'])
    def vacancies(self, request, pk=None):
        """Подходящие соискателю открытые вакансии."""
        seeker = self.get_object()
        qs = analytics.matching_vacancies(seeker)
        return Response(VacancySerializer(qs, many=True).data)


class SeekerProfessionViewSet(viewsets.ModelViewSet):
    queryset = SeekerProfession.objects.select_related('profession')
    serializer_class = SeekerProfessionSerializer


class ResumeViewSet(viewsets.ModelViewSet):
    queryset = Resume.objects.select_related('desired_profession')
    serializer_class = ResumeSerializer


class EmployerViewSet(viewsets.ModelViewSet):
    """Работодатели. GET /employers/{id}/ — с вакансиями (1:N) и их профессиями (M:N)."""
    queryset = Employer.objects.all()

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action == 'retrieve':
            qs = qs.prefetch_related('vacancies__professions', 'vacancies__employer')
        return qs

    def get_serializer_class(self):
        return EmployerDetailSerializer if self.action == 'retrieve' else EmployerSerializer


class VacancyViewSet(viewsets.ModelViewSet):
    """Вакансии. Фильтры: ?is_open=true|false, ?employer=<id>, ?profession=<id>."""
    serializer_class = VacancySerializer

    def get_queryset(self):
        qs = Vacancy.objects.select_related('employer').prefetch_related('professions')
        params = self.request.query_params
        if 'is_open' in params:
            qs = qs.filter(is_open=params['is_open'].lower() in ('1', 'true', 'yes'))
        if 'employer' in params:
            qs = qs.filter(employer_id=params['employer'])
        if 'profession' in params:
            qs = qs.filter(professions=params['profession'])
        return qs

    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):
        """Закрыть вакансию; можно указать принятого соискателя."""
        vacancy = self.get_object()
        if not vacancy.is_open:
            return Response({'detail': 'Вакансия уже закрыта.'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = VacancyCloseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        vacancy.is_open = False
        vacancy.closed_at = date.today()
        vacancy.hired_seeker = serializer.validated_data.get('hired_seeker')
        vacancy.save()
        return Response(VacancySerializer(vacancy).data)


class BenefitViewSet(viewsets.ModelViewSet):
    queryset = Benefit.objects.all()
    serializer_class = BenefitSerializer


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related('profession')
    serializer_class = CourseSerializer


class CourseEnrollmentViewSet(viewsets.ModelViewSet):
    queryset = CourseEnrollment.objects.all()
    serializer_class = CourseEnrollmentSerializer

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def complete(self, request, pk=None):
        """
        Соискатель окончил курс: статус «окончил», ему присваивается разряд курса,
        разряд записывается в его профессию (если профессии не было — она добавляется).
        """
        enrollment = self.get_object()
        course = enrollment.course
        enrollment.status = CourseEnrollment.Status.COMPLETED
        enrollment.received_rank = course.awarded_rank
        enrollment.save()
        sp, _ = SeekerProfession.objects.get_or_create(seeker=enrollment.seeker,
                                                       profession=course.profession)
        if sp.rank is None or sp.rank < course.awarded_rank:
            sp.rank = course.awarded_rank
            sp.save()
        return Response(CourseEnrollmentSerializer(enrollment).data)


# ======================= Аналитика =======================

def _vacancy_short(v):
    return {'id': v.id, 'title': v.title, 'employer': v.employer.name, 'salary': v.salary,
            'submitted_at': v.submitted_at}


class ProfessionsWithoutVacanciesView(APIView):
    """1. Профессии соискателей, которых нет в вакансиях."""

    def get(self, request):
        qs = analytics.professions_without_vacancies()
        return Response([{'id': p.id, 'title': p.title, 'seekers_count': p.seekers_count} for p in qs])


class MatchingVacanciesView(APIView):
    """2. Все возможные варианты вакансий для соискателей."""

    def get(self, request):
        data = [{'seeker_id': s.id, 'seeker': str(s), 'vacancies_count': len(vs),
                 'vacancies': [_vacancy_short(v) for v in vs]}
                for s, vs in analytics.all_matching_vacancies()]
        return Response(data)


class OpenVacanciesDaysView(APIView):
    """3. Сколько дней прошло с подачи для незакрытых вакансий."""

    def get(self, request):
        qs = analytics.open_vacancies_with_days()
        return Response([{**_vacancy_short(v), 'days_open': v.days_open.days} for v in qs])


class ActiveBenefitsView(APIView):
    """4. Количество пособий, выплачиваемых сейчас (или на ?date=YYYY-MM-DD)."""

    def get(self, request):
        on_date = request.query_params.get('date')
        try:
            on_date = date.fromisoformat(on_date) if on_date else date.today()
        except ValueError:
            return Response({'detail': 'Дата должна быть в формате YYYY-MM-DD.'},
                            status=status.HTTP_400_BAD_REQUEST)
        qs, agg = analytics.active_benefits(on_date)
        return Response({'date': on_date, 'count': agg['count'], 'total_amount': agg['total_amount'] or 0,
                         'benefits': [{'id': b.id, 'seeker': str(b.seeker), 'amount': b.amount,
                                       'start_date': b.start_date, 'end_date': b.end_date} for b in qs]})


class HigherEducationVacanciesView(APIView):
    """5. Количество вакансий с высшим образованием и зарплатой от min до max (по умолчанию 5000–60000)."""

    def get(self, request):
        try:
            lo = int(request.query_params.get('min', 5000))
            hi = int(request.query_params.get('max', 60000))
        except ValueError:
            return Response({'detail': 'min и max должны быть числами.'}, status=status.HTTP_400_BAD_REQUEST)
        qs, agg = analytics.higher_education_vacancies(lo, hi)
        return Response({'min_salary': lo, 'max_salary': hi, 'count': agg['count'],
                         'avg_salary': round(agg['avg_salary'], 2) if agg['avg_salary'] else None,
                         'vacancies': [_vacancy_short(v) for v in qs]})


class OpenVacanciesReportView(APIView):
    """Отчёт: открытые вакансии по предприятиям и общее количество."""

    def get(self, request):
        employers, total = analytics.open_vacancies_report()
        return Response({
            'employers': [{
                'id': e.id, 'name': e.name, 'open_vacancies_count': e.open_count,
                'open_vacancies': [{'id': v.id, 'title': v.title, 'salary': v.salary,
                                    'submitted_at': v.submitted_at,
                                    'professions': [p.title for p in v.professions.all()]}
                                   for v in e.open_vacancies],
            } for e in employers],
            'total_open_vacancies': total,
        })
