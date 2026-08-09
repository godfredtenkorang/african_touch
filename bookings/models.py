from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from django.urls import reverse
import datetime
from mysite.models import Service, Pricing, PricingCategory

# Create your models here.
class Booking(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )

    SERVICES_CHOICES = (
        ('Regular Haircut', 'Regular Haircut'),
        ('Scissors Haircut', 'Scissors Haircut'),
        ('Kids Haircut', 'Kids Haircut'),
        ('Head Shave', 'Head Shave'),
        ('Royal Shave', 'Royal Shave'),
        ('Royal Head Shave', 'Royal Head Shave'),
        ('Beard Trim No Shave', 'Beard Trim No Shave'),
        ('Beard Trim Shave', 'Beard Trim Shave'),
        ('Beard Shave Up', 'Beard Shave Up'),
        ('Deep Pore Cleansing', 'Deep Pore Cleansing'),
        ('Aromatherapy Facial', 'Aromatherapy Facial'),
        ('Acne Problem Facial', 'Acne Problem Facial'),
        ('European Facial', 'European Facial'),
        ('Glycolic Peel Facial', 'Glycolic Peel Facial'),
        ('Haircut + Shave', 'Haircut + Shave'),
        ('Haircut + Beard Trim', 'Haircut + Beard Trim'),
        ('Haircut + Beard Trim Shave', 'Haircut + Beard Trim Shave'),
        ('Haircut + Beard Shape Up', 'Haircut + Beard Shape Up'),
    )

    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    staff = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='bookings')
    date = models.DateField()
    time = models.CharField(max_length=20)
    services = models.JSONField(default=list, help_text="List of selected services")
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-time']

    def __str__(self):
        return f"{self.name} - {self.date} {self.time}"

    def get_services_list(self):
        return ', '.join(self.services) if self.services else 'No services selected'