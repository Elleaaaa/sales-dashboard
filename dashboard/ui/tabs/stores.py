"""Tab 5 - outlet performance."""
from __future__ import annotations

import streamlit as st

from dashboard.charts import bar_chart, donut_chart
from dashboard.domain import analytics
from dashboard.services.pipeline import DashboardView
from dashboard.ui.components import render_chart


def render(view: DashboardView) -> None:
    st.subheader("Outlet Performance")

    outlet_sales = analytics.sales_by(view.transactions, "Outlet")

    left, right = st.columns(2)
    with left:
        render_chart(
            bar_chart(
                outlet_sales,
                x="Outlet",
                y=analytics.SALES,
                title="Sales by Outlet",
            )
        )
    with right:
        render_chart(
            bar_chart(
                analytics.transactions_by(view.transactions, "Outlet"),
                x="Outlet",
                y="Transactions",
                title="Transactions by Outlet",
            )
        )

    render_chart(
        donut_chart(
            outlet_sales,
            names="Outlet",
            values=analytics.SALES,
            title="Sales Contribution by Outlet",
        )
    )
