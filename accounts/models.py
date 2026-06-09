from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    USER_TYPES = (
        ('admin', 'Admin'),
        ('user', 'Foydalanuvchi'),
    )
    user_type = models.CharField(max_length=10, choices=USER_TYPES, default='user')
    phone_numbers = models.TextField(blank=True, null=True)
    face_image = models.ImageField(upload_to='faces/', blank=True, null=True)
    face_encoding = models.TextField(blank=True, null=True)
    is_online = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.get_full_name() or self.username}"
