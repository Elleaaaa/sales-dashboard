"""Session-state helpers.

Streamlit re-runs the whole script on every interaction, so anything that must
survive a re-run lives here instead of in module globals.
"""
from __future__ import annotations

import streamlit as st

DATE_KEY = "date_range"
LAST_FILE_KEY = "last_file_signature"
CHART_COUNTER_KEY = "chart_counter"


def init_state() -> None:
    """Create the keys the app owns. Widget keys are left to Streamlit."""
    st.session_state.setdefault(LAST_FILE_KEY, None)


def reset_chart_counter() -> None:
    """Called once per run so chart keys stay stable across re-runs."""
    st.session_state[CHART_COUNTER_KEY] = 0


def next_chart_key() -> str:
    """Deterministic, unique key per chart in render order."""
    counter = st.session_state.get(CHART_COUNTER_KEY, 0) + 1
    st.session_state[CHART_COUNTER_KEY] = counter
    return f"chart_{counter}"


def clear_date_filter() -> None:
    """Drop the remembered date range so the new file's default applies."""
    st.session_state.pop(DATE_KEY, None)


def new_file_detected(signature: str) -> bool:
    """True when the upload changed, which invalidates the date selection."""
    return st.session_state.get(LAST_FILE_KEY) != signature


def remember_file(signature: str) -> None:
    st.session_state[LAST_FILE_KEY] = signature
