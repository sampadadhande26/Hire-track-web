from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import JobPreference


@login_required
def set_preferences(request):
    preference, created = JobPreference.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        min_package = request.POST.get('min_package_lpa')
        locations = request.POST.getlist('preferred_locations')
        remote_only = request.POST.get('remote_only') == 'on'
        
        if min_package:
            preference.min_package_lpa = min_package
        preference.preferred_locations = [loc for loc in locations if loc.strip()]
        preference.remote_only = remote_only
        preference.save()
        
        messages.success(request, 'Job preferences saved successfully!')
        return redirect('job_preferences:set_preferences')
    
    return render(request, 'job_preferences/preferences.html', {'preference': preference})