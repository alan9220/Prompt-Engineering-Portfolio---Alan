# Architecture — Agent Ops Platform

**Author:** Alan Gabriel Medina Islas · [alan.gmi@outlook.com](mailto:alan.gmi@outlook.com)

## Goals

This portfolio project (built by me) demonstrates how I embed LLMs as infrastructure in production-style systems:

- Autonomous **retrieve → reason → act** loops
- **Multi-agent** workflows with clear role separation
- **Vector search** over institutional knowledge
- **Tool integrations** with guardrails
- **Shippable** full-stack delivery (API, UI, Docker)

## Component overview

| Layer | Technology | Responsibility |
|-------|------------|----------------|
| Dashboard | Next.js 14, Tailwind | Demos, JD mapping, operator UX |
| API | FastAPI, Pydantic v2 | REST gateway, validation, CORS |
| Agents | Python async | Tool-calling loops, tracing |
| Workflows | Python | Multi-step orchestration |
| RAG | Memory file store / pgvector | Ingest, chunk, embed, search |
| LLM | OpenAI (optional mock) | Chat + embeddings |
| Tools | httpx | Knowledge, HTTP, webhooks, GitHub |

## Agent loop

```
User / Workflow input
        │
        ▼
   ┌─────────┐
   │   LLM   │◀──────────────────┐
   └────┬────┘                   │
        │ tool_calls?            │ tool results
        ▼ yes                    │
   ┌─────────┐                   │
   │  Tools  │───────────────────┘
   └────┬────┘
        │ no
        ▼
   Final output
```

**Research agent** — read-only tools (`knowledge_search`).

**Executor agent** — side effects (`send_webhook`, `github_get_issue`, `http_request`).

## Workflow: incident triage

1. **gather_context** — Research agent searches runbooks for latency / error patterns.
2. **notify_and_plan** — Executor agent drafts webhook payload and action summary using research context.

## Vector backends

### Memory store (default)

File-backed JSON persistence under `data/vectors.json`. Pure Python + NumPy — runs on Windows/macOS/Linux without native build tools.

### PgVector (production path)

`docker compose` starts Postgres 16 with the vector extension. SQLAlchemy models store chunks with cosine distance queries. Embeddings are padded/truncated to 384 dimensions for compatibility with mock embeddings.

Switch via `VECTOR_BACKEND=pgvector` and `DATABASE_URL`.

## Security notes (portfolio)

- HTTP tool allows **HTTPS only**
- Webhooks simulate when `WEBHOOK_URL` is unset
- GitHub returns sample data without token
- Secrets via environment variables only

## Extension points

- Persist runs to Postgres
- Human-in-the-loop approval step before webhooks
- LangGraph / Temporal for long-running workflows
- Observability: OpenTelemetry spans per tool call
