"""Property test for the price check in `sources.add` (issue #125)."""
from decimal import Decimal, DecimalException

import pytest

from mcp_server.sources import add

pytest.importorskip("hypothesis")  # tests/mcp also runs with only pytest installed

from hypothesis import example, given  # noqa: E402
from hypothesis import strategies as st  # noqa: E402

PRICES = st.one_of(
    st.text(),
    st.decimals().map(str),
    st.decimals(min_value=0, max_value=10**10, places=2).map(str),
)


@given(PRICES)
@example("1e2")  # exponents and surrounding spaces are accepted on purpose
@example(" 12.50 ")
@example("1e999999")  # overflows in Decimal, which is not an InvalidOperation
def test_add_price_matches_decimal_invariant(price):
    try:
        amount = Decimal(price) * 100
        accepted = amount.is_finite() and 0 < amount < 10**12 and amount == int(amount)
    except DecimalException:
        accepted = False

    products = {}
    if accepted:
        add(products, "SKU", "Item", "books", price, 1)
        assert products["SKU"]["price_paise"] == int(amount)
        assert products["SKU"]["floor_paise"] == int(amount)
        assert products["SKU"]["ceiling_paise"] == int(amount)
    else:
        with pytest.raises(ValueError):
            add(products, "SKU", "Item", "books", price, 1)
        assert products == {}
