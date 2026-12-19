from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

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


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ["id", "title"]


class SeekerProfessionNestedSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta:
        model = SeekerProfession
        fields = ["id", "profession", "rank", "experience_years"]


class SeekerProfessionSerializer(serializers.ModelSerializer):
    profession_title = serializers.CharField(source="profession.title", read_only=True)

    class Meta:
        model = SeekerProfession
        fields = ["id", "seeker", "profession", "profession_title", "rank", "experience_years"]


class BenefitSerializer(serializers.ModelSerializer):
    base_salary = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False
    )

    class Meta:
        model = Benefit
        fields = ["id", "seeker", "base_salary", "amount", "start_date", "end_date"]

    def validate(self, attrs):
        start_date = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end_date = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError(
                {"end_date": "Дата окончания пособия не может быть раньше даты начала."}
            )
        if "base_salary" not in attrs and not self.instance:
            seeker = attrs.get("seeker")
            if seeker and seeker.last_salary is not None:
                attrs["base_salary"] = seeker.last_salary
            else:
                raise serializers.ValidationError(
                    {"base_salary": "Укажите base_salary (у соискателя не задана последняя зарплата)."}
                )
        return attrs


class CourseSerializer(serializers.ModelSerializer):
    profession_title = serializers.CharField(source="profession.title", read_only=True)

    class Meta:
        model = Course
        fields = [
            "id",
            "profession",
            "profession_title",
            "title",
            "start_date",
            "end_date",
            "hours",
            "awarded_rank",
        ]

    def validate(self, attrs):
        start_date = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end_date = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError(
                {"end_date": "Дата окончания курса не может быть раньше даты начала."}
            )
        return attrs


class CourseEnrollmentNestedSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = CourseEnrollment
        fields = ["id", "course", "status", "status_display", "received_rank"]


class CourseEnrollmentSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source="course.title", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = CourseEnrollment
        fields = [
            "id",
            "seeker",
            "course",
            "course_title",
            "status",
            "status_display",
            "received_rank",
        ]

    def _sync_completed_rank(self, enrollment):
        """После окончания курса присвоенный разряд заносится в SeekerProfession."""
        if enrollment.status != CourseEnrollment.STATUS_COMPLETED:
            return
        rank = enrollment.received_rank
        if rank is None:
            rank = enrollment.course.awarded_rank
            enrollment.received_rank = rank
            enrollment.save(update_fields=["received_rank"])

        sp, created = SeekerProfession.objects.get_or_create(
            seeker=enrollment.seeker,
            profession=enrollment.course.profession,
            defaults={"rank": rank, "experience_years": 0},
        )
        if not created and (sp.rank is None or rank > sp.rank):
            sp.rank = rank
            sp.save(update_fields=["rank"])

    @transaction.atomic
    def create(self, validated_data):
        enrollment = super().create(validated_data)
        self._sync_completed_rank(enrollment)
        return enrollment

    @transaction.atomic
    def update(self, instance, validated_data):
        enrollment = super().update(instance, validated_data)
        self._sync_completed_rank(enrollment)
        return enrollment


class ResumeSerializer(serializers.ModelSerializer):
    desired_profession_title = serializers.CharField(
        source="desired_profession.title", read_only=True, default=None
    )

    class Meta:
        model = Resume
        fields = [
            "id",
            "seeker",
            "desired_profession",
            "desired_profession_title",
            "desired_salary",
            "work_history",
            "skills",
            "about",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]


class JobSeekerSerializer(serializers.ModelSerializer):
    education_display = serializers.CharField(
        source="get_education_display", read_only=True
    )

    class Meta:
        model = JobSeeker
        fields = [
            "id",
            "last_name",
            "first_name",
            "patronymic",
            "birth_date",
            "passport",
            "phone",
            "email",
            "address",
            "education",
            "education_display",
            "last_salary",
            "registration_date",
        ]


class JobSeekerDetailSerializer(JobSeekerSerializer):
    """Вложенное представление соискателя: резюме (1:1), пособия (1:N), профессии и курсы (M:N)."""

    resume = ResumeSerializer(read_only=True)
    benefits = BenefitSerializer(many=True, read_only=True)
    seeker_professions = SeekerProfessionNestedSerializer(many=True, read_only=True)
    course_enrollments = CourseEnrollmentNestedSerializer(many=True, read_only=True)

    class Meta(JobSeekerSerializer.Meta):
        fields = JobSeekerSerializer.Meta.fields + [
            "resume",
            "benefits",
            "seeker_professions",
            "course_enrollments",
        ]


class VacancyShortSerializer(serializers.ModelSerializer):
    required_education_display = serializers.CharField(
        source="get_required_education_display", read_only=True
    )
    professions = ProfessionSerializer(many=True, read_only=True)

    class Meta:
        model = Vacancy
        fields = [
            "id",
            "title",
            "required_education",
            "required_education_display",
            "required_experience",
            "required_rank",
            "salary",
            "submitted_at",
            "is_open",
            "professions",
        ]


class EmployerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employer
        fields = ["id", "name", "address", "contact_person", "phone", "email"]


class EmployerDetailSerializer(EmployerSerializer):
    """Вложенное представление работодателя с его открытыми вакансиями (1:N)."""

    open_vacancies = serializers.SerializerMethodField()
    open_vacancies_count = serializers.SerializerMethodField()

    class Meta(EmployerSerializer.Meta):
        fields = EmployerSerializer.Meta.fields + [
            "open_vacancies_count",
            "open_vacancies",
        ]

    def get_open_vacancies(self, obj):
        qs = obj.vacancies.filter(is_open=True).prefetch_related("professions")
        return VacancyShortSerializer(qs, many=True).data

    def get_open_vacancies_count(self, obj):
        return obj.vacancies.filter(is_open=True).count()


class VacancyProfessionSerializer(serializers.ModelSerializer):
    profession_title = serializers.CharField(source="profession.title", read_only=True)

    class Meta:
        model = VacancyProfession
        fields = ["id", "vacancy", "profession", "profession_title"]


class VacancySerializer(serializers.ModelSerializer):
    """Сериализатор вакансии с вложенными требуемыми профессиями (M:N) и работодателем."""

    employer_name = serializers.CharField(source="employer.name", read_only=True)
    required_education_display = serializers.CharField(
        source="get_required_education_display", read_only=True
    )
    professions = ProfessionSerializer(many=True, read_only=True)
    profession_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Profession.objects.all(),
        write_only=True,
        required=False,
    )

    class Meta:
        model = Vacancy
        fields = [
            "id",
            "employer",
            "employer_name",
            "hired_seeker",
            "title",
            "required_education",
            "required_education_display",
            "required_experience",
            "required_rank",
            "salary",
            "submitted_at",
            "is_open",
            "closed_at",
            "extra_info",
            "professions",
            "profession_ids",
        ]

    def validate(self, attrs):
        is_open = attrs.get("is_open", getattr(self.instance, "is_open", True))
        closed_at = attrs.get("closed_at", getattr(self.instance, "closed_at", None))
        hired_seeker = attrs.get(
            "hired_seeker", getattr(self.instance, "hired_seeker", None)
        )
        if is_open and (closed_at is not None or hired_seeker is not None):
            raise serializers.ValidationError(
                "Для открытой вакансии поля closed_at и hired_seeker должны быть пустыми."
            )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        profession_ids = validated_data.pop("profession_ids", [])
        vacancy = super().create(validated_data)
        for prof in profession_ids:
            VacancyProfession.objects.get_or_create(vacancy=vacancy, profession=prof)
        return vacancy

    @transaction.atomic
    def update(self, instance, validated_data):
        profession_ids = validated_data.pop("profession_ids", None)
        vacancy = super().update(instance, validated_data)
        if profession_ids is not None:
            VacancyProfession.objects.filter(vacancy=vacancy).delete()
            for prof in profession_ids:
                VacancyProfession.objects.get_or_create(vacancy=vacancy, profession=prof)
        return vacancy


class VacancyCloseSerializer(serializers.Serializer):
    hired_seeker = serializers.PrimaryKeyRelatedField(queryset=JobSeeker.objects.all())
    closed_at = serializers.DateField(required=False, default=timezone.localdate)
