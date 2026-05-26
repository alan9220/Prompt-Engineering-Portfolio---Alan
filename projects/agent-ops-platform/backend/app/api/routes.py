from fastapi import APIRouter, HTTPException

from app.agents.executor import ExecutorAgent
from app.agents.research import ResearchAgent
from app.api.schemas import (
    AgentRunRequest,
    AgentRunResponse,
    HealthResponse,
    IngestRequest,
    IngestResponse,
    RunSummary,
    SearchHit,
    SearchRequest,
    SearchResponse,
    WorkflowRunRequest,
    WorkflowRunResponse,
    WorkflowStepResponse,
)
from app.config import get_settings
from app.rag.service import get_knowledge_service
from app.store.runs import get_run_store
from app.workflows.engine import get_workflow_engine

router = APIRouter(prefix="/api/v1")


@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        mock_llm=settings.mock_llm,
        vector_backend=settings.vector_backend,
    )


@router.get("/workflows", tags=["workflows"])
async def list_workflows() -> list[dict]:
    return get_workflow_engine().list_workflows()


@router.post("/workflows/run", response_model=WorkflowRunResponse, tags=["workflows"])
async def run_workflow(body: WorkflowRunRequest) -> WorkflowRunResponse:
    engine = get_workflow_engine()
    try:
        result = await engine.run(body.workflow, body.input, metadata=body.metadata)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return WorkflowRunResponse(
        run_id=result.run_id,
        workflow=result.workflow,
        status=result.status,
        steps=[
            WorkflowStepResponse(
                step=s.step,
                agent=s.agent,
                output=s.output,
                metadata=s.metadata,
            )
            for s in result.steps
        ],
        final_output=result.final_output,
    )


@router.get("/runs", response_model=list[RunSummary], tags=["workflows"])
async def list_runs() -> list[RunSummary]:
    store = get_run_store()
    return [
        RunSummary(
            id=r.id,
            workflow=r.workflow,
            status=r.status,
            input=r.input[:200],
            output=r.output[:500],
            created_at=r.created_at,
        )
        for r in store.list_recent()
    ]


@router.post("/agents/run", response_model=AgentRunResponse, tags=["agents"])
async def run_agent(body: AgentRunRequest) -> AgentRunResponse:
    agents = {
        "research": ResearchAgent(),
        "executor": ExecutorAgent(),
    }
    agent = agents.get(body.agent)
    if not agent:
        raise HTTPException(status_code=400, detail=f"Unknown agent: {body.agent}")

    result = await agent.run(body.message, context=body.context)
    return AgentRunResponse(
        agent=result.agent,
        output=result.output,
        tool_calls=len(result.tool_results),
    )


@router.post("/knowledge/ingest", response_model=IngestResponse, tags=["knowledge"])
async def ingest_knowledge(body: IngestRequest) -> IngestResponse:
    doc_id = await get_knowledge_service().ingest(
        text=body.text,
        source=body.source,
        metadata=body.metadata,
    )
    return IngestResponse(document_id=doc_id)


@router.post("/knowledge/search", response_model=SearchResponse, tags=["knowledge"])
async def search_knowledge(body: SearchRequest) -> SearchResponse:
    hits = await get_knowledge_service().search(query=body.query, top_k=body.top_k)
    return SearchResponse(
        hits=[
            SearchHit(id=h.id, text=h.text, score=h.score, metadata=h.metadata)
            for h in hits
        ]
    )
