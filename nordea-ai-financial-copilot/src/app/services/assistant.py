from __future__ import annotations

from typing import List

import pandas as pd

from app.domain.models import ChatResponse, ExplainResponse
from app.providers.llm.base import BaseLLMProvider
from app.services.retrieval import KnowledgeRetriever
from app.services.risk import RiskService


class AssistantService:
    def __init__(
        self,
        retriever: KnowledgeRetriever,
        risk_service: RiskService,
        llm_provider: BaseLLMProvider,
    ) -> None:
        self.retriever = retriever
        self.risk_service = risk_service
        self.llm_provider = llm_provider

    def answer(self, question: str, df: pd.DataFrame) -> ChatResponse:
        supporting_facts = self._facts_for_question(question, df)
        policies = self.retriever.search(question)
        flags = self.risk_service.portfolio_flags(df)
        prompt = f"Question: {question}\nFacts: {supporting_facts}\nPolicies: {policies}"
        model_text = self.llm_provider.generate(prompt)
        answer = self._compose_answer(question, supporting_facts, policies, model_text)
        return ChatResponse(
            answer=answer,
            supporting_facts=supporting_facts,
            related_policies=policies,
            flags=flags,
        )

    def explain_transaction(self, transaction_id: str, df: pd.DataFrame) -> ExplainResponse:
        row = df.loc[df["transaction_id"] == transaction_id]
        if row.empty:
            raise KeyError(f"Transaction '{transaction_id}' not found")
        tx = row.iloc[0].to_dict()
        related = (
            df.loc[df["merchant"] == tx["merchant"], ["transaction_id", "booking_date", "amount", "merchant"]]
            .tail(5)
            .to_dict(orient="records")
        )
        flags = self.risk_service.evaluate_transaction(type("Tx", (), tx)(), df)
        policies = self.retriever.search(f"{tx['category']} spend risk controls")
        explanation = (
            f"Transaction {transaction_id} is categorized as {tx['category']} with an amount of {tx['amount']} {tx['currency']}. "
            f"It was compared against merchant history, category behavior, and portfolio-level spend patterns."
        )
        return ExplainResponse(
            transaction_id=transaction_id,
            explanation=explanation,
            flags=flags,
            related_transactions=related,
            policy_notes=policies,
        )

    def _facts_for_question(self, question: str, df: pd.DataFrame) -> List[str]:
        question_lower = question.lower()
        monthly = df.assign(month=pd.to_datetime(df["booking_date"]).astype("datetime64[ns]").dt.to_period("M").astype(str))
        latest_month = monthly["month"].max()
        current = monthly.loc[monthly["month"] == latest_month]

        facts: List[str] = []
        if "save" in question_lower or "saving" in question_lower:
            spend = abs(current.loc[current["amount"] < 0, "amount"].sum())
            income = current.loc[current["amount"] > 0, "amount"].sum()
            facts.append(f"Current month income: {income:.2f} SEK")
            facts.append(f"Current month spend: {spend:.2f} SEK")

        if "increase" in question_lower or "higher" in question_lower:
            spend_by_cat = current.loc[current["amount"] < 0].groupby("category")["amount"].sum().abs().sort_values(ascending=False)
            if not spend_by_cat.empty:
                facts.append(f"Top spend category this month: {spend_by_cat.index[0]} ({spend_by_cat.iloc[0]:.2f} SEK)")

        recurring = (
            df.loc[df["amount"] < 0]
            .groupby("merchant")
            .size()
            .reset_index(name="occurrences")
            .query("occurrences >= 3")
            .sort_values("occurrences", ascending=False)
            .head(3)
        )
        for _, row in recurring.iterrows():
            facts.append(f"Recurring merchant detected: {row['merchant']} ({row['occurrences']} transactions)")

        if not facts:
            facts.append("The account history shows stable income inflows with several recurring charges and discretionary categories.")
        return facts[:5]

    def _compose_answer(self, question: str, facts: List[str], policies: List[str], model_text: str) -> str:
        facts_text = " ".join(facts[:3])
        policy_text = policies[0] if policies else "No additional policy note was retrieved."
        return (
            f"For '{question}', the current signal suggests focusing on the largest spend drivers and recurring charges. "
            f"{facts_text} {model_text} Policy context: {policy_text}"
        )
