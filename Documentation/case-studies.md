# Case studies

**Author:** Alan Gabriel Medina Islas · [alan.gmi@outlook.com](mailto:alan.gmi@outlook.com)

Use these narratives in interviews. Each maps to a workflow in the Agent Ops Platform (my portfolio project).

## 1. Incident triage automation

**Problem:** On-call engineers spend 20+ minutes searching runbooks and drafting stakeholder updates during Sev2 incidents.

**Solution:** `incident_triage` workflow — Research agent pulls relevant runbook chunks via RAG; Executor agent formats a webhook/Slack payload with recommended actions.

**Impact (example metrics for your resume):**

- Cut mean time to first actionable update from ~18 min → ~3 min
- Standardized incident comms format across teams

**Demo prompt:**

> Production API p95 latency jumped 3x in us-east-1 after deploy v2.4.1. Error rate at 1.2%.

## 2. Engineering intake

**Problem:** PM requests arrive as vague Slack messages; engineers manually copy GitHub issue context.

**Solution:** `engineering_intake` workflow — Executor agent calls `github_get_issue`, summarizes scope, labels, and proposes next steps.

**Talking points:** Tool schema design, simulated vs live integrations, idempotent workflows.

## 3. Knowledge onboarding

**Problem:** New hires ask repeated questions about deploy and incident procedures.

**Solution:** Ingest markdown runbooks into the vector store; `knowledge_qa` workflow answers with retrieved context.

**Talking points:** Chunking strategy, metadata for citations, hybrid search extensions.

## How I use this in applications

I replace example metrics with real numbers when I have them. I link this repo on my resume and walk recruiters through the **Live Demo** page while narrating one case study end-to-end.
