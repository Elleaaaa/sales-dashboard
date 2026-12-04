import pandas as pd
import pytest

from dashboard.domain import analytics
from dashboard.domain.cleaning import clean_transactions


@pytest.fixture
def clean(transactions_df):
    return clean_transactions(transactions_df)


def test_compute_kpis(clean):
    products = pd.DataFrame({"Units Sold": [1, 1, 1]})
    kpis = analytics.compute_kpis(clean, products)

    assert kpis.total_sales == pytest.approx(125000.0)
    assert kpis.total_transactions == 3
    assert kpis.average_order_value == pytest.approx(125000.0 / 3)
    assert kpis.outstanding_balance == pytest.approx(5000.0)
    assert kpis.product_entries == 3
    assert kpis.active_outlets == 2


def test_average_order_value_is_zero_without_transactions(clean):
    empty = clean.iloc[0:0]
    kpis = analytics.compute_kpis(empty, pd.DataFrame())
    assert kpis.average_order_value == 0.0


def test_daily_sales_sorted_by_date(clean):
    result = analytics.daily_sales(clean)
    assert list(result["Date"]) == sorted(result["Date"])
    assert result[analytics.SALES].sum() == pytest.approx(125000.0)


def test_sales_by_orders_descending(clean):
    result = analytics.sales_by(clean, "Outlet")
    assert result.iloc[0]["Outlet"] == "Sudirman"
    assert result.iloc[0][analytics.SALES] == pytest.approx(85000.0)


def test_hourly_sales_fills_missing_hours(clean):
    result = analytics.hourly_sales(clean)
    assert len(result) == 24
    assert list(result["Hour"]) == list(range(24))
    assert result.loc[result["Hour"] == 9, analytics.SALES].iloc[0] == pytest.approx(55000.0)


def test_weekday_sales_follows_calendar_order(clean):
    result = analytics.weekday_sales(clean)
    assert list(result["Day"]) == ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def test_transactions_by_counts_distinct_numbers(clean):
    result = analytics.transactions_by(clean, "Outlet")
    assert result.set_index("Outlet").loc["Sudirman", "Transactions"] == 2


def test_top_products_limits_and_orders():
    products = pd.DataFrame({"Product": ["a", "b", "c"], "Units Sold": [1, 5, 3]})
    assert list(analytics.top_products(products, limit=2)["Product"]) == ["b", "c"]
    assert list(analytics.top_products(products, limit=2, ascending=True)["Product"]) == ["a", "c"]


def test_units_by_size_reindexes(clean):
    products = pd.DataFrame({"Size": ["M", "M"], "Units Sold": [1, 2]})
    result = analytics.units_by_size(products, ["S", "M", "L"])
    assert dict(zip(result["Size"], result["Units Sold"])) == {"S": 0, "M": 3, "L": 0}


def test_search_transactions_is_case_insensitive(clean):
    display = clean[["Transaction No", "Product"]].astype(str)
    assert len(analytics.search_transactions(display, "latte")) == 2
    assert len(analytics.search_transactions(display, "nothing")) == 0
    assert len(analytics.search_transactions(display, "")) == 3


def test_empty_inputs_return_empty_frames(clean):
    empty = clean.iloc[0:0]
    for frame in (
        analytics.sales_by(empty, "Outlet"),
        analytics.hourly_sales(empty),
        analytics.weekday_sales(empty),
        analytics.units_by(empty, "Category"),
    ):
        assert frame.empty
