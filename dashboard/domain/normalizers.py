"""Small, dependency-light text normalisation helpers.

These are the single source of truth for how column names, products,
categories and sizes are compared across the application.
"""
from __future__ import annotations

import re

import pandas as pd

SIZE_SUFFIX_PATTERN = r"\s*\((XL|S|M|L)\)\s*$"
_WHITESPACE = re.compile(r"\s+")
_SIZE_EXTRACT = re.compile(SIZE_SUFFIX_PATTERN, flags=re.IGNORECASE)
_SIZE_STRIP = re.compile(SIZE_SUFFIX_PATTERN, flags=re.IGNORECASE)


def is_missing(value) -> bool:
    """True for None, NaN and pandas NA."""
    if value is None:
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def normalize_name(value) -> str:
    """Canonical form for column and sheet names: trimmed, lowercase, single spaced."""
    return _WHITESPACE.sub(" ", str(value).strip()).lower()


def normalize_product(value) -> str:
    """Canonical product key with any trailing size suffix removed."""
    if is_missing(value):
        return ""
    text = _SIZE_STRIP.sub("", str(value).strip())
    return _WHITESPACE.sub(" ", text).strip().casefold()


def normalize_category(value) -> str:
    """Canonical category key: trimmed, single spaced, uppercase."""
    if is_missing(value):
        return ""
    return _WHITESPACE.sub(" ", str(value).strip()).upper()


def extract_size(value) -> str | None:
    """Return the trailing size token of a product name, upper-cased."""
    if is_missing(value):
        return None
    match = _SIZE_EXTRACT.search(str(value))
    return match.group(1).upper() if match else None


def strip_size(value) -> str:
    """Return the product name without its trailing size token."""
    return _SIZE_STRIP.sub("", str(value).strip()).strip()
