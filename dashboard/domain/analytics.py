"""Aggregations behind the KPIs and charts.

Every function returns a tidy DataFrame ready for plotting or display, so
chart modules stay free of business logic and remain easy to test.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from dashboard.domain.constants import WEEKDAY_ORDER
from dashboard.domain.normalizers import is_missing

SALES = "Total Sales (Rp)"
OUTSTANDING = "Sisa Tagihan (Rp.)"
TRANSACTION = "Transaction No"


@dataclass(frozen=True)
class KpiSummary:
    total_sales: float
    total_transactions: int
    average_order_value: float
    outstanding_balance: float
    product_entries: int
    active_outlets: int


def _count_distinct(df: pd.DataFrame, column: str) -> int:
    if column not in df.columns:
        return 0
    values = df.loc[df[column].ne(""), column]
    return int(values.nunique())


def compute_kpis(df: pd.DataFrame, product_df: pd.DataFrame) -> KpiSummary:
    total_sales = float(df[SALES].sum())
    transactions = _count_distinct(df, TRANSACTION)
    return KpiSummary(
        total_sales=total_sales,
        total_transactions=transactions,
        average_order_value=total_sales / transactions if transactions else 0.0,
        outstanding_balance=float(df[OUTSTANDING].sum()),
        product_entries=int(len(product_df)),
        active_outlets=_count_distinct(df, "Outlet"),
    )


def sales_over_time(df: pd.DataFrame, freq: str = "D") -> pd.DataFrame:
    """Total sales per period. freq='D' daily, 'W' weekly."""
    if df.empty:
        return pd.DataFrame(columns=["Date", SALES])
    series = df.set_index("Order Time")[SALES].resample(freq).sum()
    return series.reset_index().rename(columns={"Order Time": "Date"})


def daily_sales(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["Date", SALES])
    return df.groupby("Date", as_index=False)[SALES].sum().sort_values("Date")


def sales_by(df: pd.DataFrame, dimension: str) -> pd.DataFrame:
    """Summed sales per category of ``dimension``, largest first."""
    if df.empty or dimension not in df.columns:
        return pd.DataFrame(columns=[dimension, SALES])
    return (
        df.groupby(dimension, as_index=False)[SALES]
        .sum()
        .sort_values(SALES, ascending=False)
        .reset_index(drop=True)
    )


def outstanding_by(df: pd.DataFrame, dimension: str) -> pd.DataFrame:
    if df.empty or dimension not in df.columns:
        return pd.DataFrame(columns=[dimension, OUTSTANDING])
    return (
        df.groupby(dimension, as_index=False)[OUTSTANDING]
        .sum()
        .sort_values(OUTSTANDING, ascending=False)
        .reset_index(drop=True)
    )


def transactions_by(df: pd.DataFrame, dimension: str) -> pd.DataFrame:
    """Distinct transaction count per category of ``dimension``."""
    if df.empty or dimension not in df.columns:
        return pd.DataFrame(columns=[dimension, "Transactions"])
    return (
        df.groupby(dimension)[TRANSACTION]
        .nunique()
        .reset_index(name="Transactions")
        .sort_values("Transactions", ascending=False)
        .reset_index(drop=True)
    )


def hourly_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Sales for every hour 0-23, including empty hours."""
    if df.empty:
        return pd.DataFrame(columns=["Hour", SALES])
    return (
        df.groupby("Hour")[SALES]
        .sum()
        .reindex(range(24), fill_value=0)
        .reset_index()
    )


def hourly_transactions(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["Hour", "Transactions"])
    return (
        df.groupby("Hour")[TRANSACTION]
        .nunique()
        .reindex(range(24), fill_value=0)
        .reset_index(name="Transactions")
    )


def weekday_sales(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["Day", SALES])
    return (
        df.groupby("Day")[SALES]
        .sum()
        .reindex(WEEKDAY_ORDER, fill_value=0)
        .reset_index()
    )


def top_products(product_df: pd.DataFrame, limit: int = 15, ascending: bool = False) -> pd.DataFrame:
    if product_df.empty:
        return pd.DataFrame(columns=["Product", "Units Sold"])
    summary = product_df.groupby("Product", as_index=False)["Units Sold"].sum()
    return (
        summary.sort_values("Units Sold", ascending=ascending)
        .head(limit)
        .reset_index(drop=True)
    )


def product_units(product_df: pd.DataFrame) -> pd.DataFrame:
    if product_df.empty:
        return pd.DataFrame(columns=["Product", "Units Sold"])
    return product_df.groupby("Product", as_index=False)["Units Sold"].sum()


def units_by(product_df: pd.DataFrame, dimension: str) -> pd.DataFrame:
    if product_df.empty or dimension not in product_df.columns:
        return pd.DataFrame(columns=[dimension, "Units Sold"])
    return (
        product_df.groupby(dimension, as_index=False)["Units Sold"]
        .sum()
        .sort_values("Units Sold", ascending=False)
        .reset_index(drop=True)
    )


def units_by_size(product_df: pd.DataFrame, size_order: list[str]) -> pd.DataFrame:
    if product_df.empty:
        return pd.DataFrame(columns=["Size", "Units Sold"])
    return (
        product_df.groupby("Size")["Units Sold"]
        .sum()
        .reindex(size_order, fill_value=0)
        .reset_index()
    )


def units_by_product_and_size(
    product_df: pd.DataFrame,
    sizes: list[str],
    limit: int = 15,
) -> pd.DataFrame:
    """Top ``limit`` base products with a Units Sold column per size."""
    if product_df.empty:
        return pd.DataFrame()
    scoped = product_df[product_df["Size"].isin(sizes)]
    if scoped.empty:
        return pd.DataFrame()

    summary = (
        scoped.groupby(["Base Product", "Size"], as_index=False)["Units Sold"].sum()
    )
    leaders = (
        summary.groupby("Base Product")["Units Sold"]
        .sum()
        .sort_values(ascending=False)
        .head(limit)
        .index
    )
    return summary[summary["Base Product"].isin(leaders)].reset_index(drop=True)


def units_by_category_and_size(product_df: pd.DataFrame, sizes: list[str]) -> pd.DataFrame:
    if product_df.empty:
        return pd.DataFrame()
    scoped = product_df[product_df["Size"].isin(sizes)]
    if scoped.empty:
        return pd.DataFrame()
    return (
        scoped.groupby(["Category", "Size"], as_index=False)["Units Sold"]
        .sum()
        .reset_index(drop=True)
    )


def search_transactions(display_df: pd.DataFrame, term: str) -> pd.DataFrame:
    """Case-insensitive substring search across every displayed column."""
    if not term or display_df.empty:
        return display_df
    mask = (
        display_df.astype(str)
        .apply(lambda column: column.str.contains(term, case=False, na=False))
        .any(axis=1)
    )
    return display_df[mask]


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    """UTF-8 BOM so Excel opens the export with correct encoding."""
    return df.to_csv(index=False).encode("utf-8-sig")


def has_values(df: pd.DataFrame, column: str) -> bool:
    return not df.empty and column in df.columns and not is_missing(df[column].sum())
