"""Product-level transformation: one row per product entry per transaction."""
from __future__ import annotations

import pandas as pd

from dashboard.domain.constants import SIZE_SORT
from dashboard.domain.normalizers import (
    extract_size,
    normalize_category,
    normalize_product,
    strip_size,
)
from dashboard.exceptions import SchemaError

PRODUCT_COLUMNS = ["Transaction No", "Order Time", "Outlet", "Product"]
UNCATEGORIZED = "Uncategorized"


def prepare_category_mapping(category_df: pd.DataFrame | None) -> dict[str, str]:
    """Build {product_key: category} from the Category reference sheet."""
    if category_df is None or category_df.empty:
        return {}

    frame = _validate_category_sheet(category_df)
    frame = frame[["Product", "Category"]].copy()
    frame["Product"] = frame["Product"].fillna("").astype(str).str.strip()
    frame["Category"] = frame["Category"].fillna("").astype(str).str.strip()
    frame["_product_key"] = frame["Product"].apply(normalize_product)

    frame = frame[(frame["_product_key"] != "") & (frame["Category"] != "")]
    frame = frame.drop_duplicates(subset="_product_key", keep="first")

    return dict(zip(frame["_product_key"], frame["Category"]))


def _validate_category_sheet(category_df: pd.DataFrame) -> pd.DataFrame:
    from dashboard.domain.normalizers import normalize_name

    lookup = {normalize_name(col): col for col in category_df.columns}
    rename_map = {}

    for column in ("Product", "Category"):
        source = lookup.get(normalize_name(column))
        if source is None:
            raise SchemaError(f"The Category sheet is missing the '{column}' column.")
        rename_map[source] = column

    return category_df.rename(columns=rename_map)


def prepare_products(df: pd.DataFrame, category_mapping: dict[str, str]) -> pd.DataFrame:
    """Explode comma-separated product entries and enrich them.

    Adds: Units Sold, Size, Base Product, Category and _product_key.
    """
    available = [column for column in PRODUCT_COLUMNS if column in df.columns]
    frame = df[available].copy()

    frame["Product"] = frame["Product"].fillna("").astype(str).str.split(",")
    frame = frame.explode("Product")
    frame["Product"] = frame["Product"].astype(str).str.strip()
    frame = frame[frame["Product"].ne("")].copy()

    frame["Units Sold"] = 1
    frame["Size"] = frame["Product"].apply(extract_size).fillna("Other")
    frame["Base Product"] = frame["Product"].apply(strip_size)
    frame["_product_key"] = frame["Base Product"].apply(normalize_product)
    frame["Category"] = (
        frame["_product_key"].map(category_mapping).fillna(UNCATEGORIZED)
    )
    frame["Category"] = frame["Category"].apply(normalize_category)

    return frame.reset_index(drop=True)


def size_sort_key(size) -> int:
    """Order sizes S, M, L, XL, Other and push anything unknown last."""
    return SIZE_SORT.get(str(size).upper(), 99)
