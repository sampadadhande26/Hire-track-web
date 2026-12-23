from django.urls import path
from . import views

app_name = 'job_preferences'

urlpatterns = [
    path('', views.set_preferences, name='set_preferences'),
]