from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import JobVerification
from job_matching.models import JobVacancy


@login_required
def verify_job(request, job_id):
    job = get_object_or_404(JobVacancy, id=job_id, is_active=True)
    verification, created = JobVerification.objects.get_or_create(vacancy=job)
    
    if request.method == 'POST':
        verification.status = request.POST.get('status', verification.status)
        verification.company_verified = request.POST.get('company_verified') == 'on'
        verification.location_verified = request.POST.get('location_verified') == 'on'
        verification.application_available = request.POST.get('application_available') == 'on'
        verification.verification_evidence = request.POST.get('evidence', '')
        verification.check_count += 1
        verification.save()
        
        job.verification_status = verification.status
        job.last_verified_date = verification.last_checked
        job.save()
        
        from django.contrib import messages
        messages.success(request, 'Verification updated successfully.')
    
    return render(request, 'verification/verify.html', {'job': job, 'verification': verification})