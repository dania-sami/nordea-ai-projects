from __future__ import annotations

import pandas as pd

from app.domain.models import Transaction


class TransactionRepository:
    def __init__(self) -> None:
        self._df = pd.DataFrame()

    def load_csv(self, path: str) -> int:
        df = pd.read_csv(path)
        df["booking_date"] = pd.to_datetime(df["booking_date"]).dt.date
        self._df = df.sort_values("booking_date").reset_index(drop=True)
        return len(self._df)

    def all(self) -> pd.DataFrame:
        return self._df.copy()

    def get(self, transaction_id: str) -> Transaction:
        row = self._df.loc[self._df["transaction_id"] == transaction_id]
        if row.empty:
            raise KeyError(f"Transaction '{transaction_id}' not found")
        return Transaction(**row.iloc[0].to_dict())
