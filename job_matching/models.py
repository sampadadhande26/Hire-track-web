from django.db import models
from accounts.models import CustomUser
from candidates.models import TechnicalSkill


class EligibleJobRole(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='eligible_job_roles')
    job_title = models.CharField(max_length=200)
    match_percentage = models.PositiveIntegerField(default=0)
    matching_skills = models.JSONField(default=list)
    skill_gaps = models.JSONField(default=list)
    experience_compatibility = models.CharField(max_length=100, blank=True, null=True)
    education_compatibility = models.CharField(max_length=100, blank=True, null=True)
    eligibility_status = models.CharField(max_length=50, default='eligible')
    recommendation = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'job_matching_eligiblejobrole'

    def __str__(self):
        return f"{self.job_title} - {self.match_percentage}%"


class JobVacancy(models.Model):
    VERIFICATION_STATUS_CHOICES = [
        ('verified_active', 'Verified Active'),
        ('partial', 'Active - Partially Verified'),
        ('unconfirmed', 'Unconfirmed'),
        ('expired', 'Expired'),
        ('closed', 'Closed'),
        ('invalid_link', 'Invalid Link'),
        ('duplicate', 'Duplicate'),
        ('suspicious', 'Suspicious'),
    ]

    WORK_MODE_CHOICES = [
        ('onsite', 'On-site'),
        ('remote', 'Remote'),
        ('hybrid', 'Hybrid'),
        ('not_mentioned', 'Not Mentioned'),
    ]

    company = models.CharField(max_length=200)
    job_role = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    package = models.CharField(max_length=100, default='Not Disclosed')
    experience = models.CharField(max_length=100, default='Not Mentioned')
    posted_date = models.CharField(max_length=100, default='Not Mentioned')
    work_mode = models.CharField(max_length=20, choices=WORK_MODE_CHOICES, default='not_mentioned')
    source = models.CharField(max_length=100, default='Not Mentioned')
    verification_status = models.CharField(max_length=30, choices=VERIFICATION_STATUS_CHOICES, default='unconfirmed')
    application_link = models.URLField(blank=True, null=True)
    job_description = models.TextField(blank=True, null=True)
    required_skills = models.JSONField(default=list)
    matching_skills = models.JSONField(default=list)
    skill_gaps = models.JSONField(default=list)
    requisition_id = models.CharField(max_length=100, blank=True, null=True)
    discovery_date = models.DateTimeField(auto_now_add=True)
    last_verified_date = models.DateTimeField(null=True, blank=True)
    original_source_url = models.URLField(blank=True, null=True)
    company_career_page_url = models.URLField(blank=True, null=True)
    compatibility_score = models.PositiveIntegerField(default=0)
    ai_matching_explanation = models.TextField(blank=True, null=True)
    duplicate_group_id = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'job_matching_jobvacancy'
        ordering = ['-compatibility_score', '-created_at']

    def __str__(self):
        return f"{self.job_role} at {self.company}"


class JobSkill(models.Model):
    vacancy = models.ForeignKey(JobVacancy, on_delete=models.CASCADE, related_name='job_skills')
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, blank=True, null=True)
    is_required = models.BooleanField(default=True)

    class Meta:
        db_table = 'job_matching_jobskill'


class JobMatchScore(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='match_scores')
    job = models.ForeignKey(JobVacancy, on_delete=models.CASCADE, related_name='match_scores')
    
    technical_skill_score = models.PositiveIntegerField(default=0)  # out of 35
    experience_score = models.PositiveIntegerField(default=0)       # out of 25
    responsibilities_score = models.PositiveIntegerField(default=0)  # out of 15
    salary_score = models.PositiveIntegerField(default=0)           # out of 10
    company_score = models.PositiveIntegerField(default=0)          # out of 10
    growth_score = models.PositiveIntegerField(default=0)           # out of 5
    total_score = models.PositiveIntegerField(default=0)            # out of 100
    
    compatibility_label = models.CharField(max_length=50, blank=True, null=True)
    detailed_explanation = models.TextField(blank=True, null=True)
    missing_skills = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'job_matching_jobmatchscore'
        unique_together = ('user', 'job')

    def __str__(self):
        return f"{self.user.email} - {self.job.job_role} - {self.total_score}"


class SavedJob(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='saved_jobs')
    job = models.ForeignKey(JobVacancy, on_delete=models.CASCADE, related_name='saved_by_users')
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'job_matching_savedjob'
        unique_together = ('user', 'job')

    def __str__(self):
        return f"{self.user.email} saved {self.job.job_role}"