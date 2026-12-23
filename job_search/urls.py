from django.urls import path
from . import views

app_name = 'job_search'

urlpatterns = [
    path('', views.research_center, name='research_center'),
    path('start/', views.start_research, name='start_research'),
    path('pause/<int:batch_id>/', views.pause_research, name='pause_research'),
    path('resume/<int:batch_id>/', views.resume_research, name='resume_research'),
    path('stop/<int:batch_id>/', views.stop_research, name='stop_research'),
]