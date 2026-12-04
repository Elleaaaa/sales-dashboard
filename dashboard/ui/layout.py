"""Sidebar, sticky header, global date filter and the empty-upload screen."""

from __future__ import annotations

from datetime import date

import streamlit as st

from dashboard.domain.constants import ALL_COLUMNS
from dashboard.services import state

APP_TITLE = "☕ Cafe Sales Dashboard"


def render_sidebar():
    """File uploader. Returns the uploaded file or None."""
    with st.sidebar:
        st.header("📂 Upload Data")
        uploaded_file = st.file_uploader(
            "Upload your sales workbook",
            type=["xlsx", "xls", "csv", "txt"],
        )
        st.caption("Excel workbooks can include Category and BOM reference sheets.")
        st.caption(f"Required columns: Order Time, Product, Total Sales (Rp).")
    return uploaded_file


def render_welcome() -> None:
    """Shown until a file is uploaded."""
    st.info("Please upload your sales file to view the dashboard.")
    st.markdown(
        "### Expected Raw Data Columns\n"
        + "\n".join(f"- {column}" for column in ALL_COLUMNS)
        + "\n\n### Expected Excel Reference Sheets\n"
        "- Category: Product, Category\n"
        "- BOM: Ingredient groups with M/L/XL sizes"
    )


def render_sticky_header(min_date: date, max_date: date) -> tuple[date, date]:
    """Title plus the global date filter; returns the resolved range."""
    with st.container(key="sticky_header"):
        header_col, filter_col = st.columns(
            [2.5, 1.5], vertical_alignment="center", gap="medium"
        )
        with header_col:
            st.title(APP_TITLE)
        with filter_col:
            with st.container(
                horizontal=True,
                horizontal_alignment="right",
                vertical_alignment="center",
                gap="small",
            ):
                st.markdown("**📅 Date Filter**")
                selected = st.date_input(
                    "Select Date Range",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date,
                    label_visibility="collapsed",
                    key=state.DATE_KEY,
                    width=240,
                )
    return resolve_date_range(selected, min_date, max_date)


def resolve_date_range(selected, min_date: date, max_date: date) -> tuple[date, date]:
    """Normalise whatever ``st.date_input`` returns into a start/end pair."""
    if isinstance(selected, (tuple, list)):
        if len(selected) == 2:
            return selected[0], selected[1]
        if len(selected) == 1:
            return selected[0], selected[0]
        return min_date, max_date
    if selected is None:
        return min_date, max_date
    return selected, selected
