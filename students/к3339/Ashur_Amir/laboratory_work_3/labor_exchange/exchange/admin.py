from django.contrib import admin

from .models import (Benefit, Course, CourseEnrollment, Employer, JobSeeker, Profession, Resume,
                     SeekerProfession, Vacancy)


class SeekerProfessionInline(admin.TabularInline):
    model = SeekerProfession
    extra = 0


class EnrollmentInline(admin.TabularInline):
    model = CourseEnrollment
    extra = 0


class BenefitInline(admin.TabularInline):
    model = Benefit
    extra = 0


@admin.register(JobSeeker)
class JobSeekerAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'education', 'registration_date')
    search_fields = ('last_name', 'first_name', 'passport')
    list_filter = ('education',)
    inlines = [SeekerProfessionInline, BenefitInline, EnrollmentInline]


@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = ('title', 'employer', 'salary', 'required_education', 'submitted_at', 'is_open')
    list_filter = ('is_open', 'required_education', 'employer')
    filter_horizontal = ('professions',)


@admin.register(Employer)
class EmployerAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_person', 'phone')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'profession', 'start_date', 'end_date', 'awarded_rank')


admin.site.register([Profession, Resume, Benefit, SeekerProfession, CourseEnrollment])
