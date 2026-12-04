"""Page configuration and stylesheet injection."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import streamlit as st

STYLESHEET = Path(__file__).with_name("styles.css")


@lru_cache(maxsize=1)
def load_stylesheet() -> str:
    """Read styles.css once per process; returns '' if the file is missing."""
    try:
        return f"<style>{STYLESHEET.read_text(encoding='utf-8')}</style>"
    except OSError:
        return ""


def configure_page() -> None:
    """Must be the first Streamlit call in the app."""
    st.set_page_config(
        page_title="Cafe Sales Dashboard",
        page_icon="☕",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    css = load_stylesheet()
    if css:
        st.markdown(css, unsafe_allow_html=True)
