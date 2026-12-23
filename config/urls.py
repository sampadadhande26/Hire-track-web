from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts.views import landing_view

urlpatterns = [
    path('', landing_view, name='landing'),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('candidates/', include('candidates.urls')),
    path('resume/', include('resume_analysis.urls')),
    path('preferences/', include('job_preferences.urls')),
    path('job-search/', include('job_search.urls')),
    path('jobs/', include('job_matching.urls')),
    path('verification/', include('verification.urls')),
    path('analytics/', include('analytics.urls')),
    path('reports/', include('reports.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)