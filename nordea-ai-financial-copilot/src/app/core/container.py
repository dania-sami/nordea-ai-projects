from __future__ import annotations

from app.core.config import settings
from app.providers.llm.mock_provider import MockLLMProvider
from app.repositories.transactions import TransactionRepository
from app.services.assistant import AssistantService
from app.services.ingestion import IngestionService
from app.services.insights import InsightService
from app.services.retrieval import KnowledgeRetriever
from app.services.risk import RiskService


def build_services() -> dict:
    repository = TransactionRepository()
    risk_service = RiskService()
    return {
        "settings": settings,
        "repository": repository,
        "ingestion": IngestionService(repository),
        "insights": InsightService(risk_service),
        "assistant": AssistantService(
            retriever=KnowledgeRetriever(settings.knowledge_base_path),
            risk_service=risk_service,
            llm_provider=MockLLMProvider(),
        ),
    }


services = build_services()
