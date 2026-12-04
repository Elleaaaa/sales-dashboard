"""Reusable Streamlit widgets.

Tabs call these instead of touching ``st.plotly_chart`` or ``st.dataframe``
directly, so chart keys, formatting and empty states stay consistent.
"""
from __future__ import annotations

from collections.abc import Sequence

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.domain.analytics import to_csv_bytes
from dashboard.services.state import next_chart_key


def render_chart(fig: go.Figure, height: int | None = None) -> None:
    """Render a Plotly figure with a deterministic, unique key."""
    if height:
        fig.update_layout(height=height)
    st.plotly_chart(fig, width="stretch", key=next_chart_key())


def kpi_row(items: Sequence[tuple[str, str]], columns: int = 3) -> None:
    """Render labelled metrics in rows of ``columns``."""
    for start in range(0, len(items), columns):
        row = st.columns(columns)
        for container, (label, value) in zip(row, items[start : start + columns]):
            with container:
                st.metric(label, value)


def dataframe(df: pd.DataFrame, column_config: dict | None = None, height: int | None = None) -> None:
    """Full-width, index-free table; ``height`` is only passed when set."""
    options = {"width": "stretch", "hide_index": True, "column_config": column_config}
    if height is not None:
        options["height"] = height
    st.dataframe(df, **options)


def download_csv(df: pd.DataFrame, label: str, filename: str, key: str | None = None) -> None:
    st.download_button(
        label=label,
        data=to_csv_bytes(df),
        file_name=filename,
        mime="text/csv",
        key=key,
    )


def section(title: str, caption: str | None = None, level: str = "###") -> None:
    st.markdown(f"{level} {title}")
    if caption:
        st.caption(caption)
