# Практическая работа №3.1 — Django ORM, запросы, агрегация и аннотация

Проект расположен в директории `practice_3_1/`.

## Модели данных (`practice_3_1/cars/models.py`)

Реализованы 4 модели (`Car`, `CarOwner`, `DriverLicense`, `Ownership`) с использованием `related_name` (`licenses`, `ownerships`, `owners`) и связью многие-ко-многим `CarOwner.cars` через промежуточную таблицу `Ownership`.

## Выполненные задания (`practice_3_1/queries.py`)

### Задание 1 — Создание объектов

Созданы 6 автовладельцев, 6 автомобилей, каждому автовладельцу назначено водительское удостоверение и от 1 до 3 автомобилей с заполнением дат владения в `Ownership`.

### Задание 2 — Запросы на фильтрацию

```python
# 1. Все машины марки Toyota
Car.objects.filter(brand="Toyota")

# 2. Все водители с именем Олег
CarOwner.objects.filter(first_name="Олег")

# 3. Удостоверение случайного владельца по его id
owner_id = CarOwner.objects.first().id
DriverLicense.objects.get(owner_id=owner_id)

# 4. Все владельцы красных машин
CarOwner.objects.filter(cars__color="Красный").distinct()

# 5. Владельцы, у которых год начала владения машиной — 2010
CarOwner.objects.filter(ownerships__start_date__year=2010).distinct()
```

### Задание 3 — Агрегация, аннотация, группировка и сортировка

```python
# 1. Дата выдачи самого старшего ВУ
DriverLicense.objects.aggregate(oldest_issue_date=Min("issue_date"))

# 2. Самая поздняя дата начала владения Toyota Camry
Ownership.objects.filter(car__model="Camry").aggregate(latest_start_date=Max("start_date"))

# 3. Количество машин для каждого водителя
CarOwner.objects.annotate(cars_count=Count("cars", distinct=True))

# 4. Количество машин каждой марки
Car.objects.values("brand").annotate(count=Count("id"))

# 5. Сортировка всех автовладельцев по дате выдачи ВУ
CarOwner.objects.all().order_by("licenses__issue_date").distinct()
```

## Результат запуска `python practice_3_1/queries.py`

```text
1. Машины марки Toyota: [<Car: Toyota Camry (А123ВС78, Красный)>, <Car: Toyota RAV4 (В456ЕК78, Белый)>, <Car: Toyota Corolla (Н987УХ78, Серый)>]
2. Водители с именем Олег: [<CarOwner: Иванов Олег>, <CarOwner: Смирнов Олег>]
3. Удостоверение владельца id=1 (Иванов Олег): ВУ 7801123456 (B) — Иванов Олег
4. Владельцы красных машин: [<CarOwner: Иванов Олег>, <CarOwner: Сидорова Анна>, <CarOwner: Смирнов Олег>, <CarOwner: Волков Алексей>]
5. Владельцы с началом владения в 2010 году: [<CarOwner: Иванов Олег>, <CarOwner: Смирнов Олег>]

1. Дата выдачи самого старшего ВУ: {'oldest_issue_date': datetime.date(1998, 11, 1)}
2. Самая поздняя дата начала владения Toyota Camry: {'latest_start_date': datetime.date(2015, 6, 10)}
3. Количество машин для каждого водителя:
   Иванов Олег: 2 | Петров Дмитрий: 1 | Сидорова Анна: 2 | Смирнов Олег: 3 | Кузнецова Мария: 1 | Волков Алексей: 2
4. Количество машин каждой марки: [{'brand': 'BMW', 'count': 1}, {'brand': 'Kia', 'count': 1}, {'brand': 'Lada', 'count': 1}, {'brand': 'Toyota', 'count': 3}]
```
