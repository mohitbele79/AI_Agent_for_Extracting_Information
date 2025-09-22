# searcher.py
import os, requests

SERPAPI_KEY = os.getenv("SERPAPI_KEY")  # set this in your env

def serpapi_search(query: str, num_results: int = 3):
    if not SERPAPI_KEY:
        raise RuntimeError("SERPAPI_KEY not set in environment")
    url = "https://serpapi.com/search.json"
    params = {"q": query, "api_key": SERPAPI_KEY, "num": num_results}
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    data = r.json()
    results = []
    for item in data.get("organic_results", [])[:num_results]:
        results.append({
            "title": item.get("title"),
            "link": item.get("link"),
            "snippet": item.get("snippet")
        })
    return results
