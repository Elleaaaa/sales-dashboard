import pandas as pd
import pytest

from dashboard.domain.cleaning import clean_transactions, filter_by_date, validate_columns
from dashboard.exceptions import EmptyDatasetError, SchemaError


def test_validate_columns_renames_and_adds_optional(transactions_df):
    frame = transactions_df.rename(columns={"Order Time": " order   time "})
    frame = frame.drop(columns=["Payment"])
    result = validate_columns(frame)

    assert "Order Time" in result.columns
    assert "Payment" in result.columns
    assert result["Payment"].eq("").all()


def test_validate_columns_reports_all_missing_required(transactions_df):
    frame = transactions_df.drop(columns=["Product", "Total Sales (Rp)"])
    with pytest.raises(SchemaError) as error:
        validate_columns(frame)
    assert "Product" in str(error.value)
    assert "Total Sales (Rp)" in str(error.value)


def test_clean_transactions_adds_time_helpers(transactions_df):
    result = clean_transactions(transactions_df)

    assert result["Order Time"].dtype.kind == "M"
    assert result["Total Sales (Rp)"].sum() == pytest.approx(125000.0)
    assert result["Sisa Tagihan (Rp.)"].sum() == pytest.approx(5000.0)
    assert list(result["Hour"]) == [9, 14, 19]
    assert result["Day"].iloc[0] == "Saturday"
    assert {"Date", "Month", "Year", "Weekday"}.issubset(result.columns)


def test_clean_transactions_drops_unparsable_dates(transactions_df):
    frame = transactions_df.copy()
    frame.loc[0, "Order Time"] = "not a date"
    result = clean_transactions(frame)
    assert len(result) == 2


def test_clean_transactions_raises_when_nothing_parses(transactions_df):
    frame = transactions_df.copy()
    frame["Order Time"] = "nope"
    with pytest.raises(EmptyDatasetError):
        clean_transactions(frame)


def test_filter_by_date_is_inclusive(transactions_df):
    frame = clean_transactions(transactions_df)
    dates = sorted(frame["Date"].unique())
    result = filter_by_date(frame, dates[0], dates[0])
    assert len(result) == 2
