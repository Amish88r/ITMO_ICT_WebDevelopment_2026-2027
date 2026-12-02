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
        validators = []

    def validate(self, attrs):
        seeker = attrs.get('seeker', getattr(self.instance, 'seeker', None))
        profession = attrs.get('profession', getattr(self.instance, 'profession', None))
        if seeker and profession:
            qs = SeekerProfession.objects.filter(seeker=seeker, profession=profession)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {'non_field_errors': ['Эта профессия уже добавлена данному соискателю.']}
                )
        return attrs


class ResumeSerializer(serializers.ModelSerializer):
    desired_profession_title = serializers.CharField(source='desired_profession.title', read_only=True,
                                                     default=None)

    class Meta:
        model = Resume
        fields = ['id', 'seeker', 'desired_profession', 'desired_profession_title', 'desired_salary',
                  'work_history', 'skills', 'about', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

    def validate_seeker(self, value):
        qs = Resume.objects.filter(seeker=value)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError('У этого соискателя уже есть резюме.')
        return value

    def validate_desired_salary(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError('Желаемая зарплата не может быть отрицательной.')
        return value


class BenefitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Benefit
        fields = ['id', 'seeker', 'base_salary', 'amount', 'start_date', 'end_date']

    def validate(self, attrs):
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and end < start:
            raise serializers.ValidationError('Дата окончания выплаты раньше даты начала.')
        for field_name, label in (('base_salary', 'Зарплата-основание'), ('amount', 'Размер пособия')):
            val = attrs.get(field_name)
            if val is not None and val < 0:
                raise serializers.ValidationError({field_name: f'{label} не может быть отрицательной.'})
        return attrs


class CourseSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        queryset=Profession.objects.all(), source='profession', write_only=True)

    class Meta:
        model = Course
        fields = ['id', 'title', 'profession', 'profession_id', 'start_date', 'end_date', 'hours',
                  'awarded_rank']

    def validate_hours(self, value):
        if value <= 0:
            raise serializers.ValidationError('Количество часов должно быть больше 0.')
        return value

    def validate(self, attrs):
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and end < start:
            raise serializers.ValidationError('Дата окончания курса раньше даты начала.')
        return attrs


class CourseEnrollmentSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = CourseEnrollment
        fields = ['id', 'seeker', 'course', 'status', 'status_display', 'received_rank']
        read_only_fields = ['received_rank']
        validators = []

    def validate(self, attrs):
        seeker = attrs.get('seeker', getattr(self.instance, 'seeker', None))
        course = attrs.get('course', getattr(self.instance, 'course', None))
        if seeker and course:
            qs = CourseEnrollment.objects.filter(seeker=seeker, course=course)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {'non_field_errors': ['Соискатель уже записан на этот курс.']}
                )

        new_status = attrs.get('status')
        current_status = getattr(self.instance, 'status', None)
        if new_status == CourseEnrollment.Status.COMPLETED and current_status != CourseEnrollment.Status.COMPLETED:
            raise serializers.ValidationError({
                'status': 'Для завершения курса и присвоения разряда используйте POST /api/enrollments/<id>/complete/.',
            })
        if (self.instance is not None
                and current_status == CourseEnrollment.Status.COMPLETED
                and new_status is not None
                and new_status != CourseEnrollment.Status.COMPLETED):
            raise serializers.ValidationError({
                'status': 'Нельзя изменить статус уже оконченного курса.',
            })
        return attrs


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

    def validate_last_salary(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError('Последняя зарплата не может быть отрицательной.')
        return value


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
        queryset=Profession.objects.all(), source='professions', many=True, allow_empty=False, write_only=True)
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

    def validate_salary(self, value):
        if value < 0:
            raise serializers.ValidationError('Зарплата не может быть отрицательной.')
        return value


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
