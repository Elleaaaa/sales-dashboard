"""The one place that turns an uploaded file into a dashboard dataset.

This is the composition root for the data path. It is cached by Streamlit so
re-runs triggered by widget interaction never re-parse the workbook.
"""
from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass

import pandas as pd
import streamlit as st

from dashboard.domain.analytics import compute_kpis
from dashboard.domain.bom import (
    BomMapping,
    calculate_bom_usage,
    material_breakdown,
    material_totals,
    resolve_bom_mapping,
)
from dashboard.domain.cleaning import clean_transactions, filter_by_date
from dashboard.domain.products import prepare_category_mapping, prepare_products
from dashboard.io.loading import WorkbookData, read_uploaded_file

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DashboardData:
    """Immutable snapshot the UI renders from."""

    transactions: pd.DataFrame
    products: pd.DataFrame
    bom_usage: pd.DataFrame
    bom_mapping: BomMapping
    category_mapping: dict[str, str]
    sheet_names: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def min_date(self):
        return self.transactions["Date"].min()

    @property
    def max_date(self):
        return self.transactions["Date"].max()

    @property
    def material_totals(self) -> dict[str, float]:
        return material_totals(self.bom_usage)

    def scoped(self, start_date, end_date) -> "DashboardView":
        """Recompute the product/BOM view for a date range."""
        transactions = filter_by_date(self.transactions, start_date, end_date)
        products = prepare_products(transactions, self.category_mapping)
        bom_usage = calculate_bom_usage(products, self.bom_mapping.recipes)
        return DashboardView(
            transactions=transactions,
            products=products,
            bom_usage=bom_usage,
            kpis=compute_kpis(transactions, products),
        )


@dataclass(frozen=True)
class DashboardView:
    """The filtered slice of :class:`DashboardData` used by the tabs."""

    transactions: pd.DataFrame
    products: pd.DataFrame
    bom_usage: pd.DataFrame
    kpis: object

    @property
    def is_empty(self) -> bool:
        return self.transactions.empty

    def material_breakdown(self, dimension: str) -> pd.DataFrame:
        return material_breakdown(self.bom_usage, dimension)


def file_signature(uploaded_file) -> str:
    """Content hash so two files with the same name never share a cache entry."""
    return hashlib.sha256(uploaded_file.getvalue()).hexdigest()


@st.cache_data(show_spinner="Analysing your workbook...", max_entries=8)
def _build_dashboard_data(content_hash: str, payload: bytes, filename: str) -> DashboardData:
    """Cached builder. Only pure inputs are hashed, so widgets never bust it."""
    from types import SimpleNamespace

    workbook: WorkbookData = read_uploaded_file(
        SimpleNamespace(name=filename, getvalue=lambda: payload)
    )

    transactions = clean_transactions(workbook.transactions)
    category_mapping = prepare_category_mapping(workbook.category)
    bom_mapping = resolve_bom_mapping(workbook.bom)

    warnings: list[str] = []
    if workbook.category is None:
        warnings.append(
            "No Category sheet was found. Products are classified as Uncategorized."
        )
    elif not category_mapping:
        warnings.append(
            "The Category sheet was found, but no valid product mappings were available."
        )
    if bom_mapping.warning:
        warnings.append(bom_mapping.warning)

    products = prepare_products(transactions, category_mapping)
    bom_usage = calculate_bom_usage(products, bom_mapping.recipes)

    return DashboardData(
        transactions=transactions,
        products=products,
        bom_usage=bom_usage,
        bom_mapping=bom_mapping,
        category_mapping=category_mapping,
        sheet_names=workbook.sheet_names,
        warnings=tuple(warnings),
    )


def load_dashboard_data(uploaded_file) -> DashboardData:
    """Public entry point used by ``app.py``."""
    return _build_dashboard_data(
        file_signature(uploaded_file),
        uploaded_file.getvalue(),
        uploaded_file.name,
    )
