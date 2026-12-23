import requests
from bs4 import BeautifulSoup
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class BaseJobSource(ABC):
    """Base class for all job source adapters."""
    
    name = 'base'
    base_url = ''
    requires_api_key = False
    
    def __init__(self, api_key=None):
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    @abstractmethod
    def search(self, query, location, experience_level='', limit=20):
        """Search for jobs and return standardized results."""
        pass
    
    def _fetch_page(self, url, params=None):
        """Fetch a page with error handling."""
        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.error(f"Failed to fetch {url}: {e}")
            return None
    
    def _parse_html(self, html):
        """Parse HTML with BeautifulSoup."""
        if html:
            return BeautifulSoup(html, 'html.parser')
        return None
    
    def _standardize_result(self, title, company, location, url, description='', salary='', posted_date='', source=''):
        """Standardize job result format."""
        return {
            'title': title or 'Not Mentioned',
            'company': company or 'Not Mentioned',
            'location': location or 'Not Mentioned',
            'url': url or '',
            'description': description or '',
            'salary': salary or 'Not Disclosed',
            'posted_date': posted_date or 'Not Mentioned',
            'source': source or self.name,
        }