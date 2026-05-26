from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from typing import Any, Awaitable, Callable

import httpx
import structlog

from app.config import get_settings
from app.rag.service import get_knowledge_service

logger = structlog.get_logger()


@dataclass
class ToolResult:
    name: str
    success: bool
    output: Any
    error: str | None = None


ToolHandler = Callable[[dict[str, Any]], Awaitable[Any]]


class ToolRegistry:
    """Central registry for agent-callable tools."""

    def __init__(self) -> None:
        self._handlers: dict[str, ToolHandler] = {
            "knowledge_search": self._knowledge_search,
            "http_request": self._http_request,
            "send_webhook": self._send_webhook,
            "github_get_issue": self._github_get_issue,
        }

    def openai_schemas(self) -> list[dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": "knowledge_search",
                    "description": "Semantic search over internal runbooks and documentation.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string"},
                            "top_k": {"type": "integer", "default": 5},
                        },
                        "required": ["query"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "http_request",
                    "description": "Perform an HTTP GET/POST to an allowed API.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "method": {"type": "string", "enum": ["GET", "POST"]},
                            "url": {"type": "string"},
                            "json_body": {"type": "object"},
                        },
                        "required": ["method", "url"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "send_webhook",
                    "description": "Send a notification payload to the configured webhook URL.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string"},
                            "body": {"type": "string"},
                        },
                        "required": ["title", "body"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "github_get_issue",
                    "description": "Fetch a GitHub issue from the default repository.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "issue_number": {"type": "integer"},
                            "repo": {"type": "string"},
                        },
                        "required": ["issue_number"],
                    },
                },
            },
        ]

    async def execute(self, name: str, arguments: str | dict[str, Any]) -> ToolResult:
        if isinstance(arguments, str):
            try:
                args = json.loads(arguments) if arguments else {}
            except json.JSONDecodeError:
                return ToolResult(name=name, success=False, output=None, error="Invalid JSON arguments")
        else:
            args = arguments

        handler = self._handlers.get(name)
        if not handler:
            return ToolResult(name=name, success=False, output=None, error=f"Unknown tool: {name}")

        try:
            output = await handler(args)
            return ToolResult(name=name, success=True, output=output)
        except Exception as exc:  # noqa: BLE001 — surface tool errors to agent loop
            logger.exception("tool_failed", tool=name)
            return ToolResult(name=name, success=False, output=None, error=str(exc))

    async def _knowledge_search(self, args: dict[str, Any]) -> list[dict[str, Any]]:
        svc = get_knowledge_service()
        hits = await svc.search(query=args["query"], top_k=int(args.get("top_k", 5)))
        return [{"score": h.score, "text": h.text, "metadata": h.metadata} for h in hits]

    async def _http_request(self, args: dict[str, Any]) -> dict[str, Any]:
        method = args.get("method", "GET").upper()
        url = args["url"]
        if not url.startswith("https://"):
            raise ValueError("Only HTTPS URLs are permitted")
        async with httpx.AsyncClient(timeout=15.0) as client:
            if method == "GET":
                resp = await client.get(url)
            else:
                resp = await client.post(url, json=args.get("json_body"))
        return {"status_code": resp.status_code, "body": resp.text[:4000]}

    async def _send_webhook(self, args: dict[str, Any]) -> dict[str, Any]:
        settings = get_settings()
        url = settings.webhook_url
        payload = {"title": args["title"], "body": args["body"]}
        if not url:
            return {"simulated": True, "payload": payload, "message": "WEBHOOK_URL not configured"}
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(url, json=payload)
        return {"status_code": resp.status_code, "simulated": False}

    async def _github_get_issue(self, args: dict[str, Any]) -> dict[str, Any]:
        settings = get_settings()
        repo = args.get("repo") or settings.github_default_repo
        issue_number = int(args["issue_number"])
        if not repo:
            return {
                "simulated": True,
                "issue_number": issue_number,
                "title": "Sample engineering intake",
                "body": "Demo mode — set GITHUB_TOKEN and GITHUB_DEFAULT_REPO for live API calls.",
                "labels": ["agent-ops", "intake"],
            }
        if not settings.github_token:
            raise ValueError("GITHUB_TOKEN is required for live GitHub integration")

        owner, name = repo.split("/", 1)
        url = f"https://api.github.com/repos/{owner}/{name}/issues/{issue_number}"
        headers = {
            "Authorization": f"Bearer {settings.github_token}",
            "Accept": "application/vnd.github+json",
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()
            data = resp.json()
        return {
            "simulated": False,
            "number": data["number"],
            "title": data["title"],
            "body": data.get("body", "")[:2000],
            "state": data["state"],
            "labels": [l["name"] for l in data.get("labels", [])],
        }


@lru_cache
def get_tool_registry() -> ToolRegistry:
    return ToolRegistry()
