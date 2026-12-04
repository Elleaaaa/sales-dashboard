"""Tab 6 - searchable, downloadable transaction table."""
from __future__ import annotations

import streamlit as st

from dashboard.domain import analytics
from dashboard.services.pipeline import DashboardView
from dashboard.ui.components import dataframe, download_csv

DISPLAY_COLUMNS = [
    "Transaction No",
    "Order Time",
    "Paid Time",
    "Outlet",
    "Product",
    "Order Type",
    "Total Sales (Rp)",
    "Sisa Tagihan (Rp.)",
    "Payment Method",
    "Payment",
    "Order",
]
TIMESTAMP_FORMAT = "%d-%m-%Y %H:%M:%S"


def render(view: DashboardView) -> None:
    st.subheader("Transaction Details")
    st.caption("Detailed transaction records based on the selected date range.")

    display = _format_for_display(view.transactions)

    search_text = st.text_input(
        "🔎 Search transactions",
        placeholder="Search transaction number, product, outlet...",
        key="transaction_search",
    )
    if search_text:
        display = analytics.search_transactions(display, search_text)

    st.write(f"Showing {len(display):,} transaction records")
    dataframe(display)
    download_csv(display, "⬇️ Download Transactions CSV", "filtered_transactions.csv", key="download_transactions")


def _format_for_display(df):
    columns = [column for column in DISPLAY_COLUMNS if column in df.columns]
    display = df[columns].copy()
    for column in ("Order Time", "Paid Time"):
        if column in display.columns:
            display[column] = display[column].dt.strftime(TIMESTAMP_FORMAT)
    return display
