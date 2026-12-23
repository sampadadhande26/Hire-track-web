from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from job_matching.models import JobVacancy, JobMatchScore
from job_search.models import SearchBatch, SearchQuery, SearchResult
from job_sources.models import JobSource


@login_required
def analytics_dashboard(request):
    """Analytics dashboard with database-driven statistics."""
    
    jobs = JobVacancy.objects.filter(is_active=True)
    
    # Overall statistics
    total_listings = jobs.count()
    verified_active = jobs.filter(verification_status='verified_active').count()
    partial_verified = jobs.filter(verification_status='partial').count()
    unconfirmed = jobs.filter(verification_status='unconfirmed').count()
    
    # Duplicates and removed
    search_results = SearchResult.objects.all()
    duplicates_removed = search_results.filter(is_duplicate=True).count()
    
    # Platform analytics
    platform_stats = jobs.values('source').annotate(
        total=Count('id'),
        verified=Count('id', filter=Q(verification_status='verified_active')),
    ).order_by('-total')
    
    # Role analytics
    role_stats = jobs.values('job_role').annotate(
        total=Count('id'),
    ).order_by('-total')[:10]
    
    # Salary analytics
    salary_ranges = [
        ('below_min', 'Below Minimum'),
        ('4-8', '4-8 LPA'),
        ('8-12', '8-12 LPA'),
        ('12-18', '12-18 LPA'),
        ('18-25', '18-25 LPA'),
        ('25_plus', '25+ LPA'),
        ('not_disclosed', 'Not Disclosed'),
    ]
    
    salary_stats = []
    for range_key, range_label in salary_ranges:
        count = jobs.filter(package__icontains=range_key.replace('_', '-')).count()
        if range_key == 'not_disclosed':
            count = jobs.filter(package__iexact='Not Disclosed').count()
        salary_stats.append({'label': range_label, 'count': count})
    
    # Posting recency
    from django.utils import timezone
    from datetime import timedelta
    
    now = timezone.now()
    recent_7 = jobs.filter(created_at__gte=now - timedelta(days=7)).count()
    recent_15 = jobs.filter(created_at__gte=now - timedelta(days=15)).count()
    recent_30 = jobs.filter(created_at__gte=now - timedelta(days=30)).count()
    
    # Search batches
    batches = SearchBatch.objects.all().order_by('-created_at')[:5]
    
    context = {
        'total_listings': total_listings,
        'verified_active': verified_active,
        'partial_verified': partial_verified,
        'unconfirmed': unconfirmed,
        'duplicates_removed': duplicates_removed,
        'platform_stats': platform_stats,
        'role_stats': role_stats,
        'salary_stats': salary_stats,
        'recent_7': recent_7,
        'recent_15': recent_15,
        'recent_30': recent_30,
        'batches': batches,
    }
    return render(request, 'analytics/dashboard.html', context)