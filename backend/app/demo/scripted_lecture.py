"""Deterministic lecture script for zero-key Demo Mode."""

DEMO_LECTURE_STEPS: list[dict] = [
    {
        "delay": 0.4,
        "segment_id": "demo-seg-1",
        "partial": "Today we will look at how modern AI",
        "final": "Today we will look at how modern AI assistants understand meaning rather than just matching keywords.",
    },
    {
        "delay": 1.1,
        "segment_id": "demo-seg-2",
        "partial": "In a retrieval system, we first convert text into vector embeddings",
        "final": "In a retrieval system, we first convert text into vector embeddings so semantically similar ideas sit close together.",
    },
    {
        "delay": 1.4,
        "segment_id": "demo-seg-3",
        "partial": "Even if you mention embeddings again",
        "final": "Even if you mention embeddings again later in the lecture, the system should not duplicate the same card.",
    },
    {
        "delay": 1.2,
        "segment_id": "demo-seg-4",
        "partial": "Next, we store those vectors inside a vector database",
        "final": "Next, we store those vectors inside a vector database so we can run fast similarity search across thousands of notes.",
    },
]
