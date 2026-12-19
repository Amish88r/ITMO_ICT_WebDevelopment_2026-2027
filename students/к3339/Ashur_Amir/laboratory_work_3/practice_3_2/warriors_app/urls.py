from django.urls import path

from .views import (
    ProfessionCreateView,
    SkillAPIView,
    WarriorAPIView,
    WarriorDestroyAPIView,
    WarriorDetailAPIView,
    WarriorUpdateAPIView,
    WarriorWithProfessionListAPIView,
    WarriorWithSkillsListAPIView,
)

app_name = "warriors_app"

urlpatterns = [
    path("warriors/", WarriorAPIView.as_view(), name="warrior-list"),
    path("warriors/professions/", WarriorWithProfessionListAPIView.as_view(), name="warrior-professions"),
    path("warriors/skills/", WarriorWithSkillsListAPIView.as_view(), name="warrior-skills"),
    path("warriors/<int:pk>/", WarriorDetailAPIView.as_view(), name="warrior-detail"),
    path("warriors/<int:pk>/update/", WarriorUpdateAPIView.as_view(), name="warrior-update"),
    path("warriors/<int:pk>/delete/", WarriorDestroyAPIView.as_view(), name="warrior-delete"),
    path("profession/create/", ProfessionCreateView.as_view(), name="profession-create"),
    path("skills/", SkillAPIView.as_view(), name="skill-list-create"),
    path("skills/create/", SkillAPIView.as_view(), name="skill-create"),
]
