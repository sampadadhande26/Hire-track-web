from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import CandidateProfile, Resume, Education, EmploymentHistory, Internship, Certification, TechnicalSkill, CandidateProject
from resume_analysis.models import ParsedResumeData
from job_preferences.models import JobPreference


@login_required
def dashboard(request):
    try:
        profile = CandidateProfile.objects.get(user=request.user)
    except CandidateProfile.DoesNotExist:
        profile = CandidateProfile.objects.create(user=request.user)

    resume = Resume.objects.filter(user=request.user, is_active=True).first()
    preferences = JobPreference.objects.filter(user=request.user).first()

    # Job matching stats
    from job_matching.models import JobVacancy, JobMatchScore
    total_jobs = JobVacancy.objects.filter(is_active=True).count()
    verified_jobs = JobVacancy.objects.filter(is_active=True, verification__status='verified_active').count()
    
    # Get user's match scores
    user_scores = JobMatchScore.objects.filter(job__is_active=True)
    
    context = {
        'profile': profile,
        'resume': resume,
        'preferences': preferences,
        'total_jobs': total_jobs,
        'verified_jobs': verified_jobs,
        'user_scores': user_scores[:10],
    }
    return render(request, 'candidates/dashboard.html', context)


@login_required
def profile_view(request):
    try:
        profile = CandidateProfile.objects.get(user=request.user)
    except CandidateProfile.DoesNotExist:
        profile = CandidateProfile.objects.create(user=request.user)

    education = Education.objects.filter(user=request.user).order_by('-graduation_year')
    employment = EmploymentHistory.objects.filter(user=request.user).order_by('-start_date')
    internships = Internship.objects.filter(user=request.user).order_by('-start_date')
    certifications = Certification.objects.filter(user=request.user)
    skills = TechnicalSkill.objects.filter(user=request.user)
    projects = CandidateProject.objects.filter(user=request.user)

    # Group skills by category
    skill_categories = {}
    for skill in skills:
        cat = skill.get_category_display()
        if cat not in skill_categories:
            skill_categories[cat] = []
        skill_categories[cat].append(skill)

    context = {
        'profile': profile,
        'education': education,
        'employment': employment,
        'internships': internships,
        'certifications': certifications,
        'skills': skills,
        'skill_categories': skill_categories,
        'projects': projects,
    }
    return render(request, 'candidates/profile.html', context)


@login_required
def edit_profile(request):
    try:
        profile = CandidateProfile.objects.get(user=request.user)
    except CandidateProfile.DoesNotExist:
        profile = CandidateProfile.objects.create(user=request.user)

    if request.method == 'POST':
        profile.current_designation = request.POST.get('current_designation', '')
        profile.total_experience_years = int(request.POST.get('total_experience_years', 0) or 0)
        profile.total_experience_months = int(request.POST.get('total_experience_months', 0) or 0)
        profile.current_location = request.POST.get('current_location', '')
        profile.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('candidates:profile')

    return render(request, 'candidates/edit_profile.html', {'profile': profile})


@login_required
@require_http_methods(["POST"])
def delete_resume(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    resume.delete()
    messages.success(request, 'Resume deleted successfully.')
    return redirect('candidates:profile')


@login_required
def resume_detail(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    try:
        parsed_data = ParsedResumeData.objects.get(resume=resume)
    except ParsedResumeData.DoesNotExist:
        parsed_data = None

    context = {
        'resume': resume,
        'parsed_data': parsed_data,
    }
    return render(request, 'candidates/resume_detail.html', context)