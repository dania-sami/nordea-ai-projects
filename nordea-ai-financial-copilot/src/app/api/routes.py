from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.core.container import services
from app.domain.models import ChatRequest, ChatResponse, ExplainRequest, ExplainResponse, HealthResponse, OverviewResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", environment=services["settings"].app_env)


@router.post("/ingest")
def ingest() -> dict:
    response = services["ingestion"].load(services["settings"].transaction_data_path)
    return response.model_dump()


@router.get("/overview", response_model=OverviewResponse)
def overview() -> OverviewResponse:
    df = services["repository"].all()
    if df.empty:
        raise HTTPException(status_code=400, detail="No data loaded. Call /ingest first.")
    return services["insights"].overview(df)


@router.post("/assistant", response_model=ChatResponse)
def assistant(request: ChatRequest) -> ChatResponse:
    df = services["repository"].all()
    if df.empty:
        raise HTTPException(status_code=400, detail="No data loaded. Call /ingest first.")
    return services["assistant"].answer(request.question, df)


@router.post("/explain", response_model=ExplainResponse)
def explain(request: ExplainRequest) -> ExplainResponse:
    df = services["repository"].all()
    if df.empty:
        raise HTTPException(status_code=400, detail="No data loaded. Call /ingest first.")
    try:
        return services["assistant"].explain_transaction(request.transaction_id, df)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
