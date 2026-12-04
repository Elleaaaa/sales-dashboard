"""Tab 2 - payment mix, outstanding balance and revenue trend."""
from __future__ import annotations

import streamlit as st

from dashboard.charts import area_chart, bar_chart
from dashboard.domain import analytics
from dashboard.services.pipeline import DashboardView
from dashboard.ui.components import render_chart


def render(view: DashboardView) -> None:
    st.subheader("Sales Analysis")

    left, right = st.columns(2)
    with left:
        render_chart(
            bar_chart(
                analytics.sales_by(view.transactions, "Payment Method"),
                x="Payment Method",
                y=analytics.SALES,
                title="Sales by Payment Method",
                color="Payment Method",
            )
        )
    with right:
        render_chart(
            bar_chart(
                analytics.outstanding_by(view.transactions, "Outlet"),
                x="Outlet",
                y=analytics.OUTSTANDING,
                title="Outstanding Balance by Outlet",
            )
        )

    render_chart(
        area_chart(
            analytics.daily_sales(view.transactions),
            x="Date",
            y=analytics.SALES,
            title="Daily Revenue Trend",
        )
    )
