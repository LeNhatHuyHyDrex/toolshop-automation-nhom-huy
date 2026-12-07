"""UI - shopping cart (spec 3.2, group "gio hang")."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_cart_line_price_equals_unit_price_times_quantity(page):
    """Goal: the cart computes each line correctly.
    Precondition: product "Claw Hammer" exists, the cart is empty.
    Expected: line price = unit price x 2, and the total = the sum of the lines."""
    product = HomePage(page).open().open_product("Claw Hammer")
    expect(product.name).to_have_text("Claw Hammer")
    unit = product.price()  # read the price BEFORE adding
    product.add_to_cart(quantity=2)
    expect(product.cart_quantity).to_have_text("2")
    cart = product.go_to_cart()
    expect(cart.product_titles).to_have_text(["Claw Hammer"])
    expect(cart.line_prices.first).to_be_visible()
    lines = cart.line_totals()
    assert lines == [pytest.approx(unit * 2)], f"unit {unit}, lines {lines}"
    assert cart.total_value() == pytest.approx(sum(lines))


@pytest.mark.regression
def test_cart_continue_shopping_returns_to_product_list(page):
    """Goal: the shopper can go back to the shop from the cart.
    Precondition: one product in the cart.
    Expected: after "Continue Shopping" the product grid is visible again."""
    product = HomePage(page).open().open_product("Claw Hammer").add_to_cart()
    expect(product.cart_quantity).to_have_text("1")  # wait until the cart has the item, then open it
    cart = product.go_to_cart()
    expect(cart.product_titles).to_have_text(["Claw Hammer"])
    cart.continue_shopping.click()
    expect(HomePage(page).product_names.first).to_be_visible()
