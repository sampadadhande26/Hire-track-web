from django.contrib import admin
from .models import JobVacancy, JobMatchScore, EligibleJobRole, SavedJob, JobSkill

admin.site.register(JobVacancy)
admin.site.register(JobMatchScore)
admin.site.register(EligibleJobRole)
admin.site.register(SavedJob)
admin.site.register(JobSkill)