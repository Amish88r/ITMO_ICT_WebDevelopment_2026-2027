# Практическая работа 3.2. Django REST Framework

Проект `practice/warriors_project`: воины, профессии и умения из методички.

## Задание 1. Скиллы через APIView

`GET /war/skills/` — список умений, `POST /war/skills/` — создание умения.

```python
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
```

## Задание 2. CRUD воинов

| Метод | URL | Что делает |
|---|---|---|
| GET | `/war/warriors/professions/` | воины с полной информацией о профессии |
| GET | `/war/warriors/skills/` | воины со скиллами и уровнем освоения |
| GET | `/war/warriors/<id>/` | воин по id с профессией и скиллами |
| DELETE | `/war/warriors/<id>/delete/` | удаление воина |
| PUT / PATCH | `/war/warriors/<id>/update/` | редактирование воина |

Скиллы берутся из промежуточной таблицы `SkillOfWarrior`, поэтому вместе с умением выводится уровень
его освоения:

```python
class SkillOfWarriorSerializer(serializers.ModelSerializer):
    skill = SkillSerializer()

    class Meta:
        model = SkillOfWarrior
        fields = ["skill", "level"]


class WarriorDetailSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer()
    skills = SkillOfWarriorSerializer(source="skillofwarrior_set", many=True, read_only=True)
    race = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession", "skills"]
```

Пример ответа `GET /war/warriors/1/`:

```json
{
  "id": 1,
  "name": "Алексей",
  "race": "student",
  "level": 3,
  "profession": {"id": 1, "title": "Backend-разработчик", "description": "Пишет API"},
  "skills": [
    {"skill": {"id": 1, "title": "Python"}, "level": 5},
    {"skill": {"id": 2, "title": "SQL"}, "level": 2}
  ]
}
```
