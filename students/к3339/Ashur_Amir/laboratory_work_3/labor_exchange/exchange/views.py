from decimal import Decimal

from django.db.models import Count, Prefetch, Q
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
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
from .serializers import (
    BenefitSerializer,
    CourseEnrollmentNestedSerializer,
    CourseEnrollmentSerializer,
    CourseSerializer,
    EmployerDetailSerializer,
    EmployerSerializer,
    JobSeekerDetailSerializer,
    JobSeekerSerializer,
    ProfessionSerializer,
    ResumeSerializer,
    SeekerProfessionNestedSerializer,
    SeekerProfessionSerializer,
    VacancyCloseSerializer,
    VacancyProfessionSerializer,
    VacancySerializer,
    VacancyShortSerializer,
)


def find_matching_vacancies_for_seeker(seeker):
    """
    Бизнес-правило подбора вакансий:
    - вакансия открыта (is_open=True);
    - профессия соискателя входит в требуемые профессии вакансии;
    - образование соискателя >= required_education;
    - стаж соискателя по этой профессии >= required_experience;
    - если required_rank задан, то rank соискателя >= required_rank.
    """
    seeker_profs = list(seeker.seeker_professions.select_related("profession").all())
    if not seeker_profs:
        return []

    prof_map = {sp.profession_id: sp for sp in seeker_profs}
    candidates = (
        Vacancy.objects.filter(
            is_open=True,
            required_education__lte=seeker.education,
            vacancy_professions__profession_id__in=prof_map.keys(),
        )
        .select_related("employer")
        .prefetch_related("professions")
        .distinct()
    )

    matched = []
    for vac in candidates:
        for prof in vac.professions.all():
            sp = prof_map.get(prof.id)
            if not sp:
                continue
            if sp.experience_years < vac.required_experience:
                continue
            if vac.required_rank is not None and (
                sp.rank is None or sp.rank < vac.required_rank
            ):
                continue
            matched.append(vac)
            break
    return matched


class ProfessionViewSet(viewsets.ModelViewSet):
    queryset = Profession.objects.all()
    serializer_class = ProfessionSerializer


class JobSeekerViewSet(viewsets.ModelViewSet):
    queryset = JobSeeker.objects.prefetch_related(
        "benefits",
        "seeker_professions__profession",
        "course_enrollments__course__profession",
    ).select_related("resume__desired_profession")

    def get_serializer_class(self):
        if self.action == "retrieve":
            return JobSeekerDetailSerializer
        return JobSeekerSerializer

    @action(detail=True, methods=["get"], url_path="benefits")
    def benefits_list(self, request, pk=None):
        """Вложенный GET (1:N): пособия конкретного соискателя."""
        seeker = self.get_object()
        serializer = BenefitSerializer(seeker.benefits.all(), many=True)
        return Response(
            {
                "seeker": JobSeekerSerializer(seeker).data,
                "benefits": serializer.data,
            }
        )

    @action(detail=True, methods=["get"], url_path="professions")
    def professions_list(self, request, pk=None):
        """Вложенный GET (M:N): профессии конкретного соискателя."""
        seeker = self.get_object()
        serializer = SeekerProfessionNestedSerializer(
            seeker.seeker_professions.select_related("profession").all(), many=True
        )
        return Response(
            {
                "seeker": JobSeekerSerializer(seeker).data,
                "professions": serializer.data,
            }
        )

    @action(detail=True, methods=["get"], url_path="courses")
    def courses_list(self, request, pk=None):
        """Вложенный GET (M:N): курсы переподготовки конкретного соискателя."""
        seeker = self.get_object()
        serializer = CourseEnrollmentNestedSerializer(
            seeker.course_enrollments.select_related("course__profession").all(),
            many=True,
        )
        return Response(
            {
                "seeker": JobSeekerSerializer(seeker).data,
                "courses": serializer.data,
            }
        )

    @action(detail=True, methods=["get"], url_path="matching-vacancies")
    def matching_vacancies(self, request, pk=None):
        """Подбор подходящих открытых вакансий для конкретного соискателя."""
        seeker = self.get_object()
        vacancies = find_matching_vacancies_for_seeker(seeker)
        return Response(
            {
                "seeker_id": seeker.id,
                "seeker_name": str(seeker),
                "matching_vacancies_count": len(vacancies),
                "matching_vacancies": VacancySerializer(vacancies, many=True).data,
            }
        )


class SeekerProfessionViewSet(viewsets.ModelViewSet):
    queryset = SeekerProfession.objects.select_related("seeker", "profession").all()
    serializer_class = SeekerProfessionSerializer


class ResumeViewSet(viewsets.ModelViewSet):
    queryset = Resume.objects.select_related("seeker", "desired_profession").all()
    serializer_class = ResumeSerializer


class EmployerViewSet(viewsets.ModelViewSet):
    queryset = Employer.objects.prefetch_related("vacancies__professions").all()

    def get_serializer_class(self):
        if self.action == "retrieve":
            return EmployerDetailSerializer
        return EmployerSerializer

    @action(detail=True, methods=["get"], url_path="open-vacancies")
    def open_vacancies(self, request, pk=None):
        """Вложенный GET (1:N): открытые вакансии конкретного предприятия."""
        employer = self.get_object()
        vacancies = employer.vacancies.filter(is_open=True).prefetch_related("professions")
        return Response(
            {
                "employer": EmployerSerializer(employer).data,
                "open_vacancies_count": vacancies.count(),
                "open_vacancies": VacancyShortSerializer(vacancies, many=True).data,
            }
        )


class VacancyViewSet(viewsets.ModelViewSet):
    queryset = Vacancy.objects.select_related("employer", "hired_seeker").prefetch_related(
        "professions"
    )
    serializer_class = VacancySerializer

    @action(detail=True, methods=["post"], url_path="close")
    def close_vacancy(self, request, pk=None):
        """Закрытие вакансии с указанием принятого соискателя и даты закрытия."""
        vacancy = self.get_object()
        if not vacancy.is_open:
            return Response(
                {"detail": "Вакансия уже закрыта."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = VacancyCloseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        vacancy.is_open = False
        vacancy.hired_seeker = serializer.validated_data["hired_seeker"]
        vacancy.closed_at = serializer.validated_data["closed_at"]
        vacancy.save(update_fields=["is_open", "hired_seeker", "closed_at"])
        return Response(VacancySerializer(vacancy).data, status=status.HTTP_200_OK)


class VacancyProfessionViewSet(viewsets.ModelViewSet):
    queryset = VacancyProfession.objects.select_related("vacancy", "profession").all()
    serializer_class = VacancyProfessionSerializer


class BenefitViewSet(viewsets.ModelViewSet):
    queryset = Benefit.objects.select_related("seeker").all()
    serializer_class = BenefitSerializer


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related("profession").all()
    serializer_class = CourseSerializer


class CourseEnrollmentViewSet(viewsets.ModelViewSet):
    queryset = CourseEnrollment.objects.select_related(
        "seeker", "course", "course__profession"
    ).all()
    serializer_class = CourseEnrollmentSerializer


# ============================================================================
# Аналитические запросы и отчёты (Вариант 11 — Биржа труда)
# ============================================================================


class UnmatchedSeekerProfessionsView(APIView):
    """
    Запрос 1: Выбрать профессии соискателей, которых нет в таблице «Вакансии»
    (Profession из SeekerProfession, отсутствующие в VacancyProfession).
    """

    def get(self, request):
        professions = (
            Profession.objects.filter(seeker_professions__isnull=False)
            .exclude(vacancy_professions__isnull=False)
            .distinct()
        )
        return Response(
            {
                "count": professions.count(),
                "professions": ProfessionSerializer(professions, many=True).data,
            }
        )


class AllVacancyMatchesView(APIView):
    """
    Запрос 2: Получить все возможные варианты открытых вакансий для соискателей.
    """

    def get(self, request):
        seekers = JobSeeker.objects.prefetch_related("seeker_professions__profession").all()
        results = []
        total_pairs = 0
        for seeker in seekers:
            matched = find_matching_vacancies_for_seeker(seeker)
            total_pairs += len(matched)
            results.append(
                {
                    "seeker_id": seeker.id,
                    "seeker_name": str(seeker),
                    "matching_vacancies_count": len(matched),
                    "matching_vacancies": VacancyShortSerializer(matched, many=True).data,
                }
            )
        return Response({"total_matches": total_pairs, "results": results})


class OpenVacanciesDaysView(APIView):
    """
    Запрос 3: Посчитать количество дней с момента подачи вакансии
    для незакрытых вакансий (is_open=True, текущая дата - submitted_at).
    """

    def get(self, request):
        today = timezone.localdate()
        open_vacancies = Vacancy.objects.filter(is_open=True).select_related("employer")
        data = [
            {
                "vacancy_id": v.id,
                "title": v.title,
                "employer": v.employer.name,
                "submitted_at": v.submitted_at,
                "days_open": (today - v.submitted_at).days,
            }
            for v in open_vacancies
        ]
        return Response({"as_of_date": today, "count": len(data), "vacancies": data})


class ActiveBenefitsCountView(APIView):
    """
    Запрос 4: Подсчитать количество пособий, которые выплачиваются
    в текущий момент (start_date <= текущая дата <= end_date).
    """

    def get(self, request):
        today = timezone.localdate()
        active_benefits = Benefit.objects.filter(
            start_date__lte=today, end_date__gte=today
        ).select_related("seeker")
        return Response(
            {
                "as_of_date": today,
                "active_benefits_count": active_benefits.count(),
                "benefits": BenefitSerializer(active_benefits, many=True).data,
            }
        )


class HigherEduSalaryVacanciesView(APIView):
    """
    Запрос 5: Подсчитать количество вакансий, в которых требуется высшее образование
    (required_education = 3) и зарплата от 5000 до 60000.
    """

    def get(self, request):
        qs = Vacancy.objects.filter(
            required_education=JobSeeker.EDUCATION_HIGHER,
            salary__gte=Decimal("5000.00"),
            salary__lte=Decimal("60000.00"),
        ).select_related("employer").prefetch_related("professions")
        return Response(
            {
                "count": qs.count(),
                "vacancies": VacancySerializer(qs, many=True).data,
            }
        )


class EmployerOpenVacanciesReportView(APIView):
    """
    Запрос 6 (Отчёт): Для каждого предприятия выводится список открытых вакансий
    с указанием их общего количества.
    """

    def get(self, request):
        open_vacancies_qs = Vacancy.objects.filter(is_open=True).prefetch_related(
            "professions"
        )
        employers = Employer.objects.annotate(
            open_vacancies_count=Count("vacancies", filter=Q(vacancies__is_open=True))
        ).prefetch_related(
            Prefetch("vacancies", queryset=open_vacancies_qs, to_attr="prefetched_open_vacancies")
        )

        report = [
            {
                "employer_id": emp.id,
                "employer_name": emp.name,
                "open_vacancies_count": emp.open_vacancies_count,
                "open_vacancies": VacancyShortSerializer(
                    emp.prefetched_open_vacancies, many=True
                ).data,
            }
            for emp in employers
        ]
        return Response({"employers_count": len(report), "report": report})
