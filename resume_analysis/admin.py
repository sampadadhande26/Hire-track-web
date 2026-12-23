from django.contrib import admin
from .models import ParsedResumeData, ResumeAnalysisLog

admin.site.register(ParsedResumeData)
admin.site.register(ResumeAnalysisLog)