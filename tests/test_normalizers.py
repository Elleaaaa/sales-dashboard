from dashboard.domain.normalizers import (
    extract_size,
    normalize_category,
    normalize_name,
    normalize_product,
    strip_size,
)


def test_normalize_name_collapses_spacing_and_case():
    assert normalize_name("  Order   Time ") == "order time"


def test_normalize_product_strips_size_suffix():
    assert normalize_product("Latte (L)") == "latte"
    assert normalize_product("FLAVORS LATTE (XL)") == "flavors latte"


def test_normalize_category_uppercases():
    assert normalize_category("  latte  based ") == "LATTE BASED"


def test_extract_size_and_strip():
    assert extract_size("Latte (xl)") == "XL"
    assert extract_size("Latte") is None
    assert strip_size("Latte (M)") == "Latte"
