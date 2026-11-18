from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    ROLE_CHOICES = [
    ('student', 'Student'),
    ('mentor', 'Mentor'),
    ('admin', 'Admin'),
]
    email = models.EmailField(unique=True)

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='student'
    )

    native_language = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    learning_language = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    learning_level = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    def __str__(self):
        return self.username