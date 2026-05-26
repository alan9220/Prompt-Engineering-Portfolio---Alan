from typing import Any

from pydantic import BaseModel, Field


class WorkflowRunRequest(BaseModel):
    workflow: str = Field(..., examples=["incident_triage"])
    input: str = Field(..., min_length=3)
    metadata: dict[str, Any] = Field(default_factory=dict)


class WorkflowStepResponse(BaseModel):
    step: str
    agent: str
    output: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class WorkflowRunResponse(BaseModel):
    run_id: str
    workflow: str
    status: str
    steps: list[WorkflowStepResponse]
    final_output: str


class AgentRunRequest(BaseModel):
    agent: str = Field(..., examples=["research"])
    message: str
    context: str = ""


class AgentRunResponse(BaseModel):
    agent: str
    output: str
    tool_calls: int


class IngestRequest(BaseModel):
    text: str = Field(..., min_length=10)
    source: str = "manual"
    metadata: dict[str, Any] = Field(default_factory=dict)


class IngestResponse(BaseModel):
    document_id: str


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class SearchHit(BaseModel):
    id: str
    text: str
    score: float
    metadata: dict[str, Any]


class SearchResponse(BaseModel):
    hits: list[SearchHit]


class RunSummary(BaseModel):
    id: str
    workflow: str
    status: str
    input: str
    output: str
    created_at: str


class HealthResponse(BaseModel):
    status: str
    mock_llm: bool
    vector_backend: str
