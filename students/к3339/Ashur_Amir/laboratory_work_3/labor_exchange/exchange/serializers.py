from rest_framework import serializers

from .models import (Benefit, Course, CourseEnrollment, Employer, JobSeeker, Profession, Resume,
                     SeekerProfession, Vacancy)


# ---------- справочник ----------

class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ['id', 'title']


# ---------- соискатель и связанные сущности ----------

class SeekerProfessionSerializer(serializers.ModelSerializer):
    """Профессия соискателя. На чтение профессия вложенная, на запись — по id."""
    profession = ProfessionSerializer(read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        queryset=Profession.objects.all(), source='profession', write_only=True)

    class Meta:
        model = SeekerProfession
        fields = ['id', 'seeker', 'profession', 'profession_id', 'rank', 'experience_years']


class ResumeSerializer(serializers.ModelSerializer):
    desired_profession_title = serializers.CharField(source='desired_profession.title', read_only=True,
                                                     default=None)

    class Meta:
        model = Resume
        fields = ['id', 'seeker', 'desired_profession', 'desired_profession_title', 'desired_salary',
                  'work_history', 'skills', 'about', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class BenefitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Benefit
        fields = ['id', 'seeker', 'base_salary', 'amount', 'start_date', 'end_date']

    def validate(self, attrs):
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and end < start:
            raise serializers.ValidationError('Дата окончания выплаты раньше даты начала.')
        return attrs


class CourseSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        queryset=Profession.objects.all(), source='profession', write_only=True)

    class Meta:
        model = Course
        fields = ['id', 'title', 'profession', 'profession_id', 'start_date', 'end_date', 'hours',
                  'awarded_rank']


class CourseEnrollmentSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = CourseEnrollment
        fields = ['id', 'seeker', 'course', 'status', 'status_display', 'received_rank']


class EnrollmentNestedSerializer(serializers.ModelSerializer):
    """Курс соискателя: сам курс вложенным объектом + статус обучения."""
    course = CourseSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = CourseEnrollment
        fields = ['id', 'course', 'status', 'status_display', 'received_rank']


class JobSeekerSerializer(serializers.ModelSerializer):
    """Список / создание / изменение соискателя."""
    education_display = serializers.CharField(source='get_education_display', read_only=True)

    class Meta:
        model = JobSeeker
        fields = ['id', 'last_name', 'first_name', 'patronymic', 'birth_date', 'passport', 'phone',
                  'email', 'address', 'education', 'education_display', 'last_salary',
                  'registration_date']


class JobSeekerDetailSerializer(JobSeekerSerializer):
    """
    Карточка соискателя со всеми вложенными объектами:
    профессии с разрядом и стажем (M:N), курсы (M:N), пособия (1:N), резюме (1:1).
    """
    professions = SeekerProfessionSerializer(source='seeker_professions', many=True, read_only=True)
    courses = EnrollmentNestedSerializer(source='enrollments', many=True, read_only=True)
    benefits = BenefitSerializer(many=True, read_only=True)
    resume = ResumeSerializer(read_only=True)

    class Meta(JobSeekerSerializer.Meta):
        fields = JobSeekerSerializer.Meta.fields + ['professions', 'courses', 'benefits', 'resume']


# ---------- работодатель и вакансии ----------

class VacancySerializer(serializers.ModelSerializer):
    """
    Вакансия. Требуемые профессии (M:N) отдаются вложенными объектами,
    а на запись принимаются списком id в поле profession_ids.
    """
    professions = ProfessionSerializer(many=True, read_only=True)
    profession_ids = serializers.PrimaryKeyRelatedField(
        queryset=Profession.objects.all(), source='professions', many=True, write_only=True)
    employer_name = serializers.CharField(source='employer.name', read_only=True)
    required_education_display = serializers.CharField(source='get_required_education_display',
                                                       read_only=True)

    class Meta:
        model = Vacancy
        fields = ['id', 'employer', 'employer_name', 'title', 'professions', 'profession_ids',
                  'required_education', 'required_education_display', 'required_experience',
                  'required_rank', 'salary', 'submitted_at', 'is_open', 'closed_at', 'hired_seeker',
                  'extra_info']
        read_only_fields = ['is_open', 'closed_at', 'hired_seeker']


class EmployerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employer
        fields = ['id', 'name', 'address', 'contact_person', 'phone', 'email']


class EmployerDetailSerializer(EmployerSerializer):
    """
    Работодатель + его вакансии (1:N), у каждой вакансии — требуемые профессии (M:N).
    Тот самый GET с вложенными объектами для обоих типов связей.
    """
    vacancies = VacancySerializer(many=True, read_only=True)

    class Meta(EmployerSerializer.Meta):
        fields = EmployerSerializer.Meta.fields + ['vacancies']


class VacancyCloseSerializer(serializers.Serializer):
    hired_seeker = serializers.PrimaryKeyRelatedField(queryset=JobSeeker.objects.all(),
                                                      required=False, allow_null=True)
