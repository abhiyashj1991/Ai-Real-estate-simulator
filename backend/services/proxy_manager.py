"""
Proxy Manager for Web Scraping

Manages rotating proxies to avoid IP blocking when scraping
property portals (99acres, MagicBricks, Zomato, etc.).

Supports:
1. Free proxy lists (unreliable but zero cost)
2. Paid proxy services (ScraperAPI, BrightData, SmartProxy)
3. Custom proxy list from .env file
"""

import os
import random
import httpx
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

# Proxy configuration
SCRAPER_API_KEY = os.getenv("SCRAPER_API_KEY", "")
PROXY_LIST_URL = os.getenv("PROXY_LIST_URL", "")
CUSTOM_PROXIES = os.getenv("CUSTOM_PROXIES", "")  # comma-separated


class ProxyManager:
    """Manages proxy rotation for scraping requests."""

    def __init__(self):
        self._proxies: list[str] = []
        self._current_index = 0
        self._load_proxies()

    def _load_proxies(self):
        """Load proxies from environment config."""
        # Priority 1: Custom proxy list from .env
        if CUSTOM_PROXIES:
            self._proxies = [p.strip() for p in CUSTOM_PROXIES.split(",") if p.strip()]

        # Priority 2: Free proxy list (backup)
        if not self._proxies:
            self._proxies = []  # Will be populated by fetch_free_proxies()

    async def fetch_free_proxies(self) -> list:
        """Fetch free proxies from public proxy list APIs."""
        free_proxy_urls = [
            "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=5000&country=IN&ssl=yes",
            "https://www.proxy-list.download/api/v1/get?type=https&country=IN",
        ]

        proxies = []
        async with httpx.AsyncClient(timeout=10) as client:
            for url in free_proxy_urls:
                try:
                    resp = await client.get(url)
                    if resp.status_code == 200:
                        for line in resp.text.strip().split("\n"):
                            line = line.strip()
                            if line and ":" in line:
                                proxies.append(f"http://{line}")
                except httpx.HTTPError:
                    continue

        self._proxies = proxies
        return proxies

    def get_proxy(self) -> Optional[str]:
        """Get a random proxy from the pool."""
        if not self._proxies:
            return None
        return random.choice(self._proxies)

    def get_proxy_dict(self) -> Optional[dict]:
        """Get proxy config dict for httpx."""
        proxy = self.get_proxy()
        if proxy:
            return {"http://": proxy, "https://": proxy}
        return None

    def get_scraper_api_url(self, target_url: str) -> str:
        """
        Use ScraperAPI as proxy (paid, most reliable).

        ScraperAPI handles proxy rotation, CAPTCHAs, and retries.
        Sign up at: https://www.scraperapi.com/
        """
        if SCRAPER_API_KEY:
            return f"http://api.scraperapi.com?api_key={SCRAPER_API_KEY}&url={target_url}&country_code=in"
        return target_url

    def remove_proxy(self, proxy: str):
        """Remove a bad proxy from the pool."""
        self._proxies = [p for p in self._proxies if p != proxy]


# Singleton instance
proxy_manager = ProxyManager()


async def make_request(
    url: str,
    headers: dict = None,
    params: dict = None,
    use_scraper_api: bool = False,
    timeout: int = 30,
    max_retries: int = 3,
) -> Optional[httpx.Response]:
    """
    Make an HTTP request with proxy rotation and retry logic.

    Args:
        url: Target URL
        headers: Request headers
        params: Query parameters
        use_scraper_api: Use ScraperAPI instead of raw proxies
        timeout: Request timeout in seconds
        max_retries: Number of retry attempts
    """
    if headers is None:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }

    for attempt in range(max_retries):
        try:
            if use_scraper_api and SCRAPER_API_KEY:
                # Route through ScraperAPI
                api_url = proxy_manager.get_scraper_api_url(url)
                async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
                    resp = await client.get(api_url, headers=headers, params=params)
                    if resp.status_code == 200:
                        return resp
            else:
                # Use rotating proxy
                proxy_dict = proxy_manager.get_proxy_dict()
                async with httpx.AsyncClient(
                    timeout=timeout,
                    follow_redirects=True,
                    proxy=proxy_dict.get("http://") if proxy_dict else None,
                ) as client:
                    resp = await client.get(url, headers=headers, params=params)
                    if resp.status_code == 200:
                        return resp
                    elif resp.status_code == 403 and proxy_dict:
                        # Proxy blocked, remove it
                        proxy_manager.remove_proxy(proxy_dict.get("http://", ""))

        except (httpx.HTTPError, httpx.ConnectError, httpx.TimeoutException):
            if proxy_dict:
                proxy_manager.remove_proxy(proxy_dict.get("http://", ""))
            continue

    # Final fallback: direct request without proxy
    try:
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
            return await client.get(url, headers=headers, params=params)
    except httpx.HTTPError:
        return None
