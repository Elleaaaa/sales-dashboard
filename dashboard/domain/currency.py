"""Currency parsing for mixed-format sales exports.

Handles plain numbers, "Rp 1.234.567", "1,234,567.89", "1.234,56" and
dashes used for empty values.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from dashboard.domain.normalizers import is_missing

_NON_NUMERIC = re.compile(r"[^0-9,.\-]")
_BLANK_TOKENS = {"", "-", ".", ","}


def parse_currency(value) -> float:
    """Best-effort numeric conversion; unparsable values become 0.0."""
    if is_missing(value):
        return 0.0

    if isinstance(value, (int, float, np.number)):
        return float(value)

    text = _NON_NUMERIC.sub("", str(value).replace("Rp", "").replace("rp", "").replace(" ", ""))
    if text in _BLANK_TOKENS:
        return 0.0

    text = _resolve_separators(text)

    try:
        return float(text)
    except ValueError:
        return 0.0


def _resolve_separators(text: str) -> str:
    """Decide whether the last separator is a decimal mark or a thousands mark."""
    has_comma, has_dot = "," in text, "." in text

    if has_comma and has_dot:
        if text.rfind(",") > text.rfind("."):
            return text.replace(".", "").replace(",", ".")
        return text.replace(",", "")

    if has_comma:
        head, _, tail = text.rpartition(",")
        return f"{head}.{tail}" if len(tail) == 2 else text.replace(",", "")

    if has_dot:
        tail = text.rpartition(".")[2]
        return text.replace(".", "") if len(tail) == 3 else text

    return text
