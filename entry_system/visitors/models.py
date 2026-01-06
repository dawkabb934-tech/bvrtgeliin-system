from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Officer(models.Model):
    rank = models.CharField("Цол", max_length=100)
    lastname = models.CharField("Овог", max_length=100)
    firstname = models.CharField("Нэр", max_length=100)
    position = models.CharField("Албан тушаал", max_length=150)

    def __str__(self):
        return f"{self.rank} {self.lastname} {self.firstname}"
        return f"{self.rank} {self.lastname} {self.firstname}"



class Car(models.Model):
    mark = models.CharField(max_length=50)
    number = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.mark} ({self.number})"


class UserProfile(models.Model):
    ROLE_CHOICES = (
        ("boss", "Дарга"),
        ("staff", "Ажилтан"),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="staff")

    def __str__(self):
        return f"{self.user.username} - {self.role}"


class Visitor(models.Model):
    name = models.CharField("Иргэний нэр", max_length=100)
    register = models.CharField("Регистрийн дугаар", max_length=12, blank=True, null=True)
    phone = models.CharField("Утас", max_length=20)
    purpose = models.CharField("Зорилго", max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    officer_info = models.CharField(
        "Алба хаагчийн нэр, цол, албан тушаал",
        max_length=200
    )

    def __str__(self):
        return self.name


class CarCheck(models.Model):
    car = models.ForeignKey(Car, on_delete=models.PROTECT, related_name="checks")
    start_datetime = models.DateTimeField(default=timezone.now)
    end_datetime = models.DateTimeField(default=timezone.now)
    km_in = models.IntegerField("Гарах км", default=0)
    km_out = models.IntegerField("Ирэх км", default=0)
    officer = models.ForeignKey(Officer, on_delete=models.SET_NULL, null=True)  # ⚡ User → Officer болголоо
    note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.car.number} - {self.start_datetime.date()}"


    
class OfficerMovement(models.Model):
    officer = models.ForeignKey(Officer, on_delete=models.CASCADE, verbose_name="Алба хаагч")
    purpose = models.CharField("Зорилго", max_length=255)
    date = models.DateField()
    time_out = models.TimeField()
    time_in = models.TimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.officer} - {self.date}"



class DailyNote(models.Model):
    MODULE_CHOICES = (
        ("officer", "Officer Movement"),
        ("visitor", "Visitors"),
        ("car", "Car Check"),
    )

    module = models.CharField(max_length=20, choices=MODULE_CHOICES)
    date = models.DateField()
    note = models.TextField()

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="daily_notes"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.module} | {self.date} | {self.created_by}"
    
