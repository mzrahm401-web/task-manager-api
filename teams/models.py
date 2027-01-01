from django.db import models

from users.models import User

# Create your models here.

class Team(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description =models.TextField(max_length=500, blank=True)
    members = models.ManyToManyField(User, related_name='teams')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_team')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name