from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field


class Transaction(BaseModel):
    transaction_id: str
    booking_date: date
    amount: float = Field(..., description="Negative for spend, positive for income")
    category: str
    merchant: str
    description: str
    account_id: str
    country: str
    currency: str = "SEK"


class Insight(BaseModel):
    title: str
    summary: str
    metric: str
    recommendation: str


class RiskFlag(BaseModel):
    risk_type: str
    severity: str
    explanation: str
    evidence: List[str]


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    supporting_facts: List[str]
    related_policies: List[str]
    flags: List[RiskFlag]


class IngestionResponse(BaseModel):
    rows_loaded: int
    accounts: int
    categories: int


class HealthResponse(BaseModel):
    status: str
    environment: str


class OverviewResponse(BaseModel):
    net_cash_flow: float
    monthly_spend: float
    monthly_income: float
    top_categories: List[dict]
    recurring_merchants: List[dict]
    anomalies: List[dict]
    insights: List[Insight]


class ExplainRequest(BaseModel):
    transaction_id: str


class ExplainResponse(BaseModel):
    transaction_id: str
    explanation: str
    flags: List[RiskFlag]
    related_transactions: List[dict]
    policy_notes: List[str]
