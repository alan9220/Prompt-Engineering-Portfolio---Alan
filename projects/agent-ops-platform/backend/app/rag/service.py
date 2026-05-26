from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any
from uuid import uuid4

import structlog

from app.config import get_settings
from app.llm.client import get_llm_client
from app.rag.backends.base import VectorStore
from app.rag.backends.memory_store import MemoryVectorStore
from app.rag.backends.pgvector_store import PgVectorStore

logger = structlog.get_logger()


@dataclass
class KnowledgeHit:
    id: str
    text: str
    score: float
    metadata: dict[str, Any]


class KnowledgeService:
    """Ingest and search documentation with pluggable vector backends."""

    def __init__(self, store: VectorStore) -> None:
        self.store = store
        self.llm = get_llm_client()

    async def ingest(
        self,
        *,
        text: str,
        source: str = "manual",
        metadata: dict[str, Any] | None = None,
    ) -> str:
        doc_id = str(uuid4())
        meta = {"source": source, **(metadata or {})}
        chunks = _chunk_text(text)
        embeddings = await self.llm.embed(chunks)
        await self.store.upsert(
            ids=[f"{doc_id}:{i}" for i in range(len(chunks))],
            texts=chunks,
            embeddings=embeddings,
            metadatas=[{**meta, "chunk": i} for i in range(len(chunks))],
        )
        logger.info("knowledge_ingested", doc_id=doc_id, chunks=len(chunks))
        return doc_id

    async def search(self, *, query: str, top_k: int = 5) -> list[KnowledgeHit]:
        query_vec = (await self.llm.embed([query]))[0]
        raw = await self.store.query(embedding=query_vec, top_k=top_k)
        return [
            KnowledgeHit(id=r["id"], text=r["text"], score=r["score"], metadata=r.get("metadata", {}))
            for r in raw
        ]


def _chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> list[str]:
    text = text.strip()
    if len(text) <= chunk_size:
        return [text]
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap
    return chunks


def _build_store() -> VectorStore:
    settings = get_settings()
    if settings.vector_backend == "pgvector":
        return PgVectorStore(settings.database_url)
    persist = Path(settings.chroma_persist_dir) / "vectors.json"
    return MemoryVectorStore(str(persist))


@lru_cache
def get_knowledge_service() -> KnowledgeService:
    return KnowledgeService(_build_store())
