from django.db import models
from accounts.models import CustomUser
from candidates.models import Resume


class ParsedResumeData(models.Model):
    resume = models.OneToOneField(Resume, on_delete=models.CASCADE, related_name='parsed_data')
    
    # Personal Information
    full_name = models.CharField(max_length=200, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    current_designation = models.CharField(max_length=100, blank=True, null=True)
    total_experience = models.CharField(max_length=50, blank=True, null=True)
    
    # Structured data stored as JSON
    skills_data = models.JSONField(default=dict, blank=True)
    education_data = models.JSONField(default=list, blank=True)
    experience_data = models.JSONField(default=list, blank=True)
    internship_data = models.JSONField(default=list, blank=True)
    certification_data = models.JSONField(default=list, blank=True)
    project_data = models.JSONField(default=list, blank=True)
    
    # Raw AI response
    raw_ai_response = models.TextField(blank=True, null=True)
    
    # Analysis metadata
    ai_analysis_version = models.CharField(max_length=20, default='1.0')
    analysis_completed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'resume_analysis_parsedresumedata'

    def __str__(self):
        return f"Parsed: {self.resume.original_filename}"


class ResumeAnalysisLog(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='analysis_logs')
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='analysis_logs')
    status = models.CharField(max_length=20)  # started, completed, failed
    error_message = models.TextField(blank=True, null=True)
    ai_tokens_used = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'resume_analysis_analysislog'

    def __str__(self):
        return f"{self.user.email} - {self.status} - {self.created_at}"