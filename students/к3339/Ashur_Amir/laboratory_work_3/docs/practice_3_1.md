# Практическая работа 3.1. Django ORM

Работа выполняется на моделях автовладельцев из практик 2.1–2.3 (ЛР2): `CarOwner` наследуется от
`AbstractUser`, автомобили связаны с владельцами через ассоциативную сущность `Ownership`.

```python
class Car(models.Model):
    ...
    owners = models.ManyToManyField(settings.AUTH_USER_MODEL, through='Ownership',
                                    related_name='cars', verbose_name='Владельцы')


class Ownership(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ownerships')
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='ownerships')
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания', null=True, blank=True)


class DriverLicense(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='licenses')
    ...
```

Скрипты лежат в `practice/practice_3_1/`:

```bash
python manage.py migrate
python task1_create.py      # задание 1
python task2_3_queries.py   # задания 2 и 3
```

## Задание 1. Создание объектов

Создано 7 автовладельцев, 6 автомобилей, по одному удостоверению каждому владельцу и от 1 до 3
автомобилей на владельца. Автомобили назначаются через `.add()`; параметр `through_defaults` сразу
заполняет ассоциативную сущность «Владение» датами:

```python
owners[0].cars.add(cars[0], through_defaults={'start_date': date(2010, 5, 1), 'end_date': None})
```

Фрагмент вывода:

```
=== Автовладельцы ===
1 Иванов Олег 1985-03-12
2 Петров Сергей 1990-07-01
3 Смирнова Анна 1995-11-23
4 Кузнецов Олег 1978-01-30
5 Попова Мария 2000-05-05
6 Васильев Дмитрий 1988-09-17
7 Новикова Елена 1992-12-08

...
=== Владения ===
Иванов Олег | Toyota Camry (А123ВС78) | 2010-05-01 — по н.в.
Иванов Олег | Kia Rio (М345СТ78) | 2018-03-01 — по н.в.
Петров Сергей | Toyota Corolla (В456ЕК78) | 2012-01-10 — 2020-01-10
Смирнова Анна | BMW X5 (Е789МН98) | 2015-06-06 — по н.в.
Смирнова Анна | Hyundai Solaris (Н678УХ98) | 2010-09-09 — 2016-09-09
...
```

## Задания 2 и 3. Фильтрация, агрегация, аннотация

```python
owners = CarOwner.objects.filter(is_superuser=False)

print('===== Задание 2. Фильтрация =====')

# 2.1 Все автомобили марки Toyota
print('\n2.1 Автомобили Toyota:', list(Car.objects.filter(brand='Toyota')))

# 2.2 Все водители с именем Олег
print('2.2 Водители по имени Олег:', list(owners.filter(first_name='Олег')))

# 2.3 Случайный владелец -> его id -> удостоверение по id владельца
owner_id = random.choice(list(owners.values_list('id', flat=True)))
print(f'2.3 Владелец id={owner_id}, удостоверение:', DriverLicense.objects.get(owner_id=owner_id))

# 2.4 Владельцы красных машин (related_name 'cars' у Car.owners)
print('2.4 Владельцы красных машин:', list(owners.filter(cars__color='Красный').distinct()))

# 2.5 Владельцы, у которых год начала владения — 2010 (related_name 'ownerships')
print('2.5 Начали владеть в 2010 году:', list(owners.filter(ownerships__start_date__year=2010).distinct()))

print('\n===== Задание 3. Агрегация и аннотация =====')

# 3.1 Дата выдачи самого старшего удостоверения
print('\n3.1 Самое старое удостоверение выдано:',
      DriverLicense.objects.aggregate(oldest=Min('issue_date'))['oldest'])

# 3.2 Самая поздняя дата владения автомобилем модели Camry
print('3.2 Последняя дата начала владения Camry:',
      Ownership.objects.filter(car__model_name='Camry').aggregate(latest=Max('start_date'))['latest'])

# 3.3 Количество машин у каждого водителя
print('3.3 Машин у каждого водителя:')
for o in owners.annotate(cars_count=Count('cars')):
    print(f'    {o}: {o.cars_count}')

# 3.4 Количество автомобилей каждой марки
print('3.4 Машин каждой марки:')
for row in Car.objects.values('brand').annotate(total=Count('id')).order_by('brand'):
    print(f"    {row['brand']}: {row['total']}")

# 3.5 Автовладельцы, отсортированные по дате выдачи удостоверения (без дублей)
print('3.5 Владельцы по дате выдачи удостоверения:')
for o in owners.annotate(first_issue=Min('licenses__issue_date')).order_by('first_issue'):
    print(f'    {o}: {o.first_issue}')
```

Результат:

```
===== Задание 2. Фильтрация =====

2.1 Автомобили Toyota: [<Car: Toyota Camry (А123ВС78)>, <Car: Toyota Corolla (В456ЕК78)>]
2.2 Водители по имени Олег: [<CarOwner: Иванов Олег>, <CarOwner: Кузнецов Олег>]
2.3 Владелец id=3, удостоверение: 78АА000003 (B)
2.4 Владельцы красных машин: [<CarOwner: Иванов Олег>, <CarOwner: Смирнова Анна>, <CarOwner: Кузнецов Олег>, <CarOwner: Васильев Дмитрий>]
2.5 Начали владеть в 2010 году: [<CarOwner: Иванов Олег>, <CarOwner: Смирнова Анна>, <CarOwner: Кузнецов Олег>]

===== Задание 3. Агрегация и аннотация =====

3.1 Самое старое удостоверение выдано: 1998-06-10
3.2 Последняя дата начала владения Camry: 2010-05-01
3.3 Машин у каждого водителя:
    Иванов Олег: 2
    Петров Сергей: 1
    Смирнова Анна: 3
    Кузнецов Олег: 1
    Попова Мария: 1
    Васильев Дмитрий: 2
    Новикова Елена: 1
3.4 Машин каждой марки:
    BMW: 1
    Hyundai: 1
    Kia: 1
    Lada: 1
    Toyota: 2
3.5 Владельцы по дате выдачи удостоверения:
    Кузнецов Олег: 1998-06-10
    Иванов Олег: 2005-04-01
    Васильев Дмитрий: 2007-03-25
    Петров Сергей: 2009-08-15
    Новикова Елена: 2011-10-14
    Смирнова Анна: 2014-02-20
    Попова Мария: 2019-09-03
```
