from __future__ import annotations

import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

import structlog

from app.llm.client import get_llm_client
from app.tools.registry import ToolResult, get_tool_registry

logger = structlog.get_logger()

MAX_TOOL_ITERATIONS = 6


@dataclass
class AgentConfig:
    name: str
    system_prompt: str
    max_iterations: int = MAX_TOOL_ITERATIONS


@dataclass
class AgentTrace:
    role: str
    content: str
    tool_calls: list[dict[str, Any]] | None = None


@dataclass
class AgentResult:
    agent: str
    output: str
    traces: list[AgentTrace] = field(default_factory=list)
    tool_results: list[ToolResult] = field(default_factory=list)


class BaseAgent(ABC):
    def __init__(self, config: AgentConfig) -> None:
        self.config = config
        self.llm = get_llm_client()
        self.tools = get_tool_registry()

    @abstractmethod
    def default_tools(self) -> list[str]:
        """Subset of tool names this agent may call."""

    async def run(self, user_message: str, *, context: str = "") -> AgentResult:
        traces: list[AgentTrace] = []
        tool_results: list[ToolResult] = []
        allowed = set(self.default_tools())
        schemas = [s for s in self.tools.openai_schemas() if s["function"]["name"] in allowed]

        messages: list[dict[str, str]] = [
            {"role": "system", "content": self.config.system_prompt},
        ]
        if context:
            messages.append({"role": "system", "content": f"Context:\n{context}"})
        messages.append({"role": "user", "content": user_message})

        final_content = ""

        for iteration in range(self.config.max_iterations):
            response = await self.llm.chat(messages, tools=schemas or None)
            traces.append(
                AgentTrace(
                    role="assistant",
                    content=response.get("content", ""),
                    tool_calls=response.get("tool_calls"),
                )
            )

            tool_calls = response.get("tool_calls")
            if not tool_calls:
                final_content = response.get("content", "")
                break

            messages.append(
                {
                    "role": "assistant",
                    "content": response.get("content") or "",
                    "tool_calls": tool_calls,
                }
            )

            for call in tool_calls:
                fn = call["function"]
                result = await self.tools.execute(fn["name"], fn["arguments"])
                tool_results.append(result)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call["id"],
                        "content": json.dumps(
                            {"success": result.success, "output": result.output, "error": result.error}
                        ),
                    }
                )
                logger.info(
                    "agent_tool_executed",
                    agent=self.config.name,
                    tool=fn["name"],
                    iteration=iteration,
                    success=result.success,
                )
        else:
            final_content = "Agent reached maximum tool iterations without a final answer."

        return AgentResult(
            agent=self.config.name,
            output=final_content,
            traces=traces,
            tool_results=tool_results,
        )
