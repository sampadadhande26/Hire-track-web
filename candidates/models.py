from django.db import models
from accounts.models import CustomUser


class CandidateProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='candidate_profile')
    current_designation = models.CharField(max_length=100, blank=True, null=True)
    total_experience_years = models.PositiveIntegerField(default=0)
    total_experience_months = models.PositiveIntegerField(default=0)
    current_location = models.CharField(max_length=100, blank=True, null=True)
    expected_package_lpa = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    preferred_locations = models.JSONField(default=list, blank=True)
    resume_parsed = models.BooleanField(default=False)
    ai_analysis_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'candidates_candidateprofile'

    def __str__(self):
        return f"{self.user.email} - Profile"

    @property
    def full_name(self):
        return f"{self.user.first_name} {self.user.last_name}".strip() or self.user.email


class Resume(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='resumes')
    file = models.FileField(upload_to='resumes/%Y/%m/%d/')
    original_filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=10)
    file_size = models.PositiveIntegerField()
    extracted_text = models.TextField(blank=True, null=True)
    extraction_status = models.CharField(max_length=20, default='pending')
    extraction_error = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'candidates_resume'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} - {self.original_filename}"


class Education(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='education_history')
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=100)
    field_of_study = models.CharField(max_length=100, blank=True, null=True)
    graduation_year = models.PositiveIntegerField(null=True, blank=True)
    cgpa_percentage = models.CharField(max_length=20, blank=True, null=True)
    achievements = models.TextField(blank=True, null=True)
    is_extracted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'candidates_education'
        ordering = ['-graduation_year']

    def __str__(self):
        return f"{self.degree} - {self.institution}"


class EmploymentHistory(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='employment_history')
    company = models.CharField(max_length=200)
    designation = models.CharField(max_length=100)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    is_current = models.BooleanField(default=False)
    location = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    achievements = models.TextField(blank=True, null=True)
    employment_type = models.CharField(max_length=20, default='full-time')
    is_extracted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'candidates_employment_history'

    def __str__(self):
        return f"{self.designation} at {self.company}"


class Internship(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='internships')
    company = models.CharField(max_length=200)
    designation = models.CharField(max_length=100)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    is_extracted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'candidates_internship'

    def __str__(self):
        return f"{self.designation} Internship at {self.company}"


class Certification(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='certifications')
    name = models.CharField(max_length=200)
    issuing_organization = models.CharField(max_length=200, blank=True, null=True)
    issue_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    credential_id = models.CharField(max_length=100, blank=True, null=True)
    is_extracted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'candidates_certification'

    def __str__(self):
        return self.name


class TechnicalSkill(models.Model):
    SKILL_CATEGORIES = [
        ('programming_languages', 'Programming Languages'),
        ('backend_technologies', 'Backend Technologies'),
        ('frontend_technologies', 'Frontend Technologies'),
        ('frameworks_libraries', 'Frameworks and Libraries'),
        ('databases', 'Databases'),
        ('cloud_platforms', 'Cloud Platforms'),
        ('devops_infrastructure', 'DevOps and Infrastructure'),
        ('distributed_systems', 'Distributed Systems'),
        ('messaging_technologies', 'Messaging Technologies'),
        ('ai_ml_genai', 'AI, ML and Generative AI'),
        ('agentic_ai_llm', 'Agentic AI and LLM Frameworks'),
        ('development_tools', 'Development Tools'),
        ('other_technologies', 'Other Relevant Technologies'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='technical_skills')
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=SKILL_CATEGORIES)
    proficiency_level = models.CharField(max_length=20, default='intermediate')
    years_of_experience = models.PositiveIntegerField(default=0)
    is_extracted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'candidates_technical_skill'
        unique_together = ('user', 'name', 'category')

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"


class CandidateProject(models.Model):
    PROJECT_TYPES = [
        ('professional', 'Professional'),
        ('internship', 'Internship'),
        ('academic', 'Academic'),
        ('personal', 'Personal'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='candidate_projects')
    name = models.CharField(max_length=200)
    description = models.TextField()
    technologies = models.JSONField(default=list)
    responsibilities = models.JSONField(default=list)
    engineering_contributions = models.TextField(blank=True, null=True)
    technical_complexity = models.CharField(max_length=50, blank=True, null=True)
    achievements = models.TextField(blank=True, null=True)
    business_impact = models.TextField(blank=True, null=True)
    domains = models.JSONField(default=list)
    project_type = models.CharField(max_length=20, choices=PROJECT_TYPES, default='personal')
    is_extracted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'candidates_projects'

    def __str__(self):
        return self.name