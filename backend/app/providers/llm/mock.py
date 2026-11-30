from app.providers.llm.base import DetectedConcept, LLMProvider
from app.schemas import KnowledgeCard, SourceReference


_DEMO_CONCEPTS: dict[str, dict] = {
    "vector-embeddings": {
        "keywords": ("embedding", "embeddings", "vector embeddings"),
        "topic": "Vector Embeddings",
        "trigger": "Unfamiliar technical concept detected in lecture",
        "query": "what are vector embeddings in machine learning",
        "explanation": (
            "Embeddings convert words, sentences, or documents into dense numerical "
            "vectors so that items with similar meaning sit close together in vector space."
        ),
        "examples": [
            '"Car" and "Automobile" have different spellings but produce nearby vectors because their meanings are related.'
        ],
        "why_it_matters": [
            "Powers semantic search beyond exact keyword matching",
            "Core building block for Retrieval-Augmented Generation (RAG)",
        ],
        "technical_details": "Typically 384 to 1536 floating-point dimensions compared via cosine similarity or dot product.",
        "related_concepts": ["Semantic Search", "Vector Databases", "Retrieval-Augmented Generation"],
    },
    "vector-databases": {
        "keywords": ("vector database", "vector databases", "similarity search"),
        "topic": "Vector Databases",
        "trigger": "New technical concept detected in lecture",
        "query": "what is a vector database and how does it work",
        "explanation": (
            "A vector database indexes and stores high-dimensional embedding vectors "
            "using specialized algorithms (such as HNSW) to retrieve the most relevant matches in milliseconds."
        ),
        "examples": [
            "When a student asks a question, the system embeds the query and searches the vector database for the top-3 closest lecture chunks."
        ],
        "why_it_matters": [
            "Enables fast nearest-neighbor retrieval across millions of documents",
            "Grounds LLM responses in verified course material",
        ],
        "technical_details": "Uses Approximate Nearest Neighbor (ANN) indexes like HNSW or IVF instead of linear scans.",
        "related_concepts": ["Vector Embeddings", "HNSW Indexing", "Semantic Search"],
    },
    "http-502": {
        "keywords": ("502", "bad gateway", "http 502"),
        "topic": "HTTP 502 Bad Gateway",
        "trigger": "Deployment error concept detected",
        "query": "HTTP 502 bad gateway causes after deployment",
        "explanation": (
            "An HTTP 502 Bad Gateway means a reverse proxy or load balancer received an "
            "invalid or empty response from the upstream application server."
        ),
        "examples": [
            "Nginx forwards traffic to port 8000, but the FastAPI container crashed or is still booting."
        ],
        "why_it_matters": [
            "Common deployment failure when health checks or port bindings mismatch",
        ],
        "technical_details": "Status 502 originates at the gateway/proxy layer when upstream TCP/HTTP handshakes fail.",
        "related_concepts": ["Reverse Proxy", "Health Checks", "Container Port Binding"],
    },
}


class MockLLMProvider(LLMProvider):
    """Deterministic zero-key LLM provider for Demo Mode and fallback."""

    async def detect_concept(
        self, text: str, recent_context: list[str], seen_concept_ids: set[str]
    ) -> DetectedConcept | None:
        lowered = text.lower()
        for concept_id, spec in _DEMO_CONCEPTS.items():
            if concept_id in seen_concept_ids:
                continue
            if any(kw in lowered for kw in spec["keywords"]):
                return DetectedConcept(
                    concept_id=concept_id,
                    topic=spec["topic"],
                    trigger=spec["trigger"],
                    query=spec["query"],
                )
        return None

    async def build_card(
        self, concept: DetectedConcept, sources: list[SourceReference]
    ) -> KnowledgeCard:
        spec = _DEMO_CONCEPTS.get(concept.concept_id)
        if spec:
            return KnowledgeCard(
                concept_id=concept.concept_id,
                topic=spec["topic"],
                trigger=spec["trigger"],
                explanation=spec["explanation"],
                examples=spec["examples"],
                why_it_matters=spec["why_it_matters"],
                technical_details=spec.get("technical_details", ""),
                related_concepts=spec.get("related_concepts", []),
                sources=sources,
                evidence_status="demo",
                status="ready",
            )
        return KnowledgeCard(
            concept_id=concept.concept_id,
            topic=concept.topic,
            trigger=concept.trigger,
            explanation=f"Demo summary for {concept.topic}.",
            examples=[],
            why_it_matters=[],
            sources=sources,
            evidence_status="demo",
            status="ready",
        )

    async def answer_followup(
        self, question: str, transcript: list[str], cards: list[KnowledgeCard]
    ) -> tuple[str, str]:
        q = question.lower()
        if "tamil" in q:
            return (
                "எளிய உதாரணம் (Simple Tamil explanation): "
                "Vector embeddings என்பது வார்த்தைகளின் அர்த்தத்தை எண்களாக மாற்றும் முறை. "
                "Vector database என்பது அந்த எண்களை சேமித்து, தொடர்புடைய தகவலை விரைவாக தேடி எடுக்கும் அமைப்பு.",
                "demo",
            )
        if "difference" in q or ("embedding" in q and "database" in q):
            return (
                "Embeddings are the numerical representations of meaning for each piece of text, "
                "whereas a Vector Database is the specialized storage and indexing engine that searches "
                "across millions of those embeddings quickly.",
                "demo",
            )
        if cards:
            latest = cards[-1]
            return (
                f"Based on the current lecture on {latest.topic}: {latest.explanation} "
                f"For example: {latest.examples[0] if latest.examples else 'discussed in the active session.'}",
                "demo",
            )
        return (
            "Demo Assistant is active. Start the demo lecture or speak a concept to build session context, "
            "then ask any follow-up question.",
            "demo",
        )
