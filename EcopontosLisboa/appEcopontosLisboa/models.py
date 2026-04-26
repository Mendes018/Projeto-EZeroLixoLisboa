from django.contrib.gis.db import models as models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    email_verified = models.BooleanField(default=False)
    verification_token = models.CharField(max_length=64, blank=True)

    def __str__(self):
        return self.username

class WasteCategory(models.Model):
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name

class CollectionPoint(models.Model):
    apa_code     = models.CharField(max_length=50, default='')
    description  = models.TextField(blank=True, default='')
    start_date   = models.DateField(null=True, blank=True)
    latitude     = models.FloatField(null=True, blank=True)
    longitude    = models.FloatField(null=True, blank=True)
    address      = models.CharField(max_length=300, default='')
    postal_code  = models.CharField(max_length=20, blank=True, default='')
    locality     = models.CharField(max_length=100, blank=True, default='')
    location     = models.PointField()
    is_active    = models.BooleanField(default=True)
    waste_category = models.ForeignKey(WasteCategory, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return self.description

class ContactMessage(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} — {self.sent_at:%Y-%m-%d}"