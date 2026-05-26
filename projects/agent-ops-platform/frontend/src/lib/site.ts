/**
 * Portfolio owner — Alan Gabriel Medina Islas
 * Add GitHub/LinkedIn URLs when ready; email is the primary contact.
 */
export const site = {
  name: "Alan Gabriel Medina Islas",
  title: "Senior AI Systems Engineer",
  tagline: "Agents, RAG, and production workflows that multiply engineering output.",
  email: "alan.gmi@outlook.com",
  github: "https://github.com/alan9220/Prompt-Engineering-Portfolio---Alan",
  linkedin: "",
  resumeUrl: "",
};

export const highlights = [
  {
    title: "Multi-agent orchestration",
    description:
      "Research and executor agents chained in workflows with tool-calling loops, tracing, and guardrails.",
  },
  {
    title: "Vector RAG",
    description:
      "Pluggable file-backed and PgVector backends with chunking and semantic search.",
  },
  {
    title: "Integrations",
    description:
      "HTTP, webhooks, and GitHub tools registered in a central schema-driven registry.",
  },
  {
    title: "Ship-ready",
    description:
      "FastAPI + Next.js, Docker Compose, structured logs, health checks, and offline demo mode.",
  },
];

export const jdMapping = [
  { req: "AI agents / LLM workflows", proof: "Agent Ops Platform — 3 workflows, tool loops" },
  { req: "Claude / Codex fluency", proof: "Documented AI-native dev process" },
  { req: "Backend / APIs", proof: "FastAPI, async HTTP, GitHub integration" },
  { req: "Vector DB", proof: "Memory store + pgvector implementations" },
  { req: "Internal automation", proof: "Incident triage & engineering intake flows" },
];

export function isExternalUrl(url: string): boolean {
  return url.startsWith("http://") || url.startsWith("https://");
}
