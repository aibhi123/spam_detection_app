from django.db import models

# Create your models here.
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    otp = models.IntegerField(null=True, blank=True)
    otp_created_at = models.DateTimeField(null=True, blank=True)

    def set_otp(self, otp):
        self.otp = otp
        self.otp_created_at = timezone.now()

    def otp_is_valid(self):
        # OTP is valid for 5 minutes
        if self.otp_created_at:
            return timezone.now() < self.otp_created_at + timedelta(minutes=5)
        return False

    def __str__(self):
        return f"Profile for {self.user.username}"