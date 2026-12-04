import io
from types import SimpleNamespace

import pandas as pd
import pytest

from dashboard.exceptions import FileLoadError, UnsupportedFormatError
from dashboard.io.loading import read_uploaded_file


def _upload(name: str, payload: bytes) -> SimpleNamespace:
    return SimpleNamespace(name=name, getvalue=lambda: payload)


def test_reads_first_sheet_and_reference_sheets(uploaded):
    data = read_uploaded_file(uploaded)
    assert "Product" in data.transactions.columns
    assert data.category is None
    assert data.sheet_names == ("Data",)


def test_reads_category_and_bom_sheets(transactions_df, category_df, bom_df):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        transactions_df.to_excel(writer, sheet_name="Sales", index=False)
        category_df.to_excel(writer, sheet_name=" Category ", index=False)
        bom_df.to_excel(writer, sheet_name="BOM", index=False, header=False)

    data = read_uploaded_file(_upload("book.xlsx", buffer.getvalue()))
    assert data.category is not None and "Category" in data.category.columns
    assert data.bom is not None and data.bom.shape[0] == 5


def test_reads_csv_with_semicolons(transactions_df):
    payload = transactions_df.to_csv(index=False, sep=";").encode()
    data = read_uploaded_file(_upload("sales.csv", payload))
    assert "Order Time" in data.transactions.columns


def test_reads_tab_separated_txt(transactions_df):
    payload = transactions_df.to_csv(index=False, sep="\t").encode()
    data = read_uploaded_file(_upload("sales.txt", payload))
    assert "Order Time" in data.transactions.columns


def test_rejects_unsupported_extension():
    with pytest.raises(UnsupportedFormatError):
        read_uploaded_file(_upload("sales.pdf", b"%PDF-1.4"))


def test_rejects_corrupt_excel():
    with pytest.raises(FileLoadError):
        read_uploaded_file(_upload("broken.xlsx", b"not really a workbook"))
