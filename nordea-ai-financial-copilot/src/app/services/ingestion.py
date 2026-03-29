from __future__ import annotations

from app.domain.models import IngestionResponse
from app.repositories.transactions import TransactionRepository


class IngestionService:
    def __init__(self, repository: TransactionRepository) -> None:
        self.repository = repository

    def load(self, path: str) -> IngestionResponse:
        rows = self.repository.load_csv(path)
        df = self.repository.all()
        return IngestionResponse(
            rows_loaded=rows,
            accounts=df["account_id"].nunique(),
            categories=df["category"].nunique(),
        )
