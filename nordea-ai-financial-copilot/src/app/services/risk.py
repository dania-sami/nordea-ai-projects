from __future__ import annotations

from collections import defaultdict
from statistics import mean
from typing import List

import pandas as pd

from app.domain.models import RiskFlag, Transaction


class RiskService:
    def evaluate_transaction(self, transaction: Transaction, history: pd.DataFrame) -> List[RiskFlag]:
        flags: List[RiskFlag] = []

        if transaction.amount < -3000 and transaction.category.lower() in {"shopping", "travel", "entertainment"}:
            flags.append(
                RiskFlag(
                    risk_type="high_discretionary_spend",
                    severity="medium",
                    explanation="Large discretionary transaction detected.",
                    evidence=[f"Amount: {transaction.amount}", f"Category: {transaction.category}"],
                )
            )

        merchant_history = history.loc[history["merchant"] == transaction.merchant, "amount"].tolist()
        if len(merchant_history) >= 2:
            avg = mean(abs(value) for value in merchant_history)
            if abs(transaction.amount) > avg * 2.5:
                flags.append(
                    RiskFlag(
                        risk_type="merchant_outlier",
                        severity="high",
                        explanation="Transaction size is materially higher than usual for this merchant.",
                        evidence=[f"Historical avg: {avg:.2f}", f"Current amount: {abs(transaction.amount):.2f}"],
                    )
                )

        return flags

    def portfolio_flags(self, df: pd.DataFrame) -> List[RiskFlag]:
        flags: List[RiskFlag] = []
        by_month = df.assign(month=pd.to_datetime(df["booking_date"]).astype("datetime64[ns]").dt.to_period("M").astype(str))
        monthly_spend = by_month.loc[by_month["amount"] < 0].groupby("month")["amount"].sum().abs()
        if len(monthly_spend) >= 2 and monthly_spend.iloc[-1] > monthly_spend.iloc[-2] * 1.25:
            flags.append(
                RiskFlag(
                    risk_type="spend_acceleration",
                    severity="medium",
                    explanation="Monthly spend increased by more than 25% versus the previous month.",
                    evidence=[f"Previous month: {monthly_spend.iloc[-2]:.2f}", f"Current month: {monthly_spend.iloc[-1]:.2f}"],
                )
            )

        recurring = defaultdict(int)
        for _, row in df.loc[df["amount"] < 0].iterrows():
            recurring[row["merchant"]] += 1
        subscription_count = sum(1 for _, count in recurring.items() if count >= 3)
        if subscription_count >= 3:
            flags.append(
                RiskFlag(
                    risk_type="subscription_concentration",
                    severity="low",
                    explanation="Multiple recurring subscription-like charges detected.",
                    evidence=[f"Recurring merchants: {subscription_count}"],
                )
            )
        return flags
