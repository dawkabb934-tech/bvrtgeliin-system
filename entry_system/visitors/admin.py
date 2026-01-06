from django.contrib import admin
from .models import UserProfile, Visitor, CarCheck, OfficerMovement, Car
from .models import Officer

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ("mark", "number")

# UserProfile
admin.site.register(UserProfile)

# CarCheck
@admin.register(CarCheck)
class CarCheckAdmin(admin.ModelAdmin):
    list_display = ("car", "start_datetime", "end_datetime", "km_in", "km_out", "officer")

# Visitor
@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'purpose', 'officer_info', 'created_at')
    search_fields = ('name', 'register', 'phone')
    list_filter = ('created_at',)

@admin.register(Officer)
class OfficerAdmin(admin.ModelAdmin):
    list_display = ("rank", "lastname", "firstname", "position")
    search_fields = ("lastname", "firstname", "rank", "position")


@admin.register(OfficerMovement)
class OfficerMovementAdmin(admin.ModelAdmin):
    list_display = ("officer", "purpose", "date", "time_out", "time_in", "created_at")
    search_fields = ("officer__lastname", "officer__firstname", "officer__rank", "officer__position", "purpose")
    list_filter = ("date", "officer__position")
