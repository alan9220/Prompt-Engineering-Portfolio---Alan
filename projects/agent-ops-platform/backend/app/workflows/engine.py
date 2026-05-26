from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any
from uuid import uuid4

import structlog

from app.agents.executor import ExecutorAgent
from app.agents.research import ResearchAgent
from app.store.runs import RunRecord, get_run_store

logger = structlog.get_logger()


@dataclass
class WorkflowStepResult:
    step: str
    agent: str
    output: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkflowResult:
    run_id: str
    workflow: str
    status: str
    steps: list[WorkflowStepResult]
    final_output: str


class WorkflowEngine:
    """DAG-style orchestration for multi-agent internal automation."""

    def __init__(self) -> None:
        self.research = ResearchAgent()
        self.executor = ExecutorAgent()
        self.runs = get_run_store()

    async def run(self, workflow_name: str, input_text: str, *, metadata: dict[str, Any] | None = None) -> WorkflowResult:
        run_id = str(uuid4())
        meta = metadata or {}
        self.runs.create(
            RunRecord(
                id=run_id,
                workflow=workflow_name,
                status="running",
                input=input_text,
                metadata=meta,
            )
        )
        logger.info("workflow_started", run_id=run_id, workflow=workflow_name)

        try:
            if workflow_name == "incident_triage":
                result = await self._incident_triage(run_id, input_text)
            elif workflow_name == "engineering_intake":
                result = await self._engineering_intake(run_id, input_text)
            elif workflow_name == "knowledge_qa":
                result = await self._knowledge_qa(run_id, input_text)
            else:
                raise ValueError(f"Unknown workflow: {workflow_name}")

            self.runs.update(run_id, status="completed", output=result.final_output, steps=result.steps)
            return result
        except Exception as exc:  # noqa: BLE001
            self.runs.update(run_id, status="failed", output=str(exc))
            logger.exception("workflow_failed", run_id=run_id)
            raise

    async def _incident_triage(self, run_id: str, input_text: str) -> WorkflowResult:
        steps: list[WorkflowStepResult] = []

        research = await self.research.run(
            f"Incident report: {input_text}\nSearch runbooks for remediation steps."
        )
        steps.append(
            WorkflowStepResult(
                step="gather_context",
                agent="research",
                output=research.output,
                metadata={"tool_count": len(research.tool_results)},
            )
        )

        executor = await self.executor.run(
            f"Draft notification and recommended actions for:\n{input_text}",
            context=research.output,
        )
        steps.append(
            WorkflowStepResult(
                step="notify_and_plan",
                agent="executor",
                output=executor.output,
                metadata={"tool_count": len(executor.tool_results)},
            )
        )

        final = (
            f"## Incident Triage Summary (run {run_id[:8]})\n\n"
            f"### Research\n{research.output}\n\n"
            f"### Actions\n{executor.output}"
        )
        return WorkflowResult(
            run_id=run_id,
            workflow="incident_triage",
            status="completed",
            steps=steps,
            final_output=final,
        )

    async def _engineering_intake(self, run_id: str, input_text: str) -> WorkflowResult:
        steps: list[WorkflowStepResult] = []

        executor = await self.executor.run(
            f"Engineering intake request: {input_text}\n"
            "If a GitHub issue is referenced, fetch it. Then summarize scope and suggest next steps."
        )
        steps.append(
            WorkflowStepResult(
                step="intake_analysis",
                agent="executor",
                output=executor.output,
                metadata={"tool_count": len(executor.tool_results)},
            )
        )

        return WorkflowResult(
            run_id=run_id,
            workflow="engineering_intake",
            status="completed",
            steps=steps,
            final_output=executor.output,
        )

    async def _knowledge_qa(self, run_id: str, input_text: str) -> WorkflowResult:
        research = await self.research.run(input_text)
        steps = [
            WorkflowStepResult(
                step="answer",
                agent="research",
                output=research.output,
                metadata={"tool_count": len(research.tool_results)},
            )
        ]
        return WorkflowResult(
            run_id=run_id,
            workflow="knowledge_qa",
            status="completed",
            steps=steps,
            final_output=research.output,
        )

    def list_workflows(self) -> list[dict[str, Any]]:
        return [
            {
                "id": "incident_triage",
                "name": "Incident Triage",
                "description": "Research runbooks → notify stakeholders with a structured action plan.",
                "agents": ["research", "executor"],
            },
            {
                "id": "engineering_intake",
                "name": "Engineering Intake",
                "description": "Pull GitHub context and produce an execution-ready summary.",
                "agents": ["executor"],
            },
            {
                "id": "knowledge_qa",
                "name": "Knowledge Q&A",
                "description": "Semantic search over internal docs with cited answers.",
                "agents": ["research"],
            },
        ]


@lru_cache
def get_workflow_engine() -> WorkflowEngine:
    return WorkflowEngine()
