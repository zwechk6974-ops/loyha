from django.db import models
from django.conf import settings
from datetime import date, datetime


class MapZone(models.Model):
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='map_zones'
    )
    coordinates = models.TextField(help_text="JSON formatida poligon koordinatalari")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def get_coordinates_list(self):
        import json
        try:
            return json.loads(self.coordinates)
        except:
            return []

    def __str__(self):
        return f"Hudud - {self.created_by.username}"


class Attendance(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='attendances'
    )
    date = models.DateTimeField(auto_now_add=True)
    is_present = models.BooleanField(default=False)
    location_lat = models.FloatField(null=True, blank=True)
    location_lng = models.FloatField(null=True, blank=True)
    face_verified = models.BooleanField(default=False)

    @staticmethod
    def today_date():
        return date.today()

    def __str__(self):
        return f"{self.user.username} - {self.date.date()}"
