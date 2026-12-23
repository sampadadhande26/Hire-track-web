from django.contrib import admin
from .models import CandidateProfile, Resume, Education, EmploymentHistory, Internship, Certification, TechnicalSkill, CandidateProject


@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'current_designation', 'total_experience_years', 'expected_package_lpa', 'resume_parsed')
    list_filter = ('resume_parsed', 'ai_analysis_completed')
    search_fields = ('user__email', 'current_designation')


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('user', 'original_filename', 'file_type', 'extraction_status', 'created_at')
    list_filter = ('file_type', 'extraction_status')
    search_fields = ('user__email', 'original_filename')


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ('user', 'degree', 'institution', 'graduation_year')
    search_fields = ('user__email', 'institution', 'degree')


@admin.register(EmploymentHistory)
class EmploymentHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'company', 'designation', 'is_current', 'employment_type')
    search_fields = ('user__email', 'company', 'designation')


@admin.register(Internship)
class InternshipAdmin(admin.ModelAdmin):
    list_display = ('user', 'company', 'designation')
    search_fields = ('user__email', 'company')


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'issuing_organization')
    search_fields = ('name', 'user__email')


@admin.register(TechnicalSkill)
class TechnicalSkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'user', 'proficiency_level')
    list_filter = ('category', 'proficiency_level')
    search_fields = ('name', 'user__email')


@admin.register(CandidateProject)
class CandidateProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'project_type', 'is_extracted')
    list_filter = ('project_type', 'is_extracted')
    search_fields = ('name', 'user__email')