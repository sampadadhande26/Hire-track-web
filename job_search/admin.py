from django.contrib import admin
from .models import SearchBatch, SearchQuery, SearchResult

admin.site.register(SearchBatch)
admin.site.register(SearchQuery)
admin.site.register(SearchResult)