import httpx

from app.providers.search.base import SearchProvider
from app.schemas import SourceReference


class TavilySearchProvider(SearchProvider):
    """Tavily free-tier web search provider."""

    def __init__(self, api_key: str, timeout: float = 8.0) -> None:
        self._api_key = api_key.strip()
        self._timeout = timeout

    async def search(self, query: str) -> list[SourceReference]:
        if not self._api_key:
            raise RuntimeError("TAVILY_API_KEY is not set")

        payload = {
            "api_key": self._api_key,
            "query": query,
            "search_depth": "basic",
            "max_results": 3,
        }
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post("https://api.tavily.com/search", json=payload)
            resp.raise_for_status()
            data = resp.json()

        results = data.get("results") or []
        return [
            SourceReference(
                title=str(item.get("title") or "Web Source"),
                url=str(item.get("url") or ""),
                snippet=str(item.get("content") or "")[:240],
                provider="tavily",
            )
            for item in results
            if item.get("url")
        ]
