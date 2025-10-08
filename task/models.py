from django.db import models
from django.contrib.auth.models import AbstractUser, User
from django.utils import timezone

from config import settings


class CustomUser(AbstractUser):
    telegram_id = models.BigIntegerField(null=True, blank=True)


class TaskList(models.Model):
    title = models.CharField(max_length=255)
    creator = models.ForeignKey(CustomUser, on_delete=models.CASCADE)


class Task(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает выполнения'),
        ('in_progress', 'В работе'),
        ('completed', 'Выполнено')
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    deadline = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='NEW'
    )

    def __str__(self):
        return self.title



