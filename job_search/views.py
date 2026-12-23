from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from .models import SearchBatch, SearchQuery, SearchResult
from job_sources.search_provider import get_search_provider
from job_preferences.models import JobPreference


@login_required
def research_center(request):
    batches = SearchBatch.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'job_search/research_center.html', {'batches': batches})


@login_required
def start_research(request):
    if request.method == 'POST':
        try:
            preference = JobPreference.objects.get(user=request.user)
        except JobPreference.DoesNotExist:
            messages.error(request, 'Please set your job preferences first.')
            return redirect('job_preferences:set_preferences')
        
        batch = SearchBatch.objects.create(
            user=request.user,
            name=f"Research Batch {timezone.now().strftime('%Y%m%d_%H%M%S')}",
            status='running',
            started_at=timezone.now(),
        )
        
        _execute_research_batch(batch, preference)
        
        messages.success(request, f'Research started! Batch: {batch.name}')
        return redirect('job_search:research_center')
    
    return render(request, 'job_search/start_research.html')

def _execute_research_batch(batch, preference):
    provider = get_search_provider()

    job_titles = [
        'Python Developer', 'Django Developer', 'Backend Developer',
        'Software Developer', 'Software Engineer', 'Full Stack Developer',
        'Junior Software Engineer', 'Graduate Engineer Trainee',
        'Data Analyst', 'Data Engineer', 'AI Engineer',
        'Machine Learning Engineer', 'Generative AI Engineer',
        'Application Developer',
    ]

    locations = preference.preferred_locations or ['India']

    batch.total_batches = len(job_titles) * len(locations)
    batch.save()

    batch_number = 0

    from job_matching.models import JobVacancy

    for job_title in job_titles:
        for location in locations:
            batch_number += 1
            batch.current_batch_number = batch_number
            batch.save()

            search_query = SearchQuery.objects.create(
                batch=batch,
                query=f"{job_title} {location}",
                platform='multiple',
                job_category=job_title,
                location=location,
                status='running',
            )

            try:
                results = provider.search_all(job_title, location, limit=20)

                listings_count = 0
                unique_count = 0
                duplicates_count = 0

                for result in results:
                    listings_count += 1

                    existing = JobVacancy.objects.filter(
                        company__iexact=result['company'],
                        job_role__iexact=result['title'],
                        location__iexact=result['location'],
                    ).first()

                    if existing:
                        duplicates_count += 1
                        SearchResult.objects.create(
                            query=search_query,
                            title=result['title'],
                            company=result['company'],
                            location=result['location'],
                            url=result['url'],
                            description=result.get('description', ''),
                            salary=result.get('salary', ''),
                            posted_date=result.get('posted_date', ''),
                            source=result.get('source', ''),
                            is_duplicate=True,
                        )
                    else:
                        unique_count += 1
                        vacancy = JobVacancy.objects.create(
                            company=result['company'],
                            job_role=result['title'],
                            location=result['location'],
                            package=result.get('salary', 'Not Disclosed'),
                            experience='Not Mentioned',
                            posted_date=result.get('posted_date', 'Not Mentioned'),
                            work_mode='Not Mentioned',
                            source=result.get('source', ''),
                            verification_status='unconfirmed',
                            application_link=result['url'],
                            job_description=result.get('description', ''),
                        )

                        SearchResult.objects.create(
                            query=search_query,
                            title=result['title'],
                            company=result['company'],
                            location=result['location'],
                            url=result['url'],
                            description=result.get('description', ''),
                            salary=result.get('salary', ''),
                            posted_date=result.get('posted_date', ''),
                            source=result.get('source', ''),
                            is_duplicate=False,
                        )

                search_query.listings_discovered = listings_count
                search_query.unique_vacancies_retained = unique_count
                search_query.duplicates_removed = duplicates_count
                search_query.status = 'completed'
                search_query.save()

                batch.total_listings_discovered += listings_count
                batch.unique_vacancies_retained += unique_count
                batch.duplicates_removed += duplicates_count
                batch.save()

            except Exception as e:
                search_query.status = 'failed'
                search_query.error_details = str(e)
                search_query.save()

    batch.status = 'completed'
    batch.completed_at = timezone.now()
    batch.save()


@login_required
@require_http_methods(["POST"])
def pause_research(request, batch_id):
    batch = get_object_or_404(SearchBatch, id=batch_id, user=request.user)
    batch.status = 'paused'
    batch.save()
    return JsonResponse({'status': 'paused'})


@login_required
@require_http_methods(["POST"])
def resume_research(request, batch_id):
    batch = get_object_or_404(SearchBatch, id=batch_id, user=request.user)
    batch.status = 'running'
    batch.save()
    return JsonResponse({'status': 'running'})


@login_required
@require_http_methods(["POST"])
def stop_research(request, batch_id):
    batch = get_object_or_404(SearchBatch, id=batch_id, user=request.user)
    batch.status = 'stopped'
    batch.save()
    return JsonResponse({'status': 'stopped'})