# Практическая работа №3.2 — Django REST Framework

Проект расположен в директории `practice_3_2/` (`warriors_project` / `warriors_app`).

## Реализованные эндпоинты

| Метод | URL | Описание |
|---|---|---|
| `GET` | `/war/skills/` | Просмотр всех умений (`APIView`) |
| `POST` | `/war/skills/create/` | Добавление нового умения (`APIView`) |
| `GET` | `/war/warriors/` | Базовый список всех воинов |
| `GET` | `/war/warriors/professions/` | Полная информация о всех воинах и их профессиях (в одном запросе) |
| `GET` | `/war/warriors/skills/` | Полная информация о всех воинах и их скилах (в одном запросе) |
| `GET` | `/war/warriors/<id>/` | Полная информация о воине по `id`, его профессии и скилах |
| `PUT` / `PATCH` | `/war/warriors/<id>/update/` | Редактирование информации о воине |
| `DELETE` | `/war/warriors/<id>/delete/` | Удаление воина по `id` |
| `POST` | `/war/profession/create/` | Создание профессии |

## Пример вложенного сериализатора (`warriors_app/serializers.py`)

```python
class WarriorFullSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    skill = SkillSerializer(many=True, read_only=True)
    warrior_skill = SkillOfWarriorSerializer(many=True, read_only=True)
    race = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession", "skill", "warrior_skill"]
```

## Проверка тестами

```bash
python practice_3_2/manage.py test warriors_app
# Ran 4 tests in 0.018s — OK
```
