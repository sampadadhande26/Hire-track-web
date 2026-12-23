from django.db import models
from accounts.models import CustomUser


class JobPreference(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='job_preference')
    min_package_lpa = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    preferred_locations = models.JSONField(default=list, blank=True)
    remote_only = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'job_preferences_jobpreference'

    def __str__(self):
        return f"{self.user.email} - Preferences"