from app.providers.search.base import SearchProvider
from app.schemas import SourceReference


_DEMO_SOURCES: dict[str, list[SourceReference]] = {
    "vector embeddings": [
        SourceReference(
            title="Demo Reference — Vector Embeddings Overview",
            url="https://en.wikipedia.org/wiki/Word_embedding",
            snippet="Dense vector representations capture semantic similarity between terms.",
        )
    ],
    "vector database": [
        SourceReference(
            title="Demo Reference — Vector Database Indexing",
            url="https://en.wikipedia.org/wiki/Vector_database",
            snippet="Vector databases store and index embeddings for fast approximate nearest-neighbor search.",
        )
    ],
}


class MockSearchProvider(SearchProvider):
    """Deterministic zero-key search provider for Demo Mode."""

    async def search(self, query: str) -> list[SourceReference]:
        lowered = query.lower()
        for key, refs in _DEMO_SOURCES.items():
            if key in lowered:
                return refs
        return [
            SourceReference(
                title="Demo Reference — Lecture Context",
                url="https://example.org/demo-reference",
                snippet="Simulated local reference used in zero-key Demo Mode.",
            )
        ]
