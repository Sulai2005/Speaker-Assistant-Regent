from abc import ABC, abstractmethod
from app.schemas import SourceReference


class SearchProvider(ABC):
    """Interface for background knowledge retrieval."""

    @abstractmethod
    async def search(self, query: str) -> list[SourceReference]:
        ...
