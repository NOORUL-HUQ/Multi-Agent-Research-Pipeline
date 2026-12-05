import os
import re
from typing import List, Dict, Any
import httpx
from bs4 import BeautifulSoup

def clean_html_text(html: str) -> str:
    """Extract clean readable text from HTML."""
    soup = BeautifulSoup(html, "html.parser")
    for elem in soup(["script", "style", "nav", "footer", "header", "noscript", "aside"]):
        elem.decompose()
    text = soup.get_text(separator=" ", strip=True)
    text = re.sub(r"\s+", " ", text)
    return text[:4000]  # Cap content length for context efficiency

def search_duckduckgo(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Search DuckDuckGo using ddgs or fallback."""
    results = []
    try:
        try:
            from ddgs import DDGS
        except ImportError:
            from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            raw_results = list(ddgs.text(query, max_results=max_results))
            for r in raw_results:
                results.append({
                    "title": r.get("title", ""),
                    "snippet": r.get("body", ""),
                    "url": r.get("href", "")
                })
    except Exception as e:
        # Fallback if package not available or throttled
        pass
    return results

def search_tavily(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Search using Tavily API if TAVILY_API_KEY is available."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return []
    
    try:
        url = "https://api.tavily.com/search"
        payload = {
            "api_key": api_key,
            "query": query,
            "max_results": max_results,
            "include_raw_content": False
        }
        with httpx.Client(timeout=10.0) as client:
            resp = client.post(url, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                return [
                    {
                        "title": r.get("title", ""),
                        "snippet": r.get("content", ""),
                        "url": r.get("url", "")
                    }
                    for r in data.get("results", [])
                ]
    except Exception:
        pass
    return []

def scrape_url(url: str) -> str:
    """Scrapes raw web page text using custom User-Agent."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        with httpx.Client(headers=headers, timeout=8.0, follow_redirects=True) as client:
            resp = client.get(url)
            if resp.status_code == 200:
                return clean_html_text(resp.text)
    except Exception as e:
        return f"[Error fetching {url}: {str(e)}]"
    return f"[Failed to fetch status {resp.status_code}]"

def execute_search(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Tries Tavily first; if not configured or empty, falls back to DuckDuckGo."""
    results = search_tavily(query, max_results)
    if not results:
        results = search_duckduckgo(query, max_results)
    return results
