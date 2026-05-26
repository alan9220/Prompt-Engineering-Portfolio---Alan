"""Seed sample runbooks so demos work out of the box."""

import structlog

from app.rag.service import get_knowledge_service

logger = structlog.get_logger()

SAMPLES = [
    {
        "source": "runbook/high-latency",
        "text": """
# High API Latency Runbook

1. Check Grafana dashboard `api-golden-signals` for p95 latency spike.
2. Correlate with recent deployments in the last 60 minutes.
3. Scale API replicas if CPU > 70% for 5 minutes.
4. If database connection pool saturated, enable read replica routing.
5. Escalate to platform on-call if error rate exceeds 2% for 10 minutes.
""",
    },
    {
        "source": "runbook/deploy-rollback",
        "text": """
# Deployment Rollback Procedure

Use `deploy rollback --env production --release PREVIOUS` via the internal CLI.
Verify health checks pass on all regions before closing the incident.
Post a summary to #incidents with root cause hypothesis and customer impact.
""",
    },
    {
        "source": "policy/agent-usage",
        "text": """
# Agent Automation Policy

Agents may read internal documentation and post to approved webhooks only.
Production changes require human approval. Never include secrets in prompts or tool payloads.
""",
    },
]

_seeded = False


async def seed_default_knowledge() -> None:
    global _seeded
    if _seeded:
        return
    svc = get_knowledge_service()
    for sample in SAMPLES:
        await svc.ingest(text=sample["text"], source=sample["source"])
    _seeded = True
    logger.info("default_knowledge_seeded", documents=len(SAMPLES))
