from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from openai import AsyncOpenAI

from app.config import get_settings


class LLMClient:
    """Unified chat + tool-calling interface with mock mode for demos."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._client: AsyncOpenAI | None = None
        if not self.settings.mock_llm and self.settings.openai_api_key:
            self._client = AsyncOpenAI(api_key=self.settings.openai_api_key)

    @property
    def is_mock(self) -> bool:
        return self._client is None

    async def chat(
        self,
        messages: list[dict[str, str]],
        *,
        tools: list[dict[str, Any]] | None = None,
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        if self.is_mock:
            return self._mock_chat(messages, tools=tools)
        assert self._client is not None
        kwargs: dict[str, Any] = {
            "model": self.settings.openai_model,
            "messages": messages,
            "temperature": temperature,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"
        response = await self._client.chat.completions.create(**kwargs)
        choice = response.choices[0]
        msg = choice.message
        tool_calls = None
        if msg.tool_calls:
            tool_calls = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in msg.tool_calls
            ]
        return {
            "content": msg.content or "",
            "tool_calls": tool_calls,
            "finish_reason": choice.finish_reason,
        }

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if self.is_mock:
            return [_mock_embedding(t) for t in texts]
        assert self._client is not None
        response = await self._client.embeddings.create(
            model=self.settings.openai_embedding_model,
            input=texts,
        )
        return [item.embedding for item in response.data]

    def _mock_chat(
        self,
        messages: list[dict[str, str]],
        *,
        tools: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        last = messages[-1]["content"] if messages else ""
        lower = last.lower()

        if tools and any(k in lower for k in ("search", "knowledge", "runbook", "docs")):
            return {
                "content": "",
                "tool_calls": [
                    {
                        "id": "mock_call_1",
                        "type": "function",
                        "function": {
                            "name": "knowledge_search",
                            "arguments": json.dumps({"query": last[:120], "top_k": 3}),
                        },
                    }
                ],
                "finish_reason": "tool_calls",
            }

        if tools and "github" in lower:
            return {
                "content": "",
                "tool_calls": [
                    {
                        "id": "mock_call_2",
                        "type": "function",
                        "function": {
                            "name": "github_get_issue",
                            "arguments": json.dumps({"issue_number": 1}),
                        },
                    }
                ],
                "finish_reason": "tool_calls",
            }

        if tools and ("webhook" in lower or "notify" in lower or "slack" in lower):
            return {
                "content": "",
                "tool_calls": [
                    {
                        "id": "mock_call_3",
                        "type": "function",
                        "function": {
                            "name": "send_webhook",
                            "arguments": json.dumps(
                                {"title": "Agent Ops notification", "body": last[:500]}
                            ),
                        },
                    }
                ],
                "finish_reason": "tool_calls",
            }

        summary = (
            "Based on the available context, I recommend: (1) verify monitoring dashboards, "
            "(2) check recent deploys, (3) escalate to on-call if error rate remains elevated. "
            "This response was generated in demo (mock LLM) mode."
        )
        return {"content": summary, "tool_calls": None, "finish_reason": "stop"}


def _mock_embedding(text: str, dim: int = 384) -> list[float]:
    import hashlib

    import numpy as np

    seed = int(hashlib.sha256(text.encode()).hexdigest(), 16) % (2**32)
    rng = np.random.default_rng(seed)
    vec = rng.standard_normal(dim)
    vec = vec / (np.linalg.norm(vec) + 1e-9)
    return vec.tolist()


@lru_cache
def get_llm_client() -> LLMClient:
    return LLMClient()
