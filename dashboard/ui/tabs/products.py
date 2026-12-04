"""Tab 3 - movers, category mix and size analysis."""
from __future__ import annotations

import streamlit as st

from dashboard.charts import (
    bar_chart,
    donut_chart,
    grouped_bar_chart,
    ranked_bar_chart,
)
from dashboard.domain import analytics
from dashboard.domain.constants import RECIPE_SIZES, SIZE_ORDER
from dashboard.services.pipeline import DashboardView
from dashboard.ui.components import render_chart, section


def render(view: DashboardView) -> None:
    st.subheader("Product Performance")

    if view.products.empty:
        st.info("No product data available.")
        return

    _render_movers(view)
    st.divider()
    _render_categories(view)
    st.divider()
    _render_sizes(view)
    st.divider()
    _render_product_by_size(view)
    st.divider()
    _render_category_by_size(view)


def _render_movers(view: DashboardView) -> None:
    section("Top 15 Movers & Slow Movers", "Each comma-separated product entry counts as one unit.")
    left, right = st.columns(2)
    with left:
        render_chart(
            ranked_bar_chart(
                analytics.top_products(view.products),
                x="Units Sold",
                y="Product",
                title="Top 15 Movers - Units Sold",
            )
        )
    with right:
        render_chart(
            ranked_bar_chart(
                analytics.top_products(view.products, ascending=True),
                x="Units Sold",
                y="Product",
                title="Top 15 Slow Movers - Units Sold",
                ascending=True,
            )
        )


def _render_categories(view: DashboardView) -> None:
    st.markdown("## 🏷️ Category Performance")
    by_category = analytics.units_by(view.products, "Category")

    left, right = st.columns(2)
    with left:
        render_chart(
            bar_chart(
                by_category,
                x="Category",
                y="Units Sold",
                title="Units Sold by Category",
                color="Category",
                show_text=True,
                height=450,
            )
        )
    with right:
        render_chart(
            donut_chart(
                by_category[by_category["Units Sold"] > 0],
                names="Category",
                values="Units Sold",
                title="Category Distribution",
                height=450,
            )
        )

    st.divider()
    section("Top Products per Category")
    categories = sorted(view.products["Category"].dropna().unique().tolist())
    selected = st.selectbox(
        "Select Category",
        options=categories,
        key="product_category_filter",
    )
    scoped = analytics.product_units(view.products[view.products["Category"] == selected])
    render_chart(
        ranked_bar_chart(
            scoped.sort_values("Units Sold", ascending=False).head(15),
            x="Units Sold",
            y="Product",
            title=f"Top 15 Products - {selected}",
        )
    )


def _render_sizes(view: DashboardView) -> None:
    section(
        "Product Size Performance",
        "Tracks units sold for products ending in (S), (M), (L), and (XL).",
    )
    by_size = analytics.units_by_size(view.products, SIZE_ORDER)

    left, right = st.columns(2)
    with left:
        render_chart(
            bar_chart(
                by_size,
                x="Size",
                y="Units Sold",
                title="Units Sold by Size",
                color="Size",
                show_text=True,
            )
        )
    with right:
        positive = by_size[by_size["Units Sold"] > 0]
        if positive.empty:
            st.info("No size information available.")
        else:
            render_chart(
                donut_chart(
                    positive,
                    names="Size",
                    values="Units Sold",
                    title="Product Size Distribution",
                )
            )


def _render_product_by_size(view: DashboardView) -> None:
    section("Product Performance by Size")
    data = analytics.units_by_product_and_size(view.products, RECIPE_SIZES)

    if data.empty:
        st.info("No products with size suffixes were found.")
        return

    render_chart(
        grouped_bar_chart(
            data,
            x="Base Product",
            y="Units Sold",
            color="Size",
            title="Top 15 Products - Units Sold by Size",
            category_order={"Size": RECIPE_SIZES},
            height=550,
            tick_angle=-35,
        )
    )


def _render_category_by_size(view: DashboardView) -> None:
    section("Size Performance per Category")
    data = analytics.units_by_category_and_size(view.products, RECIPE_SIZES)

    if data.empty:
        st.info("No categorized product size data available.")
        return

    render_chart(
        grouped_bar_chart(
            data,
            x="Category",
            y="Units Sold",
            color="Size",
            title="Units Sold by Category and Size",
            category_order={"Size": RECIPE_SIZES},
            height=500,
        )
    )
