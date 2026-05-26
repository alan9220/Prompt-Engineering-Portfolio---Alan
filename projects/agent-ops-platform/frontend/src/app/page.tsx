import Link from "next/link";
import { ArrowRight, CheckCircle2, Cpu, Database, Workflow } from "lucide-react";
import { highlights, isExternalUrl, jdMapping, site } from "@/lib/site";

export default function HomePage() {
  return (
    <div className="mx-auto max-w-6xl px-4 pb-16 pt-12">
      <section className="text-center">
        <p className="mb-4 inline-block rounded-full border border-accent/30 bg-accent/10 px-3 py-1 text-xs font-medium uppercase tracking-wider text-accent-muted">
          Senior AI Systems Engineer Portfolio
        </p>
        <h1 className="text-4xl font-bold tracking-tight text-white sm:text-5xl md:text-6xl">
          {site.name}
        </h1>
        <p className="mx-auto mt-4 max-w-2xl text-lg text-slate-400">{site.tagline}</p>
        <p className="mt-3 text-sm text-slate-500">
          <a href={`mailto:${site.email}`} className="hover:text-accent-muted">
            {site.email}
          </a>
        </p>
        <div className="mt-8 flex flex-wrap justify-center gap-3">
          <Link href="/demo" className="btn-primary">
            Open live demo <ArrowRight className="h-4 w-4" />
          </Link>
          {isExternalUrl(site.github) ? (
            <a href={site.github} className="btn-ghost">
              View source on GitHub
            </a>
          ) : (
            <a href={`mailto:${site.email}`} className="btn-ghost">
              Contact me
            </a>
          )}
        </div>
      </section>

      <section className="mt-20 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {highlights.map((item) => (
          <article key={item.title} className="card p-5">
            <h3 className="font-semibold text-white">{item.title}</h3>
            <p className="mt-2 text-sm leading-relaxed text-slate-400">{item.description}</p>
          </article>
        ))}
      </section>

      <section className="mt-20">
        <h2 className="text-2xl font-semibold text-white">Flagship: Agent Ops Platform</h2>
        <p className="mt-2 max-w-3xl text-slate-400">
          An internal automation layer—agents retrieve knowledge, call tools, and run multi-step
          workflows. Designed to mirror how modern teams embed AI as infrastructure, not a sidebar feature.
        </p>
        <div className="mt-8 grid gap-4 md:grid-cols-3">
          <div className="card flex gap-4 p-5">
            <Cpu className="h-8 w-8 shrink-0 text-accent" />
            <div>
              <h3 className="font-medium">Agent runtime</h3>
              <p className="mt-1 text-sm text-slate-400">
                Tool-calling loops with research & executor roles, traces, and iteration limits.
              </p>
            </div>
          </div>
          <div className="card flex gap-4 p-5">
            <Database className="h-8 w-8 shrink-0 text-mint" />
            <div>
              <h3 className="font-medium">RAG pipeline</h3>
              <p className="mt-1 text-sm text-slate-400">
                Chunking, embeddings, file-backed vectors locally, PgVector in Docker for production.
              </p>
            </div>
          </div>
          <div className="card flex gap-4 p-5">
            <Workflow className="h-8 w-8 shrink-0 text-amber-400" />
            <div>
              <h3 className="font-medium">Workflow engine</h3>
              <p className="mt-1 text-sm text-slate-400">
                Incident triage, engineering intake, and knowledge Q&A orchestrations.
              </p>
            </div>
          </div>
        </div>
      </section>

      <section className="mt-20 card overflow-hidden">
        <div className="border-b border-surface-border px-6 py-4">
          <h2 className="text-lg font-semibold">Job description alignment</h2>
        </div>
        <ul className="divide-y divide-surface-border">
          {jdMapping.map((row) => (
            <li key={row.req} className="flex flex-col gap-1 px-6 py-4 sm:flex-row sm:items-center sm:justify-between">
              <span className="text-slate-300">{row.req}</span>
              <span className="flex items-center gap-2 text-sm text-mint">
                <CheckCircle2 className="h-4 w-4 shrink-0" />
                {row.proof}
              </span>
            </li>
          ))}
        </ul>
      </section>

      <section className="mt-20 rounded-xl border border-dashed border-surface-border p-8 text-center">
        <h2 className="text-xl font-semibold">Run it locally in under 5 minutes</h2>
        <pre className="mx-auto mt-4 max-w-xl overflow-x-auto rounded-lg bg-black/40 p-4 text-left font-mono text-xs text-slate-300">
{`cd projects/agent-ops-platform/backend
pip install -r requirements.txt
uvicorn app.main:app --reload

cd ../frontend && npm install && npm run dev`}
        </pre>
        <p className="mt-4 text-sm text-slate-500">
          Demo mode works without API keys. Set OPENAI_API_KEY to enable live LLM + embeddings.
        </p>
      </section>
    </div>
  );
}
