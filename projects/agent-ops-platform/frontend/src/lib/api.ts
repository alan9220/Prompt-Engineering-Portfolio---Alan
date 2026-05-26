const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
    cache: "no-store",
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(detail || `Request failed: ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export type WorkflowMeta = {
  id: string;
  name: string;
  description: string;
  agents: string[];
};

export type WorkflowRunResult = {
  run_id: string;
  workflow: string;
  status: string;
  steps: { step: string; agent: string; output: string; metadata: Record<string, unknown> }[];
  final_output: string;
};

export type RunSummary = {
  id: string;
  workflow: string;
  status: string;
  input: string;
  output: string;
  created_at: string;
};

export type SearchHit = {
  id: string;
  text: string;
  score: number;
  metadata: Record<string, unknown>;
};

export type Health = {
  status: string;
  mock_llm: boolean;
  vector_backend: string;
};

export const api = {
  health: () => request<Health>("/api/v1/health"),
  workflows: () => request<WorkflowMeta[]>("/api/v1/workflows"),
  runWorkflow: (workflow: string, input: string) =>
    request<WorkflowRunResult>("/api/v1/workflows/run", {
      method: "POST",
      body: JSON.stringify({ workflow, input }),
    }),
  listRuns: () => request<RunSummary[]>("/api/v1/runs"),
  searchKnowledge: (query: string, top_k = 5) =>
    request<{ hits: SearchHit[] }>("/api/v1/knowledge/search", {
      method: "POST",
      body: JSON.stringify({ query, top_k }),
    }),
  ingestKnowledge: (text: string, source = "dashboard") =>
    request<{ document_id: string }>("/api/v1/knowledge/ingest", {
      method: "POST",
      body: JSON.stringify({ text, source }),
    }),
};
