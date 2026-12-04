import pandas as pd
import pytest

from dashboard.domain.cleaning import clean_transactions
from dashboard.domain.products import prepare_category_mapping, prepare_products
from dashboard.exceptions import SchemaError


def test_prepare_category_mapping_normalises_keys(category_df):
    mapping = prepare_category_mapping(category_df)
    assert mapping["latte"] == "Latte"
    assert mapping["croissant"] == "Food"


def test_prepare_category_mapping_rejects_bad_sheet():
    with pytest.raises(SchemaError):
        prepare_category_mapping(pd.DataFrame({"Name": ["Latte"]}))


def test_prepare_products_explodes_and_classifies(transactions_df, category_df):
    frame = clean_transactions(transactions_df)
    products = prepare_products(frame, prepare_category_mapping(category_df))

    # 3 transactions, 5 comma-separated product entries
    assert len(products) == 5
    assert products["Units Sold"].sum() == 5

    latte_l = products[(products["Product"] == "Latte (L)")].iloc[0]
    assert latte_l["Base Product"] == "Latte"
    assert latte_l["Size"] == "L"
    assert latte_l["Category"] == "LATTE"

    espresso = products[products["Product"] == "Espresso"].iloc[0]
    assert espresso["Size"] == "Other"


def test_unmapped_products_become_uncategorized(transactions_df):
    frame = clean_transactions(transactions_df)
    products = prepare_products(frame, {})
    assert set(products["Category"]) == {"UNCATEGORIZED"}


def test_empty_product_entries_are_dropped(transactions_df):
    frame = transactions_df.copy()
    frame.loc[0, "Product"] = " , Latte (M) , "
    cleaned = clean_transactions(frame)
    products = prepare_products(cleaned, {})
    assert "" not in set(products["Product"])
