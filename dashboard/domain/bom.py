"""Bill of Materials: parse the reference sheet and estimate consumption."""
from __future__ import annotations

import copy
import logging
import re
from dataclasses import dataclass

import numpy as np
import pandas as pd

from dashboard.domain.constants import (
    BOM_COLUMNS,
    DEFAULT_BOM,
    MATERIALS,
    RECIPE_SIZES,
    SIZE_SORT,
)
from dashboard.domain.normalizers import (
    is_missing,
    normalize_category,
    normalize_name,
)
from dashboard.exceptions import BomFormatError

logger = logging.getLogger(__name__)

STATUS_MAPPED = "Mapped"
STATUS_FOOD = "Non-BOM product"
STATUS_UNMAPPED = "Unmapped category"
STATUS_NO_RECIPE = "No recipe for category/size"

_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")
_DASHES = {"-", "\u2013", "\u2014"}
_MATERIAL_ALIASES = {
    normalize_name(alias): material
    for material, aliases in BOM_COLUMNS.items()
    for alias in aliases
}

Recipes = dict[str, dict[str, dict[str, float]]]


@dataclass(frozen=True)
class BomMapping:
    """Resolved recipes plus where they came from."""

    recipes: Recipes
    source: str = "default"
    warning: str | None = None


def parse_bom_number(value) -> float:
    """Numeric value from a cell that may contain units or dashes."""
    if is_missing(value):
        return 0.0
    if isinstance(value, (int, float, np.number)):
        return float(value)

    text = str(value).strip()
    if not text or text in _DASHES:
        return 0.0

    match = _NUMBER.search(text.replace(",", ""))
    return float(match.group()) if match else 0.0


def resolve_bom_mapping(bom_df: pd.DataFrame | None) -> BomMapping:
    """Return workbook recipes, falling back to defaults with a warning."""
    if bom_df is None or bom_df.empty:
        return BomMapping(
            recipes=copy.deepcopy(DEFAULT_BOM),
            source="default",
            warning=(
                "No BOM sheet was found. Ingredient usage is estimated with the "
                "built-in default recipes."
            ),
        )

    try:
        return BomMapping(recipes=build_bom_mapping(bom_df), source="workbook")
    except BomFormatError as error:
        logger.warning("BOM sheet rejected, using defaults: %s", error)
        return BomMapping(
            recipes=copy.deepcopy(DEFAULT_BOM),
            source="default",
            warning=(
                f"The BOM sheet could not be read ({error}) Ingredient usage is "
                "estimated with the built-in default recipes."
            ),
        )


def build_bom_mapping(bom_df: pd.DataFrame) -> Recipes:
    """Parse the two-row grouped BOM header into {category: {size: {material: qty}}}."""
    raw = bom_df.copy()

    if len(raw) < 3 or raw.shape[1] < 2:
        raise BomFormatError("the sheet needs a group row, a size row and recipe rows")

    groups = _flatten_group_header(raw.iloc[0].tolist())
    sizes = raw.iloc[1].tolist()
    mapping: Recipes = {}

    for _, row in raw.iloc[2:].iterrows():
        category = row.iloc[0]
        if is_missing(category) or not str(category).strip():
            continue

        category_key = normalize_category(category)
        mapping.setdefault(category_key, {})

        for column_index in range(1, min(len(row), len(groups))):
            material = _MATERIAL_ALIASES.get(normalize_name(groups[column_index]))
            if material is None:
                continue

            size = _clean_size(sizes[column_index] if column_index < len(sizes) else None)
            if size is None:
                continue

            quantity = parse_bom_number(row.iloc[column_index])
            if quantity:
                mapping[category_key].setdefault(size, {})[material] = quantity

    if not mapping:
        raise BomFormatError("no recipe rows were found")

    return mapping


def _flatten_group_header(header_row: list) -> list[str]:
    """Forward-fill merged group headers; the first column is the category name."""
    flattened, current_group = ["CATEGORY"], ""

    for index, group in enumerate(header_row):
        if index == 0:
            continue
        if not is_missing(group) and str(group).strip() and not str(group).startswith("Unnamed"):
            current_group = str(group).strip()
        flattened.append(current_group)

    return flattened


def _clean_size(value) -> str | None:
    size = str(value).strip().upper() if not is_missing(value) else ""
    return size if size in RECIPE_SIZES else None


def calculate_bom_usage(product_df: pd.DataFrame, recipes: Recipes) -> pd.DataFrame:
    """Per-product estimated material usage for the current selection."""
    if product_df.empty:
        return pd.DataFrame()

    grouped = (
        product_df.groupby(["Product", "Base Product", "Category", "Size"], dropna=False)[
            "Units Sold"
        ]
        .sum()
        .reset_index()
    )

    rows = []
    for _, item in grouped.iterrows():
        category = normalize_category(item["Category"])
        size = str(item["Size"]).upper()
        units = int(item["Units Sold"])

        recipe = recipes.get(category, {}).get(_recipe_size(category, size), {})
        row = {
            "Product": item["Product"],
            "Base Product": item["Base Product"],
            "Category": category or "Uncategorized",
            "Size": size,
            "Units Sold": units,
            "BOM Status": _bom_status(category, recipe),
        }

        for material in MATERIALS:
            per_unit = float(recipe.get(material, 0.0))
            row[f"{material} / Unit"] = per_unit
            row[f"Total {material}"] = per_unit * units

        rows.append(row)

    result = pd.DataFrame(rows)
    return result.sort_values(["Category", "Product"]).reset_index(drop=True)


def _recipe_size(category: str, size: str) -> str:
    """Espresso has no size on the menu, so an unsized cup uses the M recipe."""
    return "M" if category == "ESPRESSO" and size in ("OTHER", "") else size


def _bom_status(category: str, recipe: dict) -> str:
    if category == "FOOD":
        return STATUS_FOOD
    if category in ("", "UNCATEGORIZED"):
        return STATUS_UNMAPPED
    if not recipe:
        return STATUS_NO_RECIPE
    return STATUS_MAPPED


def material_totals(bom_usage: pd.DataFrame) -> dict[str, float]:
    """Total quantity per material across the whole selection."""
    if bom_usage.empty:
        return {material: 0.0 for material in MATERIALS}
    return {
        material: float(bom_usage[f"Total {material}"].sum()) for material in MATERIALS
    }


def material_breakdown(bom_usage: pd.DataFrame, dimension: str) -> pd.DataFrame:
    """Material totals grouped by 'Category' or 'Size', sorted for display."""
    if bom_usage.empty or dimension not in bom_usage.columns:
        return pd.DataFrame()

    rows = []
    for key, group in bom_usage.groupby(dimension):
        row = {dimension: key, "Units Sold": int(group["Units Sold"].sum())}
        for material in MATERIALS:
            row[material] = float(group[f"Total {material}"].sum())
        rows.append(row)

    frame = pd.DataFrame(rows)
    if dimension == "Size":
        frame["_sort"] = frame["Size"].map(SIZE_SORT).fillna(99)
        frame = frame.sort_values("_sort").drop(columns="_sort")
    else:
        frame = frame.sort_values("Units Sold", ascending=False)
    return frame.reset_index(drop=True)


def unmapped_products(bom_usage: pd.DataFrame) -> pd.DataFrame:
    """Products whose category or size has no recipe, for the review expander."""
    if bom_usage.empty:
        return pd.DataFrame()
    return bom_usage[bom_usage["BOM Status"] != STATUS_MAPPED]
