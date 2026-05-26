# Agent Ops Platform

**Author:** Alan Gabriel Medina Islas · [alan.gmi@outlook.com](mailto:alan.gmi@outlook.com)

Internal AI automation platform: agents, RAG, workflows, and integrations. Flagship project in my [AI Systems Engineering Portfolio](../../README.md).

## Run locally

```bash
cp backend/.env.example backend/.env
cd backend && python -m venv .venv && pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

```bash
cp frontend/.env.example frontend/.env.local
cd frontend && npm install && npm run dev
```

## Run with Docker

```bash
docker compose up --build
```

## API highlights

| Endpoint | Description |
|----------|-------------|
| `POST /api/v1/workflows/run` | Execute a named workflow |
| `POST /api/v1/knowledge/ingest` | Ingest text into vector store |
| `POST /api/v1/knowledge/search` | Semantic search |
| `POST /api/v1/agents/run` | Run a single agent with tools |
| `GET /api/v1/runs` | List recent workflow runs |

Interactive docs: http://localhost:8000/docs
