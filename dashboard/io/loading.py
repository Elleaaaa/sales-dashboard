"""File reading. Knows about formats and sheets, nothing about dashboards."""
from __future__ import annotations

import io
import logging
from dataclasses import dataclass

import pandas as pd

from dashboard.domain.constants import BOM_SHEET, CATEGORY_SHEET
from dashboard.domain.normalizers import normalize_name
from dashboard.exceptions import FileLoadError, UnsupportedFormatError

logger = logging.getLogger(__name__)

EXCEL_SUFFIXES = (".xlsx", ".xls")
DELIMITED_SUFFIXES = (".csv", ".txt")


@dataclass(frozen=True)
class WorkbookData:
    """Everything the pipeline needs from one upload."""

    transactions: pd.DataFrame
    category: pd.DataFrame | None = None
    bom: pd.DataFrame | None = None
    sheet_names: tuple[str, ...] = ()


def read_uploaded_file(uploaded_file) -> WorkbookData:
    """Dispatch on file extension and return the parsed workbook."""
    if uploaded_file is None:
        raise FileLoadError("No file was provided.")

    name = (getattr(uploaded_file, "name", "") or "").lower()
    try:
        payload = uploaded_file.getvalue()
    except Exception as error:  # noqa: BLE001 - surfaced as a typed error
        raise FileLoadError("The uploaded file could not be read.") from error

    if name.endswith(EXCEL_SUFFIXES):
        return _read_excel(payload)
    if name.endswith(DELIMITED_SUFFIXES):
        return _read_delimited(payload, name)

    raise UnsupportedFormatError(
        "Unsupported file type. Upload an .xlsx, .xls, .csv or .txt file."
    )


def _read_excel(payload: bytes) -> WorkbookData:
    try:
        excel = pd.ExcelFile(io.BytesIO(payload))
    except Exception as error:  # noqa: BLE001
        raise FileLoadError(
            "The Excel file could not be opened. It may be corrupted or password "
            "protected."
        ) from error

    sheets = excel.sheet_names
    if not sheets:
        raise FileLoadError("The Excel workbook contains no sheets.")

    try:
        transactions = pd.read_excel(excel, sheet_name=sheets[0])
        category_df, bom_df = None, None

        for sheet in sheets[1:]:
            key = normalize_name(sheet)
            if key == CATEGORY_SHEET:
                category_df = pd.read_excel(excel, sheet_name=sheet)
            elif key == BOM_SHEET:
                bom_df = pd.read_excel(excel, sheet_name=sheet, header=None)
    except Exception as error:  # noqa: BLE001
        raise FileLoadError(f"A sheet could not be parsed: {error}") from error

    logger.info(
        "Loaded workbook with sheets %s (transactions from '%s')", sheets, sheets[0]
    )
    return WorkbookData(
        transactions=transactions,
        category=category_df,
        bom=bom_df,
        sheet_names=tuple(sheets),
    )


def _read_delimited(payload: bytes, name: str) -> WorkbookData:
    """CSV/TXT: sniff the delimiter, falling back to comma then tab."""
    attempts = [{"sep": None, "engine": "python"}, {}, {"sep": "\t"}]

    for attempt in attempts:
        try:
            frame = pd.read_csv(io.BytesIO(payload), **attempt)
        except Exception:  # noqa: BLE001 - try the next strategy
            continue
        if not frame.empty or attempt is attempts[-1]:
            logger.info("Loaded %s with parser options %s", name, attempt or "default")
            return WorkbookData(transactions=frame)

    raise FileLoadError("The delimited file could not be parsed.")
