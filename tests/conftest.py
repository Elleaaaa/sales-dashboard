"""Shared fixtures: a small but realistic sales workbook."""
from __future__ import annotations

import io
from types import SimpleNamespace

import pandas as pd
import pytest


@pytest.fixture
def transactions_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Transaction No": ["T1", "T2", "T3"],
            "Order Time": ["01/02/2025 09:15", "01/02/2025 14:40", "02/02/2025 19:05"],
            "Paid Time": ["01/02/2025 09:16", "01/02/2025 14:41", "02/02/2025 19:06"],
            "time": ["09:15", "14:40", "19:05"],
            "Outlet": ["Sudirman", "Sudirman", "Kemang"],
            "Product": ["Latte (L), Espresso", "Americano (M)", "Latte (M), Croissant"],
            "Order Type": ["Dine In", "Take Away", "Dine In"],
            "Sisa Tagihan (Rp.)": ["0", "Rp 5.000", "0"],
            "Total Sales (Rp)": ["Rp 55.000", "30.000", "Rp 40.000"],
            "Payment Method": ["Cash", "QRIS", "Cash"],
            "Payment": ["Paid", "Paid", "Paid"],
            "Order": ["O1", "O2", "O3"],
        }
    )


@pytest.fixture
def category_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Product": ["Latte", "Espresso", "Americano", "Croissant"],
            "Category": ["Latte", "Espresso", "Americano", "Food"],
        }
    )


@pytest.fixture
def bom_df() -> pd.DataFrame:
    """Two header rows (group + size) followed by recipe rows."""
    return pd.DataFrame(
        [
            [None, "Beans", None, "Milk", None],
            ["CATEGORY", "M", "L", "M", "L"],
            ["LATTE", "18", "27", "100", "150"],
            ["ESPRESSO", "18", "-", "0", "0"],
            ["AMERICANO", "18", "27", "0", "0"],
        ]
    )


@pytest.fixture
def uploaded(transactions_df) -> SimpleNamespace:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        transactions_df.to_excel(writer, sheet_name="Data", index=False)
    return SimpleNamespace(name="sales.xlsx", getvalue=lambda: buffer.getvalue())
