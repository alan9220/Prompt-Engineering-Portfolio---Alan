from __future__ import annotations

from typing import Any

import numpy as np
from pgvector.sqlalchemy import Vector
from sqlalchemy import String, Text, select, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.rag.backends.base import VectorStore

EMBED_DIM = 384


class Base(DeclarativeBase):
    pass


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list] = mapped_column(Vector(EMBED_DIM))
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)


class PgVectorStore(VectorStore):
    def __init__(self, database_url: str) -> None:
        self._engine = create_async_engine(database_url, echo=False)
        self._session_factory = async_sessionmaker(self._engine, class_=AsyncSession, expire_on_commit=False)
        self._initialized = False

    async def _ensure_schema(self) -> None:
        if self._initialized:
            return
        async with self._engine.begin() as conn:
            await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            await conn.run_sync(Base.metadata.create_all)
        self._initialized = True

    async def upsert(
        self,
        *,
        ids: list[str],
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict[str, Any]],
    ) -> None:
        await self._ensure_schema()
        async with self._session_factory() as session:
            for doc_id, txt, emb, meta in zip(ids, texts, embeddings, metadatas, strict=True):
                vec = _pad_or_truncate(emb, EMBED_DIM)
                row = await session.get(DocumentChunk, doc_id)
                if row:
                    row.text = txt
                    row.embedding = vec
                    row.metadata_ = meta
                else:
                    session.add(
                        DocumentChunk(id=doc_id, text=txt, embedding=vec, metadata_=meta)
                    )
            await session.commit()

    async def query(self, *, embedding: list[float], top_k: int) -> list[dict[str, Any]]:
        await self._ensure_schema()
        vec = _pad_or_truncate(embedding, EMBED_DIM)
        async with self._session_factory() as session:
            distance = DocumentChunk.embedding.cosine_distance(vec).label("distance")
            stmt = (
                select(DocumentChunk, distance)
                .order_by(distance)
                .limit(top_k)
            )
            rows = (await session.execute(stmt)).all()

        hits: list[dict[str, Any]] = []
        for chunk, dist in rows:
            hits.append(
                {
                    "id": chunk.id,
                    "text": chunk.text,
                    "score": 1.0 - float(dist),
                    "metadata": chunk.metadata_ or {},
                }
            )
        return hits


def _pad_or_truncate(vec: list[float], dim: int) -> list[float]:
    arr = np.array(vec, dtype=np.float32)
    if arr.shape[0] == dim:
        return arr.tolist()
    if arr.shape[0] > dim:
        return arr[:dim].tolist()
    padded = np.zeros(dim, dtype=np.float32)
    padded[: arr.shape[0]] = arr
    norm = np.linalg.norm(padded)
    if norm > 0:
        padded = padded / norm
    return padded.tolist()
