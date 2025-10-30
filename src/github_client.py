import os
import time
from typing import Dict, Iterable, List, Optional, Tuple
import requests

API_BASE = "https://api.github.com"

def _headers() -> Dict[str, str]:
    token = os.getenv("GITHUB_TOKEN")
    h = {"Accept": "application/vnd.github+json"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h

def _request(method: str, url: str, params: Optional[Dict]=None) -> requests.Response:
    """Make a request and raise for bad status. Retries on secondary rate limit (403 with message)."""
    params = params or {}
    r = requests.request(method, url, headers=_headers(), params=params, timeout=30)
    if r.status_code == 403 and "rate limit" in r.text.lower():
        # Backoff a little to be nice; still raise so caller can decide
        time.sleep(1)
    r.raise_for_status()
    return r

def _paginate(url: str, params: Dict) -> Iterable[Dict]:
    """Follow pagination using the Link header."""
    while True:
        r = _request("GET", url, params=params)
        data = r.json()
        if isinstance(data, dict) and "items" in data:
            # search API
            for item in data["items"]:
                yield item
        elif isinstance(data, list):
            for item in data:
                yield item
        else:
            break
        # Find 'next' in Link header
        link = r.headers.get("Link", "")
        next_url = None
        if link:
            parts = [p.strip() for p in link.split(",")]
            for p in parts:
                if 'rel="next"' in p:
                    # <https://...>; rel="next"
                    start = p.find("<") + 1
                    end = p.find(">")
                    next_url = p[start:end]
                    break
        if next_url:
            url = next_url
            params = {}  # URL already has params
        else:
            break

def list_user_repos(username: str, api_sort: Optional[str], direction: str, per_page: int) -> Iterable[Dict]:
    params = {}
    if api_sort:
        params["sort"] = api_sort  # created|updated|pushed|full_name
        params["direction"] = direction
    if per_page:
        params["per_page"] = per_page
    url = f"{API_BASE}/users/{username}/repos"
    return _paginate(url, params)

def list_org_repos(org: str, api_sort: Optional[str], direction: str, per_page: int) -> Iterable[Dict]:
    params = {}
    if api_sort:
        params["sort"] = api_sort
        params["direction"] = direction
    if per_page:
        params["per_page"] = per_page
    url = f"{API_BASE}/orgs/{org}/repos"
    return _paginate(url, params)

def search_repositories(query: str, api_sort: Optional[str], order: str, per_page: int) -> Iterable[Dict]:
    params = {"q": query}
    if api_sort:
        params["sort"] = api_sort  # stars|forks|help-wanted-issues|updated
        params["order"] = order
    if per_page:
        params["per_page"] = per_page
    url = f"{API_BASE}/search/repositories"
    return _paginate(url, params)

def select_repo_fields(repo: Dict) -> Dict:
    """Pick a compact subset of repository fields, safe for tabular output."""
    return {
        "name": repo.get("name"),
        "full_name": repo.get("full_name"),
        "stargazers_count": repo.get("stargazers_count"),
        "forks_count": repo.get("forks_count"),
        "open_issues_count": repo.get("open_issues_count"),
        "updated_at": repo.get("updated_at"),
        "pushed_at": repo.get("pushed_at"),
        "html_url": repo.get("html_url"),
        "language": repo.get("language"),
    }

def local_sort(items: List[Dict], key: str, reverse: bool) -> List[Dict]:
    return sorted(items, key=lambda x: (x.get(key) is None, x.get(key)), reverse=reverse)
