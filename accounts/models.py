from django.conf import settings
from django.db import models

from .validators import validate_avatar_extension, validate_avatar_size


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
        null=True,
        validators=[validate_avatar_extension, validate_avatar_size],
    )
    bio = models.CharField(max_length=300, blank=True)
    department = models.CharField(max_length=100, blank=True)
    room_number = models.CharField("Block / room", max_length=20, blank=True)

    def __str__(self):
        return f"Profile of {self.user.username}"

    @property
    def initial(self):
        return (self.user.first_name or self.user.username)[:1].upper()
