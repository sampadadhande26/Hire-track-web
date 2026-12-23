from django.db import models
from job_matching.models import JobVacancy


class JobVerification(models.Model):
    STATUS_CHOICES = [
        ('verified_active', 'Verified Active'),
        ('partial', 'Active - Partially Verified'),
        ('unconfirmed', 'Unconfirmed'),
        ('expired', 'Expired'),
        ('closed', 'Closed'),
        ('invalid_link', 'Invalid Link'),
        ('duplicate', 'Duplicate'),
        ('suspicious', 'Suspicious'),
    ]

    vacancy = models.OneToOneField(JobVacancy, on_delete=models.CASCADE, related_name='verification')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='unconfirmed')
    company_verified = models.BooleanField(default=False)
    company_website = models.URLField(blank=True, null=True)
    job_title_verified = models.BooleanField(default=False)
    location_verified = models.BooleanField(default=False)
    work_mode_verified = models.BooleanField(default=False)
    experience_verified = models.BooleanField(default=False)
    salary_verified = models.BooleanField(default=False)
    posting_date_verified = models.BooleanField(default=False)
    application_url_verified = models.BooleanField(default=False)
    application_available = models.BooleanField(default=False)
    verification_evidence = models.TextField(blank=True, null=True)
    last_checked = models.DateTimeField(auto_now=True)
    check_count = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'verification_jobverification'

    def __str__(self):
        return f"{self.vacancy.job_role} - {self.status}"