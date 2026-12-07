"""UI - product detail page (spec 3.2, group "chi tiet san pham")."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_product_add_quantity_three_updates_cart_badge(page):
    """Goal: add-to-cart uses the chosen quantity.
    Precondition: product "Claw Hammer" exists, the cart is empty (new browser context).
    Expected: the cart badge in the menu shows 3."""
    product = HomePage(page).open().open_product("Claw Hammer")
    expect(product.name).to_have_text("Claw Hammer")
    product.add_to_cart(quantity=3)
    expect(product.cart_quantity).to_have_text("3")


@pytest.mark.regression
def test_product_add_to_cart_shows_success_message(page):
    """Goal: the shopper gets the right feedback after add-to-cart.
    Precondition: product "Combination Pliers" exists.
    Expected: the toast says exactly "Product added to shopping cart."."""
    product = HomePage(page).open().open_product("Combination Pliers").add_to_cart()
    expect(product.toast.first).to_have_text("Product added to shopping cart.")


@pytest.mark.regression
def test_product_detail_shows_name_and_positive_price(page):
    """Goal: the detail page shows the product that was clicked.
    Precondition: product "Claw Hammer" exists.
    Expected: the title is "Claw Hammer" and the unit price is greater than 0."""
    product = HomePage(page).open().open_product("Claw Hammer")
    expect(product.name).to_have_text("Claw Hammer")
    assert product.price() > 0
