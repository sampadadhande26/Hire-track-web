from django.urls import path
from . import views

app_name = 'job_matching'

urlpatterns = [
    path('eligibility/', views.job_eligibility, name='eligibility'),
    path('all/', views.all_opportunities, name='all_opportunities'),
    path('detail/<int:job_id>/', views.job_detail, name='job_detail'),
    path('save/<int:job_id>/', views.save_job, name='save_job'),
    path('unsave/<int:job_id>/', views.unsave_job, name='unsave_job'),
    path('top20/', views.top_20, name='top_20'),
]