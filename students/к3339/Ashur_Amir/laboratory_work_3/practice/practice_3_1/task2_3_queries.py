"""
Практическая работа 3.1. Задания 2 и 3 — фильтрация, агрегация и аннотация.
Запуск: python task2_3_queries.py
"""
import os
import random

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'practice_3_1.settings')
django.setup()

from django.db.models import Count, Max, Min  # noqa: E402

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership  # noqa: E402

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
