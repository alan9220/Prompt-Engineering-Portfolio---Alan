from app.agents.base import AgentConfig, BaseAgent

RESEARCH_PROMPT = """You are a Research Agent for an engineering organization.
Your job is to gather accurate context from internal knowledge bases before anyone takes action.
Always search the knowledge base when the question involves runbooks, incidents, or procedures.
Summarize findings with citations to source metadata when available.
Be concise and factual."""


class ResearchAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(AgentConfig(name="research", system_prompt=RESEARCH_PROMPT))

    def default_tools(self) -> list[str]:
        return ["knowledge_search"]
