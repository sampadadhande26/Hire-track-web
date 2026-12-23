from django.urls import path
from . import views

app_name = 'resume_analysis'

urlpatterns = [
    path('upload/', views.upload_resume, name='upload'),
    path('result/<int:resume_id>/', views.analysis_result, name='result'),
    path('ai-analyze/<int:resume_id>/', views.ai_analyze, name='ai_analyze'),
]