"""
Практическое занятие №3.1 — Задания 1, 2, 3.
Запуск: python queries.py (предварительно выполнить migrate).
"""

import os
import sys
from datetime import date

import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "car_project.settings")
django.setup()

from django.db.models import Count, Max, Min
from cars.models import Car, CarOwner, DriverLicense, Ownership


def run_task_1():
    print("=" * 60)
    print("ПРАКТИЧЕСКОЕ ЗАДАНИЕ 1: Создание объектов")
    print("=" * 60)

    # Очистка для воспроизводимого запуска
    Ownership.objects.all().delete()
    DriverLicense.objects.all().delete()
    CarOwner.objects.all().delete()
    Car.objects.all().delete()

    # 6 автовладельцев
    owners_data = [
        ("Иванов", "Олег", date(1985, 3, 14)),
        ("Петров", "Дмитрий", date(1990, 7, 22)),
        ("Сидорова", "Анна", date(1992, 11, 5)),
        ("Смирнов", "Олег", date(1978, 1, 30)),
        ("Кузнецова", "Мария", date(1995, 6, 18)),
        ("Волков", "Алексей", date(1988, 9, 9)),
    ]
    owners = [
        CarOwner.objects.create(last_name=ln, first_name=fn, birth_date=bd)
        for ln, fn, bd in owners_data
    ]

    # 6 автомобилей
    cars_data = [
        ("А123ВС78", "Toyota", "Camry", "Красный"),
        ("В456ЕК78", "Toyota", "RAV4", "Белый"),
        ("Е789МН78", "BMW", "X5", "Чёрный"),
        ("К321ОР78", "Lada", "Vesta", "Красный"),
        ("М654СТ78", "Kia", "Rio", "Синий"),
        ("Н987УХ78", "Toyota", "Corolla", "Серый"),
    ]
    cars = [
        Car.objects.create(state_number=num, brand=b, model=m, color=c)
        for num, b, m, c in cars_data
    ]

    # Каждому автовладельцу назначаем водительское удостоверение
    licenses_data = [
        (owners[0], "7801123456", "B", date(2005, 5, 10)),
        (owners[1], "7802234567", "B,C", date(2010, 8, 15)),
        (owners[2], "7803345678", "B", date(2014, 4, 20)),
        (owners[3], "7804456789", "A,B,C", date(1998, 11, 1)),
        (owners[4], "7805567890", "B", date(2016, 2, 12)),
        (owners[5], "7806678901", "B,D", date(2009, 9, 25)),
    ]
    for owner, num, ltype, issued in licenses_data:
        DriverLicense.objects.create(
            owner=owner, license_number=num, license_type=ltype, issue_date=issued
        )

    # Каждому автовладельцу назначаем от 1 до 3 автомобилей через Ownership
    ownerships_data = [
        (owners[0], cars[0], date(2010, 6, 1), date(2015, 5, 31)),
        (owners[0], cars[2], date(2016, 1, 15), None),
        (owners[1], cars[1], date(2012, 3, 10), None),
        (owners[2], cars[3], date(2015, 7, 20), date(2019, 8, 1)),
        (owners[2], cars[4], date(2019, 9, 1), None),
        (owners[3], cars[0], date(2015, 6, 10), None),
        (owners[3], cars[5], date(2010, 4, 12), date(2018, 12, 31)),
        (owners[3], cars[1], date(2008, 2, 5), date(2011, 12, 1)),
        (owners[4], cars[4], date(2017, 10, 1), None),
        (owners[5], cars[5], date(2020, 5, 18), None),
        (owners[5], cars[3], date(2021, 11, 3), None),
    ]
    for owner, car, start_d, end_d in ownerships_data:
        Ownership.objects.create(
            owner=owner, car=car, start_date=start_d, end_date=end_d
        )

    print("Автовладельцы:", list(CarOwner.objects.all()))
    print("Автомобили:", list(Car.objects.all()))
    print("Удостоверения:", list(DriverLicense.objects.all()))
    print("Владения:", list(Ownership.objects.all()))


def run_task_2():
    print("\n" + "=" * 60)
    print("ПРАКТИЧЕСКОЕ ЗАДАНИЕ 2: Запросы на фильтрацию")
    print("=" * 60)

    # 1. Все машины марки Toyota
    toyota_cars = Car.objects.filter(brand="Toyota")
    print("1. Машины марки Toyota:", list(toyota_cars))

    # 2. Все водители с именем Олег
    olegs = CarOwner.objects.filter(first_name="Олег")
    print("2. Водители с именем Олег:", list(olegs))

    # 3. Случайный владелец -> id -> экземпляр удостоверения по id владельца
    random_owner = CarOwner.objects.first()
    owner_id = random_owner.id
    owner_license = DriverLicense.objects.get(owner_id=owner_id)
    print(f"3. Удостоверение владельца id={owner_id} ({random_owner}):", owner_license)

    # 4. Все владельцы красных машин
    red_car_owners = CarOwner.objects.filter(cars__color="Красный").distinct()
    print("4. Владельцы красных машин:", list(red_car_owners))

    # 5. Все владельцы, чей год владения машиной начинается с 2010
    owners_2010 = CarOwner.objects.filter(
        ownerships__start_date__year=2010
    ).distinct()
    print("5. Владельцы с началом владения в 2010 году:", list(owners_2010))


def run_task_3():
    print("\n" + "=" * 60)
    print("ПРАКТИЧЕСКОЕ ЗАДАНИЕ 3: Агрегация и аннотация")
    print("=" * 60)

    # 1. Дата выдачи самого старшего водительского удостоверения
    oldest_license = DriverLicense.objects.aggregate(oldest_issue_date=Min("issue_date"))
    print("1. Дата выдачи самого старшего ВУ:", oldest_license)

    # 2. Самая поздняя дата владения машиной модели Camry
    latest_camry = Ownership.objects.filter(car__model="Camry").aggregate(
        latest_start_date=Max("start_date")
    )
    print("2. Самая поздняя дата начала владения Toyota Camry:", latest_camry)

    # 3. Количество машин для каждого водителя
    cars_per_owner = CarOwner.objects.annotate(cars_count=Count("cars", distinct=True))
    print("3. Количество машин для каждого водителя:")
    for o in cars_per_owner:
        print(f"   {o}: {o.cars_count}")

    # 4. Количество машин каждой марки
    cars_per_brand = Car.objects.values("brand").annotate(count=Count("id"))
    print("4. Количество машин каждой марки:", list(cars_per_brand))

    # 5. Сортировка всех автовладельцев по дате выдачи удостоверения
    sorted_owners = (
        CarOwner.objects.all()
        .order_by("licenses__issue_date")
        .distinct()
    )
    print("5. Автовладельцы, отсортированные по дате выдачи ВУ:")
    for o in sorted_owners:
        lic = o.licenses.first()
        print(f"   {o} (выдано {lic.issue_date if lic else 'нет'})")


if __name__ == "__main__":
    run_task_1()
    run_task_2()
    run_task_3()
