from django.contrib import admin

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

admin.site.register(Profession)
admin.site.register(JobSeeker)
admin.site.register(SeekerProfession)
admin.site.register(Resume)
admin.site.register(Employer)
admin.site.register(Vacancy)
admin.site.register(VacancyProfession)
admin.site.register(Benefit)
admin.site.register(Course)
admin.site.register(CourseEnrollment)
