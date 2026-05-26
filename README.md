# AI Systems Engineering Portfolio

**Author:** [Alan Gabriel Medina Islas](AUTHOR.md) · [alan.gmi@outlook.com](mailto:alan.gmi@outlook.com)

Production-oriented examples for **Senior AI Systems Engineer** roles: multi-agent orchestration, RAG with vector search, API/tool integrations, and workflow automation—the same patterns teams use to multiply engineering output with LLMs.

## What this demonstrates (mapped to typical JD)

| Requirement | Where it lives |
|-------------|----------------|
| AI agents & LLM workflows | [`projects/agent-ops-platform/backend/app/agents/`](projects/agent-ops-platform/backend/app/agents/) |
| Retrieve → reason → act pipelines | [`projects/agent-ops-platform/backend/app/workflows/`](projects/agent-ops-platform/backend/app/workflows/) |
| Vector retrieval (file-backed + PgVector) | [`projects/agent-ops-platform/backend/app/rag/`](projects/agent-ops-platform/backend/app/rag/) |
| API & tool integration | [`projects/agent-ops-platform/backend/app/tools/`](projects/agent-ops-platform/backend/app/tools/) |
| Ship complex systems end-to-end | Full-stack platform + Docker Compose |
| AI-native development | Documented Claude/Cursor workflow in [`Documentation/ai-native-development.md`](Documentation/ai-native-development.md) |

## Flagship project: Agent Ops Platform

An **internal automation platform** that runs agent workflows against a knowledge base, calls external tools (HTTP, webhooks, GitHub), and exposes a dashboard for operators.

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Dashboard  │────▶│  FastAPI Gateway │────▶│ Workflow Engine │
│  (Next.js)  │     │  + Agent Runtime │     │ (DAG + state)   │
└─────────────┘     └────────┬─────────┘     └────────┬────────┘
                             │                        │
                    ┌────────▼────────┐      ┌────────▼────────┐
                    │  RAG / Vectors  │      │  Tool Registry  │
                    │ Memory/PgVector │      │ HTTP·GitHub·etc │
                    └─────────────────┘      └─────────────────┘
```

### Quick start (local, no API key)

Demo mode uses a deterministic mock LLM so recruiters can run everything in minutes.

```bash
# From repo root
cd projects/agent-ops-platform
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local

# Backend
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd ../frontend
npm install
npm run dev
```

Open **http://localhost:3000** — run a sample workflow, ingest docs into the knowledge base, and inspect agent traces.

### Full stack with Postgres + PgVector

```bash
# From projects/agent-ops-platform
docker compose up --build
```

- API: http://localhost:8000/docs  
- UI: http://localhost:3000  

Set `OPENAI_API_KEY` in `backend/.env` to use real embeddings and chat completions.

## Repository layout

```
AI-Engineering-Portfolio/
├── README.md                          ← You are here
├── Documentation/
│   ├── architecture.md
│   ├── case-studies.md
│   └── ai-native-development.md
├── CodeSamples/
│   └── workflow_orchestrator.py       ← Standalone orchestration pattern
└── projects/
    └── agent-ops-platform/            ← Flagship full-stack system
        ├── README.md
        ├── docker-compose.yml
        ├── backend/
        └── frontend/
```

## Case studies (high level)

1. **Incident triage workflow** — Research agent pulls runbooks from RAG → Executor agent drafts Slack/webhook payload → Human-in-the-loop approval gate.  
2. **Engineering intake automation** — GitHub tool fetches issue context → Planner agent decomposes tasks → Webhook notifies PM stack.  
3. **Knowledge onboarding** — Batch ingest PDFs/markdown → semantic search for new hires via dashboard.

Details: [`Documentation/case-studies.md`](Documentation/case-studies.md)

## Tech stack

- **Backend:** Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy, async HTTP  
- **Agents:** Tool-calling loop, structured outputs, trace logging  
- **Vectors:** File-backed cosine store (local), PostgreSQL + pgvector (Docker/production)  
- **Frontend:** Next.js 14, TypeScript, Tailwind CSS  
- **Ops:** Docker Compose, health checks, structured JSON logs  

## Contact

**Alan Gabriel Medina Islas**  
Email: [alan.gmi@outlook.com](mailto:alan.gmi@outlook.com)

Repository: [github.com/alan9220/Prompt-Engineering-Portfolio---Alan](https://github.com/alan9220/Prompt-Engineering-Portfolio---Alan)

## License

MIT — Copyright (c) Alan Gabriel Medina Islas. Use freely for interviews and demonstrations.
