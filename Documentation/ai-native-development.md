# AI-native development process

**Author:** Alan Gabriel Medina Islas · [alan.gmi@outlook.com](mailto:alan.gmi@outlook.com)

This document describes how **I** build with AI coding tools — a common requirement in Senior AI Systems Engineer job descriptions.

## How I built this repository

1. **Architecture first** — I defined agents, workflows, RAG, and tool boundaries before implementation.
2. **Cursor / Claude for acceleration** — I used AI assistants to scaffold boilerplate, API routes, and UI; I reviewed everything for security and API contracts.
3. **Mock-first demos** — `MOCK_LLM=true` lets recruiters run the project without API keys; I switch to OpenAI for production-style behavior when needed.
4. **Iterative hardening** — HTTPS-only tools, iteration caps on agent loops, structured logging.

## Practices I follow on the job

| Practice | Why it matters |
|----------|----------------|
| Small, reviewable PRs | AI generates fast; I verify correctness |
| Explicit tool schemas | Reduces hallucinated parameters |
| Trace logging per tool call | Debuggability in production |
| Offline / mock modes | CI and demos without spend |
| Eval hooks (extend here) | Regression-test prompt + tool changes |

## Prompt patterns used in Agent Ops

- **Role separation** — Research vs executor system prompts
- **Context injection** — Executor receives research output as a second system message
- **Tool choice discipline** — Each agent exposes only the tools it needs

## What I say in interviews

> "I don't use AI to write code blindly—I use it to explore design options and ship scaffolding faster, while I own architecture, security boundaries, and production behavior. This repo is my work: the agent loop and vector pipeline are production patterns; mock mode is deliberate for operability."

My toolchain includes Cursor, Claude, and Codex-style assistants, always with human review before merge.
