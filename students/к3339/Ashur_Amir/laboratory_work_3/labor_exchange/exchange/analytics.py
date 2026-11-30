"""Аналитические запросы варианта 11 «Биржа труда»."""
from datetime import date

from django.db.models import Avg, Count, DateField, DurationField, ExpressionWrapper, F, Prefetch, Q, Sum, Value

from .models import Benefit, Education, Employer, JobSeeker, Profession, Vacancy


def professions_without_vacancies():
    """1. Профессии соискателей, которых нет в таблице «Вакансии»."""
    return (Profession.objects
            .filter(seekers__isnull=False)      # есть хотя бы у одного соискателя
            .exclude(vacancies__isnull=False)   # и не требуется ни в одной вакансии
            .annotate(seekers_count=Count('seekers', distinct=True))
            .order_by('title'))


def matching_vacancies_q(seeker):
    """
    Условие подбора вакансий для соискателя: вакансия открыта, образование соискателя
    не ниже требуемого, и хотя бы одна его профессия есть в вакансии со стажем и разрядом
    не ниже требуемых.
    """
    by_profession = Q(pk__in=[])  # пустое условие: нет профессий — нет вакансий
    for sp in seeker.seeker_professions.all():
        cond = Q(professions=sp.profession_id, required_experience__lte=sp.experience_years)
        cond &= Q(required_rank__isnull=True) | Q(required_rank__lte=sp.rank or 0)
        by_profession |= cond
    return Q(is_open=True, required_education__lte=seeker.education) & by_profession


def matching_vacancies(seeker):
    return (Vacancy.objects.filter(matching_vacancies_q(seeker)).distinct()
            .select_related('employer').prefetch_related('professions'))


def all_matching_vacancies():
    """2. Все возможные варианты вакансий для соискателей."""
    seekers = JobSeeker.objects.prefetch_related('seeker_professions')
    return [(s, list(matching_vacancies(s))) for s in seekers]


def open_vacancies_with_days(today=None):
    """3. Количество дней с момента подачи для незакрытых вакансий (считается в СУБД)."""
    today = today or date.today()
    return (Vacancy.objects.filter(is_open=True)
            .annotate(days_open=ExpressionWrapper(Value(today, output_field=DateField()) - F('submitted_at'),
                                                  output_field=DurationField()))
            .select_related('employer')
            .order_by('submitted_at'))


def active_benefits(on_date=None):
    """4. Пособия, которые выплачиваются на дату (по умолчанию — сегодня)."""
    on_date = on_date or date.today()
    qs = Benefit.objects.filter(start_date__lte=on_date, end_date__gte=on_date).select_related('seeker')
    return qs, qs.aggregate(count=Count('id'), total_amount=Sum('amount'))


def higher_education_vacancies(min_salary=5000, max_salary=60000):
    """5. Вакансии, где требуется высшее образование и зарплата в диапазоне."""
    qs = (Vacancy.objects
          .filter(required_education=Education.HIGHER, salary__gte=min_salary, salary__lte=max_salary)
          .select_related('employer'))
    return qs, qs.aggregate(count=Count('id'), avg_salary=Avg('salary'))


def open_vacancies_report():
    """
    Отчёт: для каждого предприятия — список открытых вакансий и их количество,
    плюс итог по всем предприятиям.
    """
    open_qs = Vacancy.objects.filter(is_open=True).prefetch_related('professions').order_by('submitted_at')
    employers = (Employer.objects
                 .annotate(open_count=Count('vacancies', filter=Q(vacancies__is_open=True)))
                 .prefetch_related(Prefetch('vacancies', queryset=open_qs, to_attr='open_vacancies'))
                 .order_by('name'))
    total = Vacancy.objects.filter(is_open=True).count()
    return employers, total
