"""Transaction cleaning: schema validation, typing, derived time columns."""
from __future__ import annotations

import logging
import warnings

import pandas as pd

from dashboard.domain.constants import (
    ALL_COLUMNS,
    CURRENCY_COLUMNS,
    DATETIME_COLUMNS,
    OPTIONAL_COLUMNS,
    REQUIRED_COLUMNS,
    TEXT_COLUMNS,
)
from dashboard.domain.currency import parse_currency
from dashboard.domain.normalizers import normalize_name
from dashboard.exceptions import EmptyDatasetError, SchemaError

logger = logging.getLogger(__name__)


def validate_columns(df: pd.DataFrame, required=None, optional=None) -> pd.DataFrame:
    """Rename recognised columns to their canonical names.

    Only ``required`` columns abort the run; missing ``optional`` columns are
    added as empty so downstream code never needs a presence check.
    """
    required = REQUIRED_COLUMNS if required is None else required
    optional = OPTIONAL_COLUMNS if optional is None else optional

    lookup = {normalize_name(col): col for col in df.columns}
    rename_map, missing_required = {}, []

    for canonical in list(required) + list(optional):
        source = lookup.get(normalize_name(canonical))
        if source is None:
            if canonical in required:
                missing_required.append(canonical)
            continue
        rename_map[source] = canonical

    if missing_required:
        raise SchemaError(
            "The file is missing required column(s): "
            + ", ".join(missing_required)
            + "."
        )

    renamed = df.rename(columns=rename_map)

    for canonical in optional:
        if canonical not in renamed.columns:
            renamed[canonical] = ""

    return renamed


def parse_datetime_column(series: pd.Series) -> pd.Series:
    """Parse dd/mm/yyyy timestamps, tolerating mixed formats.

    The strict day-first pass is tried first so ISO values keep their meaning;
    any value it cannot read is retried with per-element inference instead of
    being silently dropped.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        strict = pd.to_datetime(series, dayfirst=True, errors="coerce")
    if strict.notna().all():
        return strict

    lenient = pd.to_datetime(series, dayfirst=True, format="mixed", errors="coerce")
    return strict.where(strict.notna(), lenient)


def clean_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Return a typed, analysis-ready transaction frame.

    Drops rows without a parsable order time and adds Date, Hour, Day,
    Month, Year and Weekday helper columns.
    """
    frame = validate_columns(df)

    for column in TEXT_COLUMNS:
        frame[column] = frame[column].fillna("").astype(str).str.strip()

    for column in DATETIME_COLUMNS:
        frame[column] = parse_datetime_column(frame[column])

    for column in CURRENCY_COLUMNS:
        frame[column] = frame[column].apply(parse_currency).astype(float)

    dropped = int(frame["Order Time"].isna().sum())
    if dropped:
        logger.info("Dropping %s row(s) with an unparsable Order Time", dropped)

    frame = frame.dropna(subset=["Order Time"]).copy()
    if frame.empty:
        raise EmptyDatasetError(
            "No rows with a valid Order Time were found in the uploaded file."
        )

    order_time = frame["Order Time"].dt
    frame["Date"] = order_time.date
    frame["Hour"] = order_time.hour
    frame["Day"] = order_time.day_name()
    frame["Month"] = order_time.strftime("%b %Y")
    frame["Year"] = order_time.year
    frame["Weekday"] = order_time.dayofweek

    return frame.reset_index(drop=True)


def filter_by_date(df: pd.DataFrame, start_date, end_date) -> pd.DataFrame:
    """Inclusive date-range filter on the derived Date column."""
    mask = (df["Date"] >= start_date) & (df["Date"] <= end_date)
    return df.loc[mask].copy()
