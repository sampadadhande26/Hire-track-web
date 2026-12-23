from django.db import models


class JobSource(models.Model):
    name = models.CharField(max_length=100, unique=True)
    base_url = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    requires_api_key = models.BooleanField(default=False)
    api_key_configured = models.BooleanField(default=False)
    last_successful_search = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'job_sources_jobsource'

    def __str__(self):
        return self.name