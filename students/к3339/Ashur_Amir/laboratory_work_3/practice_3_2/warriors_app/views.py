from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, Warrior
from .serializers import (
    ProfessionSerializer,
    SkillSerializer,
    WarriorFullSerializer,
    WarriorSerializer,
    WarriorWithProfessionSerializer,
    WarriorWithSkillsSerializer,
)


class WarriorAPIView(APIView):
    def get(self, request):
        warriors = Warrior.objects.all()
        serializer = WarriorSerializer(warriors, many=True)
        return Response({"Warriors": serializer.data})


class ProfessionCreateView(APIView):
    def post(self, request):
        profession = request.data.get("profession", request.data)
        serializer = ProfessionSerializer(data=profession)
        serializer.is_valid(raise_exception=True)
        profession_saved = serializer.save()
        return Response(
            {"Success": f"Profession '{profession_saved.title}' created successfully."},
            status=status.HTTP_201_CREATED,
        )


# Практическое задание 1: эндпоинты для добавления и просмотра скилов через APIView
class SkillAPIView(APIView):
    def get(self, request):
        skills = Skill.objects.all()
        serializer = SkillSerializer(skills, many=True)
        return Response({"Skills": serializer.data})

    def post(self, request):
        skill_data = request.data.get("skill", request.data)
        serializer = SkillSerializer(data=skill_data)
        serializer.is_valid(raise_exception=True)
        skill_saved = serializer.save()
        return Response(
            {"Success": f"Skill '{skill_saved.title}' created successfully.", "id": skill_saved.id},
            status=status.HTTP_201_CREATED,
        )


# Практическое задание 2: CRUD-эндпоинты для воинов
class WarriorWithProfessionListAPIView(generics.ListAPIView):
    """Вывод полной информации о всех воинах и их профессиях (в одном запросе)."""

    serializer_class = WarriorWithProfessionSerializer
    queryset = Warrior.objects.select_related("profession").all()


class WarriorWithSkillsListAPIView(generics.ListAPIView):
    """Вывод полной информации о всех воинах и их скилах (в одном запросе)."""

    serializer_class = WarriorWithSkillsSerializer
    queryset = Warrior.objects.prefetch_related("skill", "warrior_skill__skill").all()


class WarriorDetailAPIView(generics.RetrieveAPIView):
    """Вывод полной информации о воине (по id), его профессии и скилах."""

    serializer_class = WarriorFullSerializer
    queryset = Warrior.objects.select_related("profession").prefetch_related(
        "skill", "warrior_skill__skill"
    )


class WarriorUpdateAPIView(generics.UpdateAPIView):
    """Редактирование информации о воине."""

    serializer_class = WarriorSerializer
    queryset = Warrior.objects.all()


class WarriorDestroyAPIView(generics.DestroyAPIView):
    """Удаление воина по id."""

    serializer_class = WarriorSerializer
    queryset = Warrior.objects.all()
