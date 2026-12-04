import pandas as pd
import pytest

from dashboard.domain.bom import (
    STATUS_FOOD,
    STATUS_MAPPED,
    STATUS_UNMAPPED,
    build_bom_mapping,
    calculate_bom_usage,
    material_breakdown,
    material_totals,
    parse_bom_number,
    resolve_bom_mapping,
    unmapped_products,
)
from dashboard.domain.constants import DEFAULT_BOM


@pytest.mark.parametrize(
    "raw,expected",
    [("18", 18.0), ("18 gr", 18.0), ("-", 0.0), (None, 0.0), (12.5, 12.5), ("1,200", 1200.0)],
)
def test_parse_bom_number(raw, expected):
    assert parse_bom_number(raw) == pytest.approx(expected)


def test_build_bom_mapping_reads_grouped_header(bom_df):
    mapping = build_bom_mapping(bom_df)
    assert mapping["LATTE"]["M"] == {"Beans": 18.0, "Milk": 100.0}
    assert mapping["LATTE"]["L"] == {"Beans": 27.0, "Milk": 150.0}
    assert mapping["ESPRESSO"]["M"] == {"Beans": 18.0}


def test_resolve_bom_mapping_falls_back_with_warning():
    result = resolve_bom_mapping(None)
    assert result.source == "default"
    assert result.warning
    assert result.recipes["TEA"]["L"]["Tea"] == 265


def test_resolve_bom_mapping_does_not_share_default_state():
    """Regression: the old code returned DEFAULT_BOM.copy(), a shallow copy."""
    first = resolve_bom_mapping(None)
    first.recipes["TEA"]["L"]["Tea"] = 0
    second = resolve_bom_mapping(None)
    assert second.recipes["TEA"]["L"]["Tea"] == 265
    assert DEFAULT_BOM["TEA"]["L"]["Tea"] == 265


def test_resolve_bom_mapping_warns_on_malformed_sheet():
    result = resolve_bom_mapping(pd.DataFrame([["only one row"]]))
    assert result.source == "default"
    assert "could not be read" in result.warning


def test_calculate_bom_usage_maps_sizes_and_totals(bom_df):
    recipes = build_bom_mapping(bom_df)
    products = pd.DataFrame(
        {
            "Product": ["Latte (L)", "Latte (M)", "Croissant"],
            "Base Product": ["Latte", "Latte", "Croissant"],
            "Category": ["LATTE", "LATTE", "FOOD"],
            "Size": ["L", "M", "Other"],
            "Units Sold": [2, 1, 3],
        }
    )
    usage = calculate_bom_usage(products, recipes)

    latte_l = usage[usage["Product"] == "Latte (L)"].iloc[0]
    assert latte_l["BOM Status"] == STATUS_MAPPED
    assert latte_l["Total Beans"] == pytest.approx(54.0)
    assert latte_l["Total Milk"] == pytest.approx(300.0)

    croissant = usage[usage["Product"] == "Croissant"].iloc[0]
    assert croissant["BOM Status"] == STATUS_FOOD
    assert croissant["Total Beans"] == 0.0

    totals = material_totals(usage)
    assert totals["Beans"] == pytest.approx(54 + 18)
    assert totals["Milk"] == pytest.approx(300 + 100)


def test_espresso_without_size_uses_medium_recipe(bom_df):
    products = pd.DataFrame(
        {
            "Product": ["Espresso"],
            "Base Product": ["Espresso"],
            "Category": ["ESPRESSO"],
            "Size": ["Other"],
            "Units Sold": [1],
        }
    )
    usage = calculate_bom_usage(products, build_bom_mapping(bom_df))
    assert usage.iloc[0]["Total Beans"] == pytest.approx(18.0)
    assert usage.iloc[0]["BOM Status"] == STATUS_MAPPED


def test_uncategorized_products_are_flagged(bom_df):
    products = pd.DataFrame(
        {
            "Product": ["Mystery"],
            "Base Product": ["Mystery"],
            "Category": ["UNCATEGORIZED"],
            "Size": ["M"],
            "Units Sold": [1],
        }
    )
    usage = calculate_bom_usage(products, build_bom_mapping(bom_df))
    assert usage.iloc[0]["BOM Status"] == STATUS_UNMAPPED
    assert len(unmapped_products(usage)) == 1


def test_material_breakdown_by_size_is_ordered(bom_df):
    products = pd.DataFrame(
        {
            "Product": ["Latte (L)", "Latte (M)"],
            "Base Product": ["Latte", "Latte"],
            "Category": ["LATTE", "LATTE"],
            "Size": ["L", "M"],
            "Units Sold": [1, 1],
        }
    )
    usage = calculate_bom_usage(products, build_bom_mapping(bom_df))
    breakdown = material_breakdown(usage, "Size")
    assert list(breakdown["Size"]) == ["M", "L"]
    assert breakdown.loc[breakdown["Size"] == "L", "Beans"].iloc[0] == pytest.approx(27.0)
