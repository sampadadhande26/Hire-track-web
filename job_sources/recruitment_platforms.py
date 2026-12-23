import requests
import logging
from .base import BaseJobSource

logger = logging.getLogger(__name__)


class BraveSearchAdapter(BaseJobSource):
    """Uses Brave Search API to find job listings from various platforms."""
    
    name = 'brave_search'
    base_url = 'https://api.search.brave.com/res/v1/web/search'
    requires_api_key = True
    
    def search(self, query, location, experience_level='', limit=20):
        if not self.api_key:
            logger.warning("Brave Search API key not configured")
            return []
        
        try:
            full_query = f"{query} {location} jobs"
            if experience_level:
                full_query += f" {experience_level}"
            
            headers = {
                'Accept': 'application/json',
                'X-Subscription-Token': self.api_key,
            }
            params = {
                'q': full_query,
                'count': min(limit, 20),
            }
            
            response = self.session.get(self.base_url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for item in data.get('web', {}).get('results', [])[:limit]:
                results.append(self._standardize_result(
                    title=item.get('title', ''),
                    company=item.get('title', '').split(' - ')[0] if ' - ' in item.get('title', '') else 'Not Mentioned',
                    location=location,
                    url=item.get('url', ''),
                    description=item.get('description', ''),
                    source='Brave Search',
                ))
            return results
            
        except Exception as e:
            logger.error(f"Brave Search error: {e}")
            return []


class GreenhouseAdapter(BaseJobSource):
    """Greenhouse job board API."""
    
    name = 'greenhouse'
    base_url = 'https://harvest.greenhouse.io/v1/jobs'
    requires_api_key = False
    
    def search(self, query, location, experience_level='', limit=20):
        results = []
        try:
            params = {'per_page': min(limit, 100)}
            if query:
                params['search'] = query
            
            response = self.session.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            for job in data.get('jobs', [])[:limit]:
                results.append(self._standardize_result(
                    title=job.get('title', ''),
                    company=job.get('internal_job_id', 'Not Mentioned'),
                    location=job.get('location', {}).get('name', 'Not Mentioned') if isinstance(job.get('location'), dict) else 'Not Mentioned',
                    url=job.get('absolute_url', ''),
                    description=job.get('content', '')[:500] if job.get('content') else '',
                    source='Greenhouse',
                ))
        except Exception as e:
            logger.error(f"Greenhouse error: {e}")
        return results


class LeverAdapter(BaseJobSource):
    """Lever job board API."""
    
    name = 'lever'
    base_url = 'https://api.lever.co/v1/postings'
    requires_api_key = False
    
    def search(self, query, location, experience_level='', limit=20):
        results = []
        try:
            # Lever requires a company parameter, so we search common companies
            # This is a generic endpoint that needs company-specific subdomains
            # For now, we return empty as Lever needs company-specific URLs
            logger.info("Lever requires company-specific API endpoints")
        except Exception as e:
            logger.error(f"Lever error: {e}")
        return results


class AshbyAdapter(BaseJobSource):
    """Ashby job board API."""
    
    name = 'ashby'
    base_url = 'https://jobs.ashbyhq.com/api/non-published-search/jobs'
    requires_api_key = False
    
    def search(self, query, location, experience_level='', limit=20):
        results = []
        try:
            payload = {
                "pageSize": min(limit, 50),
                "query": query or "",
                "locationIds": [],
                "teamIds": [],
                "employmentTypes": [],
                "workplaceTypes": [],
            }
            response = self.session.post(self.base_url, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            for job in data.get('jobs', [])[:limit]:
                results.append(self._standardize_result(
                    title=job.get('title', ''),
                    company=job.get('companyName', 'Not Mentioned'),
                    location=job.get('locationText', 'Not Mentioned'),
                    url=job.get('jobUrl', ''),
                    description=job.get('description', '')[:500] if job.get('description') else '',
                    source='Ashby',
                ))
        except Exception as e:
            logger.error(f"Ashby error: {e}")
        return results