from __future__ import annotations

import pandas as pd

from app.domain.models import Insight, OverviewResponse
from app.services.risk import RiskService


class InsightService:
    def __init__(self, risk_service: RiskService) -> None:
        self.risk_service = risk_service

    def overview(self, df: pd.DataFrame) -> OverviewResponse:
        net_cash_flow = round(df["amount"].sum(), 2)
        monthly = df.assign(month=pd.to_datetime(df["booking_date"]).astype("datetime64[ns]").dt.to_period("M").astype(str))
        latest_month = monthly["month"].max()
        current = monthly.loc[monthly["month"] == latest_month]
        monthly_spend = round(abs(current.loc[current["amount"] < 0, "amount"].sum()), 2)
        monthly_income = round(current.loc[current["amount"] > 0, "amount"].sum(), 2)

        top_categories_df = (
            current.loc[current["amount"] < 0]
            .groupby("category")["amount"]
            .sum()
            .abs()
            .sort_values(ascending=False)
            .head(5)
            .reset_index(name="spend")
        )

        recurring_df = (
            df.loc[df["amount"] < 0]
            .groupby(["merchant", "category"])
            .size()
            .reset_index(name="occurrences")
            .query("occurrences >= 3")
            .sort_values("occurrences", ascending=False)
            .head(5)
        )

        spend_df = current.loc[current["amount"] < 0].copy()
        merchant_mean = spend_df.groupby("merchant")["amount"].transform("mean").abs().replace(0, 1)
        spend_df["anomaly_score"] = spend_df["amount"].abs() / merchant_mean
        anomalies_df = spend_df.sort_values("anomaly_score", ascending=False).head(3)

        insights = self._generate_insights(current, top_categories_df)

        return OverviewResponse(
            net_cash_flow=net_cash_flow,
            monthly_spend=monthly_spend,
            monthly_income=monthly_income,
            top_categories=top_categories_df.to_dict(orient="records"),
            recurring_merchants=recurring_df.to_dict(orient="records"),
            anomalies=anomalies_df[["transaction_id", "merchant", "amount", "category", "anomaly_score"]].round(2).to_dict(orient="records"),
            insights=insights,
        )

    def _generate_insights(self, current: pd.DataFrame, top_categories_df: pd.DataFrame) -> list[Insight]:
        insights: list[Insight] = []
        if not top_categories_df.empty:
            top = top_categories_df.iloc[0]
            insights.append(
                Insight(
                    title="Largest spend category",
                    summary=f"{top['category']} is the largest spending category this month.",
                    metric=f"{top['spend']:.2f} SEK",
                    recommendation="Review recurring and discretionary transactions in this category.",
                )
            )

        discretionary = current.loc[current["category"].isin(["Dining", "Entertainment", "Shopping"]), "amount"].sum()
        if discretionary < -2500:
            insights.append(
                Insight(
                    title="Discretionary spend pressure",
                    summary="Discretionary spending is elevated this month.",
                    metric=f"{abs(discretionary):.2f} SEK",
                    recommendation="Set a soft monthly cap and monitor weekly trend changes.",
                )
            )

        income = current.loc[current["amount"] > 0, "amount"].sum()
        spend = abs(current.loc[current["amount"] < 0, "amount"].sum())
        savings_rate = max(income - spend, 0) / income if income else 0
        insights.append(
            Insight(
                title="Savings position",
                summary="Estimated monthly savings rate based on current income and spend.",
                metric=f"{savings_rate:.0%}",
                recommendation="Target automatic transfers after salary events to preserve savings discipline.",
            )
        )
        return insights
