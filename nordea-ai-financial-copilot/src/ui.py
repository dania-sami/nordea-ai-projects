from __future__ import annotations

import pandas as pd
import streamlit as st

from app.core.container import services

st.set_page_config(page_title="Financial Copilot", layout="wide")
st.title("Financial Copilot")
st.caption("AI-assisted decision support for financial behavior, explainability, and portfolio insights")

if st.button("Load sample data"):
    response = services["ingestion"].load(services["settings"].transaction_data_path)
    st.success(f"Loaded {response.rows_loaded} transactions")

df = services["repository"].all()
if not df.empty:
    overview = services["insights"].overview(df)
    col1, col2, col3 = st.columns(3)
    col1.metric("Net cash flow", f"{overview.net_cash_flow:,.0f} SEK")
    col2.metric("Monthly spend", f"{overview.monthly_spend:,.0f} SEK")
    col3.metric("Monthly income", f"{overview.monthly_income:,.0f} SEK")

    st.subheader("Top categories")
    st.dataframe(pd.DataFrame(overview.top_categories), use_container_width=True)

    st.subheader("Insights")
    for insight in overview.insights:
        st.markdown(f"**{insight.title}** — {insight.summary} ({insight.metric})")
        st.caption(insight.recommendation)

    st.subheader("Ask the copilot")
    question = st.text_input("Example: Why did my spending increase this month?")
    if question:
        response = services["assistant"].answer(question, df)
        st.write(response.answer)
        with st.expander("Supporting facts"):
            for fact in response.supporting_facts:
                st.write(f"- {fact}")
        with st.expander("Risk flags"):
            for flag in response.flags:
                st.write(f"- {flag.risk_type}: {flag.explanation}")
else:
    st.info("Load the sample data to explore the system.")
