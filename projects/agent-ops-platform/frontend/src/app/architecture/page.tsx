export const metadata = {
  title: "Architecture | Agent Ops",
};

export default function ArchitecturePage() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <h1 className="text-3xl font-bold text-white">System architecture</h1>
      <p className="mt-2 text-slate-400">
        Production-oriented layout for internal AI automation — the same patterns used to multiply
        engineering output with agents and LLM workflows.
      </p>

      <pre className="card mt-8 overflow-x-auto p-6 font-mono text-xs leading-relaxed text-slate-300">
{`┌─────────────────────────────────────────────────────────────┐
│                    Next.js Dashboard                         │
│         Overview · Live Demo · Run history                   │
└───────────────────────────┬─────────────────────────────────┘
                            │ REST
┌───────────────────────────▼─────────────────────────────────┐
│                   FastAPI Gateway                            │
│   /workflows  /agents  /knowledge  /runs  /health            │
└───────┬───────────────────────────────┬─────────────────────┘
        │                               │
┌───────▼────────┐              ┌───────▼────────┐
│ WorkflowEngine │              │ Agent Runtime  │
│  DAG steps     │──────────────│ tool-call loop │
└───────┬────────┘              └───────┬────────┘
        │                               │
        │         ┌─────────────────────┤
        │         │                     │
┌───────▼─────────▼──┐          ┌───────▼────────┐
│  KnowledgeService  │          │  ToolRegistry  │
│  chunk · embed     │          │ HTTP·GH·hook   │
└───────┬────────────┘          └────────────────┘
        │
   ┌────┴────┐
   │ Chroma  │  local / demo
   │ PgVector│  Docker production path
   └─────────┘`}
      </pre>

      <section className="mt-12 space-y-6 text-slate-300">
        <article className="card p-5">
          <h2 className="font-semibold text-white">Agent design</h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-400">
            Agents share a base loop: LLM proposes tool calls → registry executes → results feed back
            until a final answer or iteration cap. Research and executor roles separate retrieval from
            side-effecting actions (webhooks, GitHub).
          </p>
        </article>
        <article className="card p-5">
          <h2 className="font-semibold text-white">RAG pipeline</h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-400">
            Documents are chunked with overlap, embedded via OpenAI or deterministic mock vectors,
            and stored in Chroma or Postgres pgvector. Search is exposed to agents and the dashboard.
          </p>
        </article>
        <article className="card p-5">
          <h2 className="font-semibold text-white">Operational concerns</h2>
          <ul className="mt-2 list-inside list-disc text-sm text-slate-400">
            <li>MOCK_LLM for recruiter-friendly offline demos</li>
            <li>Structured JSON logs via structlog</li>
            <li>CORS, health checks, Docker Compose for full stack</li>
            <li>HTTPS-only tool URLs; webhook simulation when unset</li>
          </ul>
        </article>
      </section>

      <p className="mt-8 text-sm text-slate-500">
        Full write-up: <code className="text-slate-400">Documentation/architecture.md</code> at the
        repository root.
      </p>
    </div>
  );
}
