from django.db import models
from accounts.models import CustomUser


class ResearchReport(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='reports')
    file = models.FileField(upload_to='reports/%Y/%m/%d/')
    generated_at = models.DateTimeField(auto_now_add=True)
    total_jobs = models.PositiveIntegerField(default=0)
    
    class Meta:
        db_table = 'reports_researchreport'
    
    def __str__(self):
        return f"Report {self.id} - {self.user.email} - {self.generated_at}"