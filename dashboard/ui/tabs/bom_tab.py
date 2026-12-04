"""Tab 7 - Bill of Materials consumption."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.charts import material_bar
from dashboard.domain.bom import STATUS_MAPPED, material_totals, unmapped_products
from dashboard.domain.constants import MATERIAL_UNITS, MATERIALS, SIZE_SORT
from dashboard.domain.formatting import format_quantity
from dashboard.services.pipeline import DashboardView
from dashboard.ui.components import dataframe, download_csv, kpi_row, render_chart, section

FOOTNOTE = (
    "Extra Shot is excluded. FOOD products do not consume beverage ingredients. "
    "A dash or blank BOM cell is treated as zero. ESPRESSO without a size uses its "
    "fixed 18g beans recipe."
)


def render(view: DashboardView) -> None:
    st.subheader("🧪 Bill of Materials (BOM)")
    st.caption(
        "Estimated ingredient consumption calculated from product units sold and "
        "the recipe assigned to each product category."
    )

    totals = material_totals(view.bom_usage)
    _render_totals(totals)
    st.divider()
    _render_consumption_chart(totals)
    st.divider()
    _render_product_level(view)
    st.caption(FOOTNOTE)
    st.divider()
    _render_breakdown(view, "Category", "Material Consumption by Category")
    st.divider()
    _render_breakdown(view, "Size", "Material Consumption by Product Size")


def _render_totals(totals: dict[str, float]) -> None:
    section("Total Material Consumption")
    kpi_row(
        [
            (f"{material} Used ({MATERIAL_UNITS[material]})", format_quantity(totals[material]))
            for material in MATERIALS
        ]
    )


def _render_consumption_chart(totals: dict[str, float]) -> None:
    section("Material Consumption by Ingredient")
    table = pd.DataFrame(
        {
            "Material": MATERIALS,
            "Total Used": [totals[m] for m in MATERIALS],
            "Unit": [MATERIAL_UNITS[m] for m in MATERIALS],
        }
    )
    positive = table[table["Total Used"] > 0]
    if positive.empty:
        st.info("No material consumption could be calculated for the selected period.")
        return
    render_chart(material_bar(positive, "Total Estimated Material Consumption"))
    dataframe(table)


def _render_product_level(view: DashboardView) -> None:
    section(
        "Product-Level BOM Usage",
        "Products are grouped by category. Only materials used by each category are "
        "displayed. Each category has its own total.",
    )

    if view.bom_usage.empty:
        st.info("No product-level BOM data is available.")
        return

    exports = []
    for category in sorted(view.bom_usage["Category"].dropna().unique()):
        table, active_materials, units = _category_table(view.bom_usage, category)
        if table.empty:
            continue
        _render_category_block(category, table, active_materials, units)
        exports.append(table.assign(Category=category).loc[:, ["Category"] + list(table.columns)])
        st.divider()

    if exports:
        download_csv(
            pd.concat(exports, ignore_index=True),
            "⬇️ Download Product-Level BOM CSV",
            "product_level_bom_usage.csv",
            key="download_bom_detail",
        )

    unmapped = unmapped_products(view.bom_usage)
    if not unmapped.empty:
        with st.expander("⚠️ Products without a matching BOM recipe"):
            dataframe(unmapped[["Product", "Category", "Size", "Units Sold", "BOM Status"]])


def _category_table(bom_usage: pd.DataFrame, category: str) -> tuple[pd.DataFrame, list[str], int]:
    """Build one category's detail table plus its active materials and units."""
    data = bom_usage[bom_usage["Category"] == category].copy()
    if data.empty:
        return pd.DataFrame(), [], 0

    active = [m for m in MATERIALS if data[f"Total {m}"].sum() > 0]
    units = int(data["Units Sold"].sum())

    columns = ["Product", "Size", "Units Sold"]
    for material in active:
        columns += [f"{material} / Unit", f"Total {material}"]

    table = data[columns].rename(
        columns={f"{m} / Unit": f"{m}/Unit" for m in active}
    )
    table["_sort"] = table["Size"].map(SIZE_SORT).fillna(99)
    table = table.sort_values(["_sort", "Product"]).drop(columns="_sort")

    # None keeps the numeric columns float-typed so Arrow does not stringify them.
    total_row = {column: None for column in table.columns}
    total_row["Product"] = "TOTAL"
    total_row["Size"] = ""
    total_row["Units Sold"] = units
    for material in active:
        total_row[f"Total {material}"] = float(data[f"Total {material}"].sum())

    table = pd.concat([table, pd.DataFrame([total_row])], ignore_index=True)
    return table, active, units


def _render_category_block(category: str, table: pd.DataFrame, active: list[str], units: int) -> None:
    st.markdown(f"#### {category}")
    summary = [("Units Sold", f"{units:,}")]
    summary += [
        (f"{material} Used", f"{format_quantity(table.iloc[:-1][f'Total {material}'].sum())} {MATERIAL_UNITS[material]}")
        for material in active
    ]
    kpi_row(summary, columns=min(len(summary), 4))

    config = {"Units Sold": st.column_config.NumberColumn("Units Sold", format="%d")}
    for material in active:
        config[f"{material}/Unit"] = st.column_config.NumberColumn(f"{material}/Unit", format="%.2f")
        config[f"Total {material}"] = st.column_config.NumberColumn(f"Total {material}", format="%.2f")

    dataframe(table, column_config=config)


def _render_breakdown(view: DashboardView, dimension: str, title: str) -> None:
    section(title)
    breakdown = view.material_breakdown(dimension)
    if breakdown.empty:
        st.info("No BOM data available for this selection.")
        return
    dataframe(breakdown)
