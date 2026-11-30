from rest_framework import serializers

from .models import Profession, Skill, SkillOfWarrior, Warrior


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = "__all__"


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ["id", "title", "description"]


class ProfessionCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=120)
    description = serializers.CharField()

    def create(self, validated_data):
        return Profession.objects.create(**validated_data)


# ---------- Задание 1: скиллы ----------

class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "title"]


class SkillCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=120)

    def create(self, validated_data):
        return Skill.objects.create(**validated_data)


# ---------- Задание 2: воины ----------

class SkillOfWarriorSerializer(serializers.ModelSerializer):
    """Скилл воина вместе с уровнем освоения (из промежуточной таблицы)"""
    skill = SkillSerializer()

    class Meta:
        model = SkillOfWarrior
        fields = ["skill", "level"]


class WarriorProfessionSerializer(serializers.ModelSerializer):
    """2.1 Воин + полная информация о профессии"""
    profession = ProfessionSerializer()
    race = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession"]


class WarriorSkillSerializer(serializers.ModelSerializer):
    """2.2 Воин + полная информация о скиллах (с уровнем освоения)"""
    skills = SkillOfWarriorSerializer(source="skillofwarrior_set", many=True, read_only=True)
    race = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "skills"]


class WarriorDetailSerializer(serializers.ModelSerializer):
    """2.3 Воин по id + профессия + скиллы"""
    profession = ProfessionSerializer()
    skills = SkillOfWarriorSerializer(source="skillofwarrior_set", many=True, read_only=True)
    race = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession", "skills"]


class WarriorUpdateSerializer(serializers.ModelSerializer):
    """2.5 Редактирование воина (профессия передаётся по id)"""

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession"]
