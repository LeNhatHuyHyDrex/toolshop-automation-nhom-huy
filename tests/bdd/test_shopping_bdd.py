"""BDD - one business flow: search -> product -> cart -> check the price (spec 3.7).

Run:  pytest tests/bdd -v
Each row of Examples in shopping.feature becomes its own pytest test.
Step definitions only call page objects: no locator in this file.
"""
import pytest
from playwright.sync_api import expect
from pytest_bdd import given, parsers, scenarios, then, when

from pages.home_page import HomePage

pytestmark = [pytest.mark.bdd, pytest.mark.ui, pytest.mark.regression]

# Path is relative to bdd_features_base_dir in pytest.ini (tests/bdd/features)
scenarios("shopping.feature")


@given("I am on the home page", target_fixture="home")
def home(page):
    return HomePage(page).open()


@when(parsers.parse('I search for "{keyword}"'))
def search(home, keyword):
    home.search(keyword)
    expect(home.search_completed).to_be_visible()


@when(parsers.parse('I open the product "{product}"'), target_fixture="product_page")
def open_product(home, product):
    return home.open_product(product)


@when(parsers.parse("I add it to the cart with quantity {quantity:d}"), target_fixture="unit_price")
def add_to_cart(product_page, quantity):
    expect(product_page.unit_price).to_be_visible()
    unit = product_page.price()  # read the price BEFORE adding
    product_page.add_to_cart(quantity=quantity)
    expect(product_page.cart_quantity).to_have_text(str(quantity))
    return unit


@when("I open the cart", target_fixture="cart")
def open_cart(product_page):
    return product_page.go_to_cart()


@then(parsers.parse('the cart contains "{product}"'))
def cart_contains(cart, product):
    expect(cart.product_titles).to_have_text([product])


@then(parsers.parse("the line price equals the unit price times {quantity:d}"))
def line_price_is_unit_times_quantity(cart, unit_price, quantity):
    expect(cart.line_prices.first).to_be_visible()
    lines = cart.line_totals()
    assert lines == [pytest.approx(unit_price * quantity)], f"unit {unit_price}, lines {lines}"


@then("the cart total equals the sum of the line prices")
def total_is_sum_of_lines(cart):
    expect(cart.total).to_be_visible()
    assert cart.total_value() == pytest.approx(sum(cart.line_totals()))
