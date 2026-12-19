from django.db import models


class Car(models.Model):
    state_number = models.CharField("Гос. номер", max_length=15)
    brand = models.CharField("Марка", max_length=20)
    model = models.CharField("Модель", max_length=20)
    color = models.CharField("Цвет", max_length=30, null=True, blank=True)

    def __str__(self):
        return f"{self.brand} {self.model} ({self.state_number}, {self.color})"


class CarOwner(models.Model):
    last_name = models.CharField("Фамилия", max_length=30)
    first_name = models.CharField("Имя", max_length=30)
    birth_date = models.DateField("Дата рождения", null=True, blank=True)
    cars = models.ManyToManyField(
        Car,
        through="Ownership",
        related_name="owners",
        verbose_name="Автомобили",
    )

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class DriverLicense(models.Model):
    owner = models.ForeignKey(
        CarOwner,
        on_delete=models.CASCADE,
        related_name="licenses",
        verbose_name="Автовладелец",
    )
    license_number = models.CharField("Номер удостоверения", max_length=10)
    license_type = models.CharField("Тип", max_length=10)
    issue_date = models.DateField("Дата выдачи")

    def __str__(self):
        return f"ВУ {self.license_number} ({self.license_type}) — {self.owner}"


class Ownership(models.Model):
    owner = models.ForeignKey(
        CarOwner,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="ownerships",
        verbose_name="Автовладелец",
    )
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="ownerships",
        verbose_name="Автомобиль",
    )
    start_date = models.DateField("Дата начала")
    end_date = models.DateField("Дата окончания", null=True, blank=True)

    def __str__(self):
        return f"{self.owner} -> {self.car} ({self.start_date}..{self.end_date})"
