"""
Standalone workflow orchestration pattern (extracted from Agent Ops Platform).

Author: Alan Gabriel Medina Islas <alan.gmi@outlook.com>

Demonstrates: typed steps, async execution, accumulated context, and error boundaries
without requiring the full FastAPI stack.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Awaitable, Callable


@dataclass
class StepResult:
    name: str
    output: str


@dataclass
class WorkflowContext:
    input: str
    artifacts: dict[str, str] = field(default_factory=dict)


StepFn = Callable[[WorkflowContext], Awaitable[str]]


class WorkflowOrchestrator:
    def __init__(self, steps: list[tuple[str, StepFn]]) -> None:
        self.steps = steps

    async def run(self, user_input: str) -> list[StepResult]:
        ctx = WorkflowContext(input=user_input)
        results: list[StepResult] = []

        for name, fn in self.steps:
            output = await fn(ctx)
            ctx.artifacts[name] = output
            results.append(StepResult(name=name, output=output))

        return results


# --- Example agents as plain async functions ---


async def research_step(ctx: WorkflowContext) -> str:
    # In production: call vector store + LLM
    return f"Found runbook guidance for: {ctx.input[:80]}..."


async def plan_step(ctx: WorkflowContext) -> str:
    research = ctx.artifacts.get("research", "")
    return f"Action plan based on research:\n{research}\n1. Scale replicas\n2. Monitor error budget"


async def main() -> None:
    orchestrator = WorkflowOrchestrator(
        [
            ("research", research_step),
            ("plan", plan_step),
        ]
    )
    results = await orchestrator.run("High API latency in production after deploy")
    for r in results:
        print(f"[{r.name}] {r.output}\n")


if __name__ == "__main__":
    asyncio.run(main())
