"""Tab 4 - hourly and weekday patterns."""
from __future__ import annotations

import streamlit as st

from dashboard.charts import hourly_bar, traffic_light_bar
from dashboard.domain import analytics
from dashboard.services.pipeline import DashboardView
from dashboard.ui.components import render_chart


def render(view: DashboardView) -> None:
    st.subheader("Time-Based Analysis")

    render_chart(
        hourly_bar(
            analytics.hourly_sales(view.transactions),
            y=analytics.SALES,
            title="Sales by Hour",
            yaxis_title="Total Sales",
        )
    )

    render_chart(
        hourly_bar(
            analytics.hourly_transactions(view.transactions),
            y="Transactions",
            title="Transactions by Hour",
            yaxis_title="Number of Transactions",
        )
    )

    render_chart(
        traffic_light_bar(
            analytics.weekday_sales(view.transactions),
            x="Day",
            y=analytics.SALES,
            title="Sales by Day of Week",
            xaxis_title="Day",
            yaxis_title="Total Sales",
        )
    )
