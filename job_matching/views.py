from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import JobVacancy, JobMatchScore, EligibleJobRole, SavedJob
from job_preferences.models import JobPreference


@login_required
def job_eligibility(request):
    eligible_roles = EligibleJobRole.objects.filter(user=request.user)
    if not eligible_roles.exists():
        _generate_eligible_roles(request.user)
        eligible_roles = EligibleJobRole.objects.filter(user=request.user)
    return render(request, 'job_matching/eligibility.html', {'eligible_roles': eligible_roles})


def _generate_eligible_roles(user):
    from candidates.models import TechnicalSkill
    from job_matching.models import EligibleJobRole

    skills = TechnicalSkill.objects.filter(user=user)
    skill_names = [s.name.lower() for s in skills]

    role_mapping = {
        'Python Developer': ['python', 'django', 'flask', 'fastapi'],
        'Django Developer': ['django', 'python'],
        'Backend Developer': ['python', 'java', 'node', 'sql', 'api'],
        'Full Stack Developer': ['python', 'javascript', 'react', 'django'],
        'Software Engineer': ['python', 'java', 'javascript', 'c++'],
        'Data Analyst': ['sql', 'python', 'excel', 'tableau'],
        'Data Engineer': ['python', 'sql', 'spark', 'aws'],
        'AI Engineer': ['python', 'machine learning', 'tensorflow', 'pytorch'],
        'Machine Learning Engineer': ['machine learning', 'python', 'tensorflow', 'pytorch'],
        'Generative AI Engineer': ['python', 'openai', 'llm', 'generative ai'],
        'Application Developer': ['python', 'java', 'mobile', 'android'],
    }

    for role, required_skills in role_mapping.items():
        matching = [s for s in required_skills if any(s in sn for sn in skill_names)]
        if matching:
            match_pct = min(int(len(matching) / len(required_skills) * 100), 100)
            EligibleJobRole.objects.create(
                user=user,
                job_title=role,
                match_percentage=match_pct,
                matching_skills=matching,
                skill_gaps=[s for s in required_skills if s not in matching],
                eligibility_status='eligible' if match_pct >= 50 else 'partially_eligible',
                recommendation=f"Consider {role} based on your skills: {', '.join(matching)}",
            )


@login_required
def all_opportunities(request):
    jobs = JobVacancy.objects.filter(is_active=True)

    search_query = request.GET.get('search', '')
    if search_query:
        jobs = jobs.filter(
            Q(job_role__icontains=search_query) |
            Q(company__icontains=search_query) |
            Q(location__icontains=search_query)
        )

    v_status = request.GET.get('verification', '')
    if v_status:
        jobs = jobs.filter(verification_status=v_status)

    sort = request.GET.get('sort', '-compatibility_score')
    if sort:
        jobs = jobs.order_by(sort)

    paginator = Paginator(jobs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    saved_job_ids = set(SavedJob.objects.filter(user=request.user).values_list('job_id', flat=True))

    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'v_status': v_status,
        'sort': sort,
        'saved_job_ids': saved_job_ids,
        'verification_choices': JobVacancy.VERIFICATION_STATUS_CHOICES,
    }
    return render(request, 'job_matching/all_opportunities.html', context)


@login_required
def job_detail(request, job_id):
    job = get_object_or_404(JobVacancy, id=job_id, is_active=True)

    match_score, created = JobMatchScore.objects.get_or_create(
        user=request.user,
        job=job,
        defaults={
            'technical_skill_score': 0,
            'experience_score': 0,
            'responsibilities_score': 0,
            'salary_score': 0,
            'company_score': 0,
            'growth_score': 0,
            'total_score': 0,
        }
    )

    if created:
        _calculate_match_score(request.user, job, match_score)

    is_saved = SavedJob.objects.filter(user=request.user, job=job).exists()

    context = {
        'job': job,
        'match_score': match_score,
        'is_saved': is_saved,
    }
    return render(request, 'job_matching/job_detail.html', context)


def _calculate_match_score(user, job, match_score):
    from candidates.models import TechnicalSkill, CandidateProfile

    user_skills = TechnicalSkill.objects.filter(user=user)
    user_skill_names = [s.name.lower() for s in user_skills]

    job_required = job.required_skills if job.required_skills else []
    matching_skills = [s for s in job_required if any(s.lower() in usn for usn in user_skill_names)]

    if job_required:
        tech_score = int(len(matching_skills) / len(job_required) * 35)
    else:
        tech_score = 15

    exp_score = 15
    resp_score = 10

    try:
        pref = JobPreference.objects.get(user=user)
        min_pkg = float(pref.min_package_lpa) if pref.min_package_lpa else 0
        sal_score = 5
    except JobPreference.DoesNotExist:
        sal_score = 5

    company_score = 5
    growth_score = 3

    total = tech_score + exp_score + resp_score + sal_score + company_score + growth_score

    if total >= 90:
        label = 'Excellent Match'
    elif total >= 80:
        label = 'Strong Match'
    elif total >= 70:
        label = 'Good Match'
    elif total >= 60:
        label = 'Moderate Match'
    else:
        label = 'Low Priority'

    match_score.technical_skill_score = tech_score
    match_score.experience_score = exp_score
    match_score.responsibilities_score = resp_score
    match_score.salary_score = sal_score
    match_score.company_score = company_score
    match_score.growth_score = growth_score
    match_score.total_score = total
    match_score.compatibility_label = label
    match_score.missing_skills = [s for s in job_required if s not in matching_skills]
    match_score.job.matching_skills = matching_skills
    match_score.job.skill_gaps = match_score.missing_skills
    match_score.job.compatibility_score = total
    match_score.job.ai_matching_explanation = f"Based on your skills, you match {len(matching_skills)} of {len(job_required)} required skills."
    match_score.job.save()
    match_score.save()

    return match_score


@login_required
def save_job(request, job_id):
    job = get_object_or_404(JobVacancy, id=job_id, is_active=True)
    saved, created = SavedJob.objects.get_or_create(user=request.user, job=job)
    if created:
        messages.success(request, 'Job saved successfully!')
    else:
        messages.info(request, 'Job already saved.')
    return redirect('job_matching:job_detail', job_id=job_id)


@login_required
def unsave_job(request, job_id):
    job = get_object_or_404(JobVacancy, id=job_id, is_active=True)
    SavedJob.objects.filter(user=request.user, job=job).delete()
    messages.success(request, 'Job removed from saved list.')
    return redirect('job_matching:job_detail', job_id=job_id)


@login_required
def top_20(request):
    jobs = JobVacancy.objects.filter(is_active=True).order_by('-compatibility_score')[:20]

    for job in jobs:
        match_score, created = JobMatchScore.objects.get_or_create(
            user=request.user,
            job=job,
            defaults={'total_score': 0}
        )
        if created or match_score.total_score == 0:
            _calculate_match_score(request.user, job, match_score)

    jobs = JobVacancy.objects.filter(
        id__in=[j.id for j in jobs],
        is_active=True
    ).order_by('-compatibility_score')[:20]

    context = {
        'jobs': jobs,
    }
    return render(request, 'job_matching/top_20.html', context)