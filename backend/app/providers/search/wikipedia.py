import httpx

from app.providers.search.base import SearchProvider
from app.schemas import SourceReference


class WikipediaSearchProvider(SearchProvider):
    """Keyless Wikipedia REST API fallback search provider."""

    def __init__(self, timeout: float = 8.0) -> None:
        self._timeout = timeout

    async def search(self, query: str) -> list[SourceReference]:
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "srlimit": 2,
            "format": "json",
        }
        headers = {
            "User-Agent": "RegentSpeakerAssistant/0.2 (https://github.com/Sulai2005/Speaker-Assistant-Regent)"
        }
        async with httpx.AsyncClient(timeout=self._timeout, headers=headers) as client:
            resp = await client.get("https://en.wikipedia.org/w/api.php", params=params)
            resp.raise_for_status()
            data = resp.json()

        hits = (data.get("query") or {}).get("search") or []
        sources: list[SourceReference] = []
        for hit in hits:
            title = str(hit.get("title") or "").strip()
            if not title:
                continue
            slug = title.replace(" ", "_")
            snippet = str(hit.get("snippet") or "").replace('<span class="searchmatch">', "").replace("</span>", "")
            sources.append(
                SourceReference(
                    title=f"Wikipedia — {title}",
                    url=f"https://en.wikipedia.org/wiki/{slug}",
                    snippet=snippet[:220],
                    provider="wikipedia",
                )
            )
        return sources


class ChainedSearchProvider(SearchProvider):
    """Tries Tavily first (if key is set), then falls back to Wikipedia."""

    def __init__(self, primary: SearchProvider | None, fallback: SearchProvider) -> None:
        self._primary = primary
        self._fallback = fallback

    async def search(self, query: str) -> list[SourceReference]:
        if self._primary is not None:
            try:
                results = await self._primary.search(query)
                if results:
                    return results
            except Exception:
                pass
        return await self._fallback.search(query)
