"""
Практическая работа 3.1. Задание 1 — создание объектов через Django ORM.
Модели взяты из практики 2.1–2.3 (ЛР2): CarOwner (наследник AbstractUser), Car, Ownership, DriverLicense.
Запуск: python task1_create.py
"""
import os
from datetime import date

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'practice_3_1.settings')
django.setup()

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership  # noqa: E402

# очищаем, чтобы скрипт можно было запускать повторно (суперпользователей не трогаем)
Ownership.objects.all().delete()
DriverLicense.objects.all().delete()
Car.objects.all().delete()
CarOwner.objects.filter(is_superuser=False).delete()

# 1. 7 автовладельцев (CarOwner — пользователь, поэтому create_user)
owners_data = [
    ('ivanov', 'Иванов', 'Олег', date(1985, 3, 12)),
    ('petrov', 'Петров', 'Сергей', date(1990, 7, 1)),
    ('smirnova', 'Смирнова', 'Анна', date(1995, 11, 23)),
    ('kuznetsov', 'Кузнецов', 'Олег', date(1978, 1, 30)),
    ('popova', 'Попова', 'Мария', date(2000, 5, 5)),
    ('vasilev', 'Васильев', 'Дмитрий', date(1988, 9, 17)),
    ('novikova', 'Новикова', 'Елена', date(1992, 12, 8)),
]
owners = [
    CarOwner.objects.create_user(username=u, password='pass12345', last_name=ln, first_name=fn,
                                 birth_date=bd, passport_number=f'40{i:02d} 1234{i:02d}', nationality='РФ')
    for i, (u, ln, fn, bd) in enumerate(owners_data, start=1)
]

# 2. 6 автомобилей
cars = [
    Car.objects.create(state_number='А123ВС78', brand='Toyota', model_name='Camry', color='Красный'),
    Car.objects.create(state_number='В456ЕК78', brand='Toyota', model_name='Corolla', color='Белый'),
    Car.objects.create(state_number='Е789МН98', brand='BMW', model_name='X5', color='Чёрный'),
    Car.objects.create(state_number='К012ОР47', brand='Lada', model_name='Vesta', color='Красный'),
    Car.objects.create(state_number='М345СТ78', brand='Kia', model_name='Rio', color='Синий'),
    Car.objects.create(state_number='Н678УХ98', brand='Hyundai', model_name='Solaris', color='Серый'),
]

# 3. каждому владельцу — водительское удостоверение
license_dates = [date(2005, 4, 1), date(2009, 8, 15), date(2014, 2, 20), date(1998, 6, 10),
                 date(2019, 9, 3), date(2007, 3, 25), date(2011, 10, 14)]
for i, (owner, d) in enumerate(zip(owners, license_dates), start=1):
    DriverLicense.objects.create(owner=owner, number=f'78АА{i:06d}', type='B', issue_date=d)

# 4–5. каждому владельцу от 1 до 3 автомобилей.
# .add() с through_defaults сразу создаёт запись ассоциативной сущности «Владение» с датами
assignments = {
    0: [(0, date(2010, 5, 1), None), (4, date(2018, 3, 1), None)],
    1: [(1, date(2012, 1, 10), date(2020, 1, 10))],
    2: [(2, date(2015, 6, 6), None), (5, date(2010, 9, 9), date(2016, 9, 9)), (3, date(2021, 2, 2), None)],
    3: [(3, date(2010, 2, 14), date(2020, 12, 31))],
    4: [(1, date(2020, 2, 1), None)],
    5: [(5, date(2017, 4, 4), None), (0, date(2008, 8, 8), date(2010, 4, 30))],
    6: [(4, date(2013, 7, 7), date(2017, 12, 1))],
}
for owner_idx, items in assignments.items():
    for car_idx, start, end in items:
        owners[owner_idx].cars.add(cars[car_idx], through_defaults={'start_date': start, 'end_date': end})

# Отображение созданных объектов
print('=== Автовладельцы ===')
for o in CarOwner.objects.filter(is_superuser=False):
    print(o.id, o, o.birth_date)
print('\n=== Автомобили ===')
for c in Car.objects.all():
    print(c.id, c, c.color)
print('\n=== Удостоверения ===')
for dl in DriverLicense.objects.select_related('owner'):
    print(dl.number, dl.type, dl.issue_date, '->', dl.owner)
print('\n=== Владения ===')
for ow in Ownership.objects.select_related('owner', 'car'):
    print(ow.owner, '|', ow.car, '|', ow.start_date, '—', ow.end_date or 'по н.в.')
