import logging
from .recruitment_platforms import BraveSearchAdapter, GreenhouseAdapter, LeverAdapter, AshbyAdapter
from .official_careers import OfficialCareersAdapter

logger = logging.getLogger(__name__)


class JobSearchProvider:
    """Orchestrates searches across multiple job sources."""
    
    def __init__(self, api_keys=None):
        self.api_keys = api_keys or {}
        self.sources = self._initialize_sources()
    
    def _initialize_sources(self):
        sources = {}
        
        # Brave Search
        brave_key = self.api_keys.get('brave_search')
        sources['brave_search'] = BraveSearchAdapter(api_key=brave_key)
        
        # Greenhouse (no API key needed)
        sources['greenhouse'] = GreenhouseAdapter(api_key=None)
        
        # Lever (no API key but needs company)
        sources['lever'] = LeverAdapter(api_key=None)
        
        # Ashby (no API key)
        sources['ashby'] = AshbyAdapter(api_key=None)
        
        # Official careers
        sources['official_careers'] = OfficialCareersAdapter(api_key=None)
        
        return sources
    
    def search_all(self, query, location, experience_level='', limit=20):
        """Search across all available sources."""
        all_results = []
        
        for source_name, adapter in self.sources.items():
            try:
                logger.info(f"Searching {source_name} for: {query} in {location}")
                results = adapter.search(query, location, experience_level, limit)
                for r in results:
                    r['source'] = source_name
                all_results.extend(results)
                logger.info(f"{source_name}: {len(results)} results")
            except Exception as e:
                logger.error(f"Error searching {source_name}: {e}")
        
        return all_results


def get_search_provider():
    from django.conf import settings
    api_keys = {
        'brave_search': getattr(settings, 'BRAVE_SEARCH_API_KEY', ''),
    }
    return JobSearchProvider(api_keys=api_keys)