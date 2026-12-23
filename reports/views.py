from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
import pandas as pd
from job_matching.models import JobVacancy
from job_search.models import SearchQuery
from candidates.models import CandidateProfile, TechnicalSkill, Education, EmploymentHistory


@login_required
def generate_report(request):
    if request.method == 'POST':
        try:
            return _build_excel_response(request.user)
        except Exception as e:
            messages.error(request, f'Error generating report: {str(e)}')
            return redirect('reports:generate_report')

    total_jobs = JobVacancy.objects.filter(is_active=True).count()
    has_jobs = total_jobs > 0

    return render(request, 'reports/generate_report.html', {
        'total_jobs': total_jobs,
        'has_jobs': has_jobs,
    })


def _build_excel_response(user):
    from io import BytesIO
    output = BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        _write_candidate_profile_sheet(writer, user)
        _write_all_opportunities_sheet(writer)
        _write_top20_sheet(writer)
        _write_search_log_sheet(writer)
        _write_platform_analytics_sheet(writer)
        _write_salary_analytics_sheet(writer)
        _write_verification_summary_sheet(writer)

    output.seek(0)

    response = HttpResponse(
        output.read(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="HireTrack_Report_{user.email}.xlsx"'
    return response


def _write_candidate_profile_sheet(writer, user):
    try:
        profile = CandidateProfile.objects.get(user=user)
        skills = TechnicalSkill.objects.filter(user=user)
        education = Education.objects.filter(user=user)
        employment = EmploymentHistory.objects.filter(user=user)

        profile_data = [
            {'Field': 'Full Name', 'Value': f"{user.first_name} {user.last_name}".strip() or user.email},
            {'Field': 'Email', 'Value': user.email},
            {'Field': 'Current Designation', 'Value': profile.current_designation or 'Not Mentioned'},
            {'Field': 'Total Experience', 'Value': f"{profile.total_experience_years} years {profile.total_experience_months} months"},
            {'Field': 'Expected Package (LPA)', 'Value': str(profile.expected_package_lpa or 'Not Set')},
            {'Field': 'Preferred Locations', 'Value': ', '.join(profile.preferred_locations) if profile.preferred_locations else 'Not Set'},
        ]
        pd.DataFrame(profile_data).to_excel(writer, sheet_name='Candidate Profile', index=False)
    except Exception:
        pd.DataFrame([{'Field': 'No Profile', 'Value': 'Complete your profile first'}]).to_excel(writer, sheet_name='Candidate Profile', index=False)


def _write_top20_sheet(writer):
    top_jobs = JobVacancy.objects.filter(is_active=True).order_by('-compatibility_score')[:20]
    if top_jobs.exists():
        top_data = []
        for idx, job in enumerate(top_jobs, 1):
            top_data.append({
                'Rank': idx,
                'Company': job.company,
                'Job Role': job.job_role,
                'Location': job.location,
                'Package (LPA)': job.package,
                'Compatibility Score': job.compatibility_score,
                'Verification Status': job.verification_status,
                'Application Link': job.application_link or 'Not Available',
            })
        pd.DataFrame(top_data).to_excel(writer, sheet_name='Top 20', index=False)
    else:
        pd.DataFrame([{'Message': 'No top opportunities found'}]).to_excel(writer, sheet_name='Top 20', index=False)


def _write_search_log_sheet(writer):
    search_queries = SearchQuery.objects.all()
    if search_queries.exists():
        log_data = []
        for sq in search_queries:
            log_data.append({
                'Batch': sq.batch.name,
                'Platform': sq.platform,
                'Search Query': sq.query,
                'Job Category': sq.job_category or 'N/A',
                'Search Date': sq.searched_at.strftime('%Y-%m-%d %H:%M'),
                'Listings Discovered': sq.listings_discovered,
                'Unique Vacancies': sq.unique_vacancies_retained,
                'Duplicates Removed': sq.duplicates_removed,
                'Status': sq.status,
            })
        pd.DataFrame(log_data).to_excel(writer, sheet_name='Search Log', index=False)
    else:
        pd.DataFrame([{'Message': 'No search logs found'}]).to_excel(writer, sheet_name='Search Log', index=False)

@login_required
def report_history(request):
    from .models import ResearchReport
    reports = ResearchReport.objects.filter(user=request.user).order_by('-generated_at')
    return render(request, 'reports/report_history.html', {'reports': reports})


def _write_platform_analytics_sheet(writer):
    from django.db.models import Count
    jobs = JobVacancy.objects.filter(is_active=True)
    platform_stats = jobs.values('source').annotate(total=Count('id')).order_by('-total')
    if platform_stats:
        pd.DataFrame(list(platform_stats)).to_excel(writer, sheet_name='Platform Analytics', index=False)
    else:
        pd.DataFrame([{'Message': 'No platform data'}]).to_excel(writer, sheet_name='Platform Analytics', index=False)


def _write_salary_analytics_sheet(writer):
    jobs = JobVacancy.objects.filter(is_active=True)
    not_disclosed = jobs.filter(package__iexact='Not Disclosed').count()
    salary_data = [{'Range': 'Not Disclosed', 'Count': not_disclosed}]
    pd.DataFrame(salary_data).to_excel(writer, sheet_name='Salary Analytics', index=False)


def _write_verification_summary_sheet(writer):
    jobs = JobVacancy.objects.filter(is_active=True)
    verif_data = []
    for status, label in JobVacancy.VERIFICATION_STATUS_CHOICES:
        count = jobs.filter(verification_status=status).count()
        verif_data.append({'Status': label, 'Count': count})
    pd.DataFrame(verif_data).to_excel(writer, sheet_name='Verification Summary', index=False)


def _write_all_opportunities_sheet(writer):
    jobs = JobVacancy.objects.filter(is_active=True)
    if jobs.exists():
        jobs_data = []
        for job in jobs:
            jobs_data.append({
                'ID': job.id,
                'Company': job.company,
                'Job Role': job.job_role,
                'Location': job.location,
                'Package (LPA)': job.package,
                'Experience': job.experience,
                'Posted Date': job.posted_date,
                'Work Mode': job.work_mode,
                'Source': job.source,
                'Verification Status': job.verification_status,
                'Application Link': job.application_link or 'Not Available',
            })
        pd.DataFrame(jobs_data).to_excel(writer, sheet_name='All Opportunities', index=False)
    else:
        pd.DataFrame([{'Message': 'No opportunities found'}]).to_excel(writer, sheet_name='All Opportunities', index=False)