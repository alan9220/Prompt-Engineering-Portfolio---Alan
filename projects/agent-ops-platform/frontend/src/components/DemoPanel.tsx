"use client";

import { useCallback, useEffect, useState } from "react";
import { Loader2, Play, Search } from "lucide-react";
import { api, type Health, type RunSummary, type WorkflowMeta, type WorkflowRunResult } from "@/lib/api";

const SAMPLE_INPUTS: Record<string, string> = {
  incident_triage:
    "Production API p95 latency jumped 3x in us-east-1 after deploy v2.4.1. Error rate at 1.2%.",
  engineering_intake:
    "Please triage GitHub issue #1 for the platform team and suggest implementation steps.",
  knowledge_qa: "What is the rollback procedure for production deployments?",
};

export function DemoPanel() {
  const [health, setHealth] = useState<Health | null>(null);
  const [workflows, setWorkflows] = useState<WorkflowMeta[]>([]);
  const [selected, setSelected] = useState("incident_triage");
  const [input, setInput] = useState(SAMPLE_INPUTS.incident_triage);
  const [result, setResult] = useState<WorkflowRunResult | null>(null);
  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [searchQuery, setSearchQuery] = useState("high latency runbook");
  const [searchHits, setSearchHits] = useState<{ text: string; score: number }[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      const [h, w, r] = await Promise.all([
        api.health(),
        api.workflows(),
        api.listRuns(),
      ]);
      setHealth(h);
      setWorkflows(w);
      setRuns(r);
      setError(null);
    } catch (e) {
      setError(
        e instanceof Error
          ? e.message
          : "Cannot reach API. Start backend: uvicorn app.main:app --reload"
      );
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  async function runWorkflow() {
    setLoading(true);
    setError(null);
    try {
      const res = await api.runWorkflow(selected, input);
      setResult(res);
      await refresh();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Workflow failed");
    } finally {
      setLoading(false);
    }
  }

  async function runSearch() {
    setLoading(true);
    setError(null);
    try {
      const res = await api.searchKnowledge(searchQuery);
      setSearchHits(res.hits.map((h) => ({ text: h.text, score: h.score })));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Search failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mt-8 space-y-8">
      {error && (
        <div className="rounded-lg border border-red-500/40 bg-red-500/10 px-4 py-3 text-sm text-red-200">
          {error}
        </div>
      )}

      <div className="card p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="font-semibold">API status</h2>
          {health ? (
            <span className="font-mono text-xs text-slate-400">
              {health.status} · mock_llm={String(health.mock_llm)} · {health.vector_backend}
            </span>
          ) : (
            <Loader2 className="h-4 w-4 animate-spin text-slate-500" />
          )}
        </div>
      </div>

      <div className="grid gap-8 lg:grid-cols-2">
        <div className="card p-5">
          <h2 className="font-semibold">Run workflow</h2>
          <label className="mt-4 block text-xs uppercase tracking-wide text-slate-500">
            Workflow
          </label>
          <select
            className="input mt-1"
            value={selected}
            onChange={(e) => {
              const id = e.target.value;
              setSelected(id);
              setInput(SAMPLE_INPUTS[id] || "");
            }}
          >
            {workflows.map((w) => (
              <option key={w.id} value={w.id}>
                {w.name}
              </option>
            ))}
          </select>
          <label className="mt-4 block text-xs uppercase tracking-wide text-slate-500">
            Input
          </label>
          <textarea
            className="input mt-1 min-h-[120px] font-mono text-xs"
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <button
            type="button"
            className="btn-primary mt-4 w-full"
            onClick={runWorkflow}
            disabled={loading}
          >
            {loading ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Play className="h-4 w-4" />
            )}
            Execute workflow
          </button>
        </div>

        <div className="card p-5">
          <h2 className="font-semibold">Knowledge search</h2>
          <input
            className="input mt-4"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
          <button
            type="button"
            className="btn-ghost mt-3 w-full"
            onClick={runSearch}
            disabled={loading}
          >
            <Search className="h-4 w-4" /> Search runbooks
          </button>
          <ul className="mt-4 space-y-3">
            {searchHits.map((h, i) => (
              <li
                key={i}
                className="rounded-lg border border-surface-border bg-black/20 p-3 text-xs text-slate-300"
              >
                <span className="text-mint">score {(h.score * 100).toFixed(0)}%</span>
                <pre className="mt-2 whitespace-pre-wrap font-mono">{h.text.slice(0, 280)}…</pre>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {result && (
        <div className="card p-5">
          <h2 className="font-semibold">Latest result · {result.run_id.slice(0, 8)}</h2>
          <div className="mt-4 grid gap-3 md:grid-cols-2">
            {result.steps.map((s) => (
              <div key={s.step} className="rounded-lg border border-surface-border p-3">
                <p className="text-xs text-accent-muted">
                  {s.step} · {s.agent}
                </p>
                <pre className="mt-2 max-h-40 overflow-auto whitespace-pre-wrap font-mono text-xs text-slate-400">
                  {s.output || "(tool calls only)"}
                </pre>
              </div>
            ))}
          </div>
          <pre className="mt-4 max-h-64 overflow-auto whitespace-pre-wrap rounded-lg bg-black/30 p-4 font-mono text-xs text-slate-300">
            {result.final_output}
          </pre>
        </div>
      )}

      <div className="card p-5">
        <h2 className="font-semibold">Recent runs</h2>
        <ul className="mt-4 divide-y divide-surface-border">
          {runs.length === 0 && (
            <li className="py-4 text-sm text-slate-500">No runs yet — execute a workflow above.</li>
          )}
          {runs.map((r) => (
            <li key={r.id} className="py-3 text-sm">
              <div className="flex flex-wrap justify-between gap-2">
                <span className="font-mono text-xs text-slate-500">{r.id.slice(0, 8)}</span>
                <span
                  className={
                    r.status === "completed" ? "text-mint" : "text-amber-400"
                  }
                >
                  {r.status}
                </span>
              </div>
              <p className="mt-1 text-slate-400">
                <strong className="text-slate-300">{r.workflow}</strong> — {r.input}
              </p>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
