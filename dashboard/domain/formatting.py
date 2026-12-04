"""Display formatting. Pure functions, no Streamlit imports."""
from __future__ import annotations

import pandas as pd


def format_currency(value, fallback: str = "Rp 0") -> str:
    """Indonesian rupiah, rounded to whole units."""
    try:
        return f"Rp {float(value):,.0f}"
    except (TypeError, ValueError):
        return fallback


def format_quantity(value, fallback: str = "0") -> str:
    """Trim trailing zeros: 18.00 -> 18, 18.50 -> 18.5."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return fallback
    try:
        return f"{float(value):,.2f}".rstrip("0").rstrip(".")
    except (TypeError, ValueError):
        return fallback


def format_count(value) -> str:
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return "0"


def format_percent(value, digits: int = 1) -> str:
    try:
        return f"{float(value):.{digits}f}%"
    except (TypeError, ValueError):
        return "0.0%"
