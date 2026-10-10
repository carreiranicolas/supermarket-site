from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

class Usuario(AbstractUser):
    endereco = models.CharField(max_length=255, blank=True)
