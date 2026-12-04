"""Tab 1 - headline trends and best sellers."""
from __future__ import annotations

import streamlit as st

from dashboard.charts import donut_chart, line_chart, ranked_bar_chart
from dashboard.domain import analytics
from dashboard.services.pipeline import DashboardView
from dashboard.ui.components import render_chart, section


def render(view: DashboardView) -> None:
    st.subheader("Sales Overview")

    left, right = st.columns(2)
    with left:
        render_chart(
            line_chart(
                analytics.daily_sales(view.transactions),
                x="Date",
                y=analytics.SALES,
                title="Daily Sales Trend",
            )
        )
    with right:
        render_chart(
            donut_chart(
                analytics.sales_by(view.transactions, "Order Type"),
                names="Order Type",
                values=analytics.SALES,
                title="Sales by Order Type",
            )
        )

    section("Top 15 Products by Units Sold")
    if view.products.empty:
        st.info("No product data available.")
        return

    render_chart(
        ranked_bar_chart(
            analytics.top_products(view.products),
            x="Units Sold",
            y="Product",
            title="Top 15 Best-Selling Products",
        )
    )
