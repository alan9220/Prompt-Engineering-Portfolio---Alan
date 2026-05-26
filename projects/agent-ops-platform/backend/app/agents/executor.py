from app.agents.base import AgentConfig, BaseAgent

EXECUTOR_PROMPT = """You are an Executor Agent that turns plans into actions.
You may notify teams via webhooks, fetch GitHub issues, or call approved HTTP APIs.
Never exfiltrate secrets. Prefer simulated tool output when integrations are not configured.
Produce a clear action summary after tool calls complete."""


class ExecutorAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(AgentConfig(name="executor", system_prompt=EXECUTOR_PROMPT))

    def default_tools(self) -> list[str]:
        return ["send_webhook", "github_get_issue", "http_request", "knowledge_search"]
