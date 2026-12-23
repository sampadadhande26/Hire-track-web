from django.urls import path
from . import views

app_name = 'verification'

urlpatterns = [
    path('verify/<int:job_id>/', views.verify_job, name='verify_job'),
]