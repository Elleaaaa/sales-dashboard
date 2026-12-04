"""Cafe Sales Dashboard - Streamlit entry point.

This file only wires things together: configure the page, read the upload,
build the filtered view, render the KPIs and hand each tab its slice of data.
All business logic lives in the ``dashboard`` package.
"""
from __future__ import annotations

import logging

import streamlit as st

from dashboard.domain.formatting import format_currency
from dashboard.exceptions import DashboardError
from dashboard.services import state
from dashboard.services.pipeline import file_signature, load_dashboard_data
from dashboard.ui import layout
from dashboard.ui.components import kpi_row
from dashboard.ui.tabs import TABS
from dashboard.ui.theme import configure_page

logger = logging.getLogger(__name__)


def main() -> None:
    configure_page()
    state.init_state()

    uploaded_file = layout.render_sidebar()
    if uploaded_file is None:
        layout.render_welcome()
        return

    _reset_date_filter_if_new_file(uploaded_file)

    try:
        data = load_dashboard_data(uploaded_file)
    except DashboardError as error:
        st.error(f"Unable to process the uploaded file: {error}")
        return
    except Exception:  # noqa: BLE001 - last resort, never show a traceback
        logger.exception("Unexpected failure while loading the workbook")
        st.error(
            "Unable to process the uploaded file. The workbook may use an "
            "unsupported layout. Check the required columns and try again."
        )
        return

    for warning in data.warnings:
        st.warning(warning)

    start_date, end_date = layout.render_sticky_header(data.min_date, data.max_date)

    view = data.scoped(start_date, end_date)
    if view.is_empty:
        st.warning("No transactions found for the selected date range.")
        return

    state.reset_chart_counter()
    render_kpis(view)
    st.divider()
    render_tabs(view)

    st.divider()
    st.caption(
        "Cafe Sales Dashboard | Product units are counted from comma-separated "
        "product entries. Product-level sales are not calculated in this version. "
        "BOM consumption is an estimate based on the configured recipe per serving."
    )


def _reset_date_filter_if_new_file(uploaded_file) -> None:
    """A different workbook has different dates, so drop the old selection."""
    signature = file_signature(uploaded_file)
    if state.new_file_detected(signature):
        state.clear_date_filter()
        state.remember_file(signature)


def render_kpis(view) -> None:
    st.markdown("## 📊 Key Performance Indicators")
    kpis = view.kpis
    kpi_row(
        [
            ("Total Sales", format_currency(kpis.total_sales)),
            ("Total Transactions", f"{kpis.total_transactions:,}"),
            ("Average Order Value", format_currency(kpis.average_order_value)),
        ]
    )
    kpi_row(
        [
            ("Outstanding Balance", format_currency(kpis.outstanding_balance)),
            ("Product Entries", f"{kpis.product_entries:,}"),
            ("Active Outlets", f"{kpis.active_outlets:,}"),
        ]
    )


def render_tabs(view) -> None:
    tabs = st.tabs([label for label, _ in TABS])
    for tab, (_, module) in zip(tabs, TABS):
        with tab:
            module.render(view)


if __name__ == "__main__":
    main()
