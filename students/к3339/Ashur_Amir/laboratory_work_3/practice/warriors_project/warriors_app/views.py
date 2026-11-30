from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, Warrior
from .serializers import (
    ProfessionCreateSerializer,
    ProfessionSerializer,
    SkillCreateSerializer,
    SkillSerializer,
    WarriorDetailSerializer,
    WarriorProfessionSerializer,
    WarriorSerializer,
    WarriorSkillSerializer,
    WarriorUpdateSerializer,
)


# ---------- Примеры из туториала ----------

class WarriorAPIView(APIView):
    def get(self, request):
        warriors = Warrior.objects.all()
        serializer = WarriorSerializer(warriors, many=True)
        return Response({"Warriors": serializer.data})


class ProfessionCreateView(APIView):
    def post(self, request):
        profession = request.data.get("profession")
        serializer = ProfessionCreateSerializer(data=profession)
        if serializer.is_valid(raise_exception=True):
            profession_saved = serializer.save()
        return Response({"Success": "Profession '{}' created successfully.".format(profession_saved.title)})


class WarriorListAPIView(generics.ListAPIView):
    serializer_class = WarriorSerializer
    queryset = Warrior.objects.all()


class ProfessionCreateAPIView(generics.CreateAPIView):
    serializer_class = ProfessionSerializer
    queryset = Profession.objects.all()


# ---------- Задание 1: скиллы через APIView ----------

class SkillAPIView(APIView):
    def get(self, request):
        skills = Skill.objects.all()
        serializer = SkillSerializer(skills, many=True)
        return Response({"Skills": serializer.data})

    def post(self, request):
        skill = request.data.get("skill")
        serializer = SkillCreateSerializer(data=skill)
        if serializer.is_valid(raise_exception=True):
            skill_saved = serializer.save()
        return Response({"Success": "Skill '{}' created successfully.".format(skill_saved.title)})


# ---------- Задание 2: CRUD воинов ----------

class WarriorProfessionListAPIView(generics.ListAPIView):
    """2.1 Все воины с профессиями"""
    serializer_class = WarriorProfessionSerializer
    queryset = Warrior.objects.select_related("profession")


class WarriorSkillListAPIView(generics.ListAPIView):
    """2.2 Все воины со скиллами"""
    serializer_class = WarriorSkillSerializer
    queryset = Warrior.objects.prefetch_related("skillofwarrior_set__skill")


class WarriorDetailAPIView(generics.RetrieveAPIView):
    """2.3 Воин по id с профессией и скиллами"""
    serializer_class = WarriorDetailSerializer
    queryset = Warrior.objects.select_related("profession").prefetch_related("skillofwarrior_set__skill")


class WarriorDeleteAPIView(generics.DestroyAPIView):
    """2.4 Удаление воина по id"""
    queryset = Warrior.objects.all()


class WarriorUpdateAPIView(generics.UpdateAPIView):
    """2.5 Редактирование воина (PUT — целиком, PATCH — частично)"""
    serializer_class = WarriorUpdateSerializer
    queryset = Warrior.objects.all()
