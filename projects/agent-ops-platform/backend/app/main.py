from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import get_settings
from app.logging_config import configure_logging
from app.rag.seed import seed_default_knowledge

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    configure_logging()
    await seed_default_knowledge()
    settings = get_settings()
    logger.info(
        "agent_ops_started",
        mock_llm=settings.mock_llm,
        vector_backend=settings.vector_backend,
    )
    yield


app = FastAPI(
    title="Agent Ops Platform",
    description=(
        "Production-style AI agent, RAG, and workflow automation API. "
        "Portfolio project by Alan Gabriel Medina Islas (alan.gmi@outlook.com)."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health")
async def root_health():
    return {"status": "ok"}
