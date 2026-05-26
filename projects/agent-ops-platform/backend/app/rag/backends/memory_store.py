from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from app.rag.backends.base import VectorStore


class MemoryVectorStore(VectorStore):
    """File-backed in-memory store — no native deps, works on all platforms."""

    def __init__(self, persist_path: str) -> None:
        self.path = Path(persist_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._records: list[dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            return
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self._records = data.get("records", [])

    def _save(self) -> None:
        self.path.write_text(
            json.dumps({"records": self._records}, ensure_ascii=False),
            encoding="utf-8",
        )

    async def upsert(
        self,
        *,
        ids: list[str],
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict[str, Any]],
    ) -> None:
        by_id = {r["id"]: r for r in self._records}
        for doc_id, text, emb, meta in zip(ids, texts, embeddings, metadatas, strict=True):
            by_id[doc_id] = {
                "id": doc_id,
                "text": text,
                "embedding": emb,
                "metadata": meta,
            }
        self._records = list(by_id.values())
        self._save()

    async def query(self, *, embedding: list[float], top_k: int) -> list[dict[str, Any]]:
        if not self._records:
            return []
        query = np.array(embedding, dtype=np.float32)
        query = query / (np.linalg.norm(query) + 1e-9)
        scored: list[tuple[float, dict[str, Any]]] = []
        for rec in self._records:
            vec = np.array(rec["embedding"], dtype=np.float32)
            vec = vec / (np.linalg.norm(vec) + 1e-9)
            score = float(np.dot(query, vec))
            scored.append((score, rec))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            {
                "id": rec["id"],
                "text": rec["text"],
                "score": score,
                "metadata": rec.get("metadata", {}),
            }
            for score, rec in scored[:top_k]
        ]
