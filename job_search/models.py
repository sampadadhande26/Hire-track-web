from django.db import models
from accounts.models import CustomUser


class SearchBatch(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('stopped', 'Stopped'),
        ('failed', 'Failed'),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='search_batches')
    name = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    current_batch_number = models.PositiveIntegerField(default=0)
    total_batches = models.PositiveIntegerField(default=0)
    total_listings_discovered = models.PositiveIntegerField(default=0)
    unique_vacancies_retained = models.PositiveIntegerField(default=0)
    duplicates_removed = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'job_search_searchbatch'

    def __str__(self):
        return f"{self.user.email} - {self.name} ({self.status})"


class SearchQuery(models.Model):
    batch = models.ForeignKey(SearchBatch, on_delete=models.CASCADE, related_name='search_queries')
    query = models.CharField(max_length=500)
    platform = models.CharField(max_length=100)
    job_category = models.CharField(max_length=100, blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    listings_discovered = models.PositiveIntegerField(default=0)
    unique_vacancies_retained = models.PositiveIntegerField(default=0)
    duplicates_removed = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, default='pending')
    error_details = models.TextField(blank=True, null=True)
    searched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'job_search_searchquery'


class SearchResult(models.Model):
    query = models.ForeignKey(SearchQuery, on_delete=models.CASCADE, related_name='search_results')
    title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    url = models.URLField()
    description = models.TextField(blank=True, null=True)
    salary = models.CharField(max_length=100, blank=True, null=True)
    posted_date = models.CharField(max_length=100, blank=True, null=True)
    source = models.CharField(max_length=100)
    is_duplicate = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'job_search_searchresult'