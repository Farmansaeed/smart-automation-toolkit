"""
api_connector.py
================
Connect to any REST API with authentication, retries, and clean error handling.

Usage:
    from modules.api_connector import APIConnector

    api = APIConnector(base_url="https://api.example.com", api_key="your_key")
    data = api.get("/users", params={"page": 1})
"""

import requests
import time
import json
import logging
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


class APIConnector:
    def __init__(self, base_url, api_key=None, bearer_token=None,
                 username=None, password=None, timeout=30, max_retries=3):
        """
        Initialize API connector with flexible authentication.
        
        Args:
            base_url (str): Base URL of the API (e.g. "https://api.example.com")
            api_key (str): API key (added as X-API-Key header)
            bearer_token (str): Bearer token for Authorization header
            username (str): For Basic Auth
            password (str): For Basic Auth
            timeout (int): Request timeout in seconds
            max_retries (int): Retry attempts on 5xx errors
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

        # ── Authentication ──────────────────────────────
        if api_key:
            self.session.headers.update({"X-API-Key": api_key})
        elif bearer_token:
            self.session.headers.update({"Authorization": f"Bearer {bearer_token}"})
        elif username and password:
            self.session.auth = (username, password)

        self.session.headers.update({"Content-Type": "application/json", "Accept": "application/json"})

        # ── Auto-retry on server errors ─────────────────
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST", "PUT", "PATCH", "DELETE"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def _request(self, method, endpoint, **kwargs):
        """Internal method to make a request and handle errors cleanly."""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        logger.info(f"{method} {url}")
        
        try:
            response = self.session.request(method, url, timeout=self.timeout, **kwargs)
            response.raise_for_status()
            return response.json() if response.content else {}
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP Error {response.status_code}: {response.text[:200]}")
            raise
        except requests.exceptions.ConnectionError:
            logger.error(f"Could not connect to: {url}")
            raise
        except requests.exceptions.Timeout:
            logger.error(f"Request timed out: {url}")
            raise

    def get(self, endpoint, params=None):
        """GET request — fetch data."""
        return self._request("GET", endpoint, params=params)

    def post(self, endpoint, data=None):
        """POST request — create a resource."""
        return self._request("POST", endpoint, json=data)

    def put(self, endpoint, data=None):
        """PUT request — replace a resource."""
        return self._request("PUT", endpoint, json=data)

    def patch(self, endpoint, data=None):
        """PATCH request — update part of a resource."""
        return self._request("PATCH", endpoint, json=data)

    def delete(self, endpoint):
        """DELETE request — remove a resource."""
        return self._request("DELETE", endpoint)

    def paginate(self, endpoint, page_param="page", max_pages=10, results_key="results"):
        """
        Automatically paginate through all pages and collect all records.
        
        Args:
            endpoint (str): API endpoint
            page_param (str): Query param name for page number
            max_pages (int): Safety limit on number of pages
            results_key (str): Key in response that contains the list of items
            
        Returns:
            list: All collected records across all pages
        """
        all_data = []
        for page in range(1, max_pages + 1):
            logger.info(f"Fetching page {page}...")
            response = self.get(endpoint, params={page_param: page})
            
            if isinstance(response, list):
                items = response
            elif isinstance(response, dict):
                items = response.get(results_key, response.get("data", []))
            else:
                break
            
            if not items:
                logger.info(f"No more data at page {page}. Done.")
                break
            
            all_data.extend(items)
            time.sleep(0.5)  # polite delay between pages
        
        logger.info(f"✓ Total records fetched: {len(all_data)}")
        return all_data


# ─── Quick demo ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    api = APIConnector(base_url="https://jsonplaceholder.typicode.com")
    
    print("Demo: Fetching posts from public API...")
    posts = api.get("/posts", params={"userId": 1})
    print(f"Found {len(posts)} posts for user 1")
    print(f"First post title: {posts[0]['title']}")
    
    print("\nDemo: Creating a new post...")
    new_post = api.post("/posts", data={"title": "Automated Post", "body": "Created by APIConnector", "userId": 1})
    print(f"Created post with ID: {new_post['id']}")
