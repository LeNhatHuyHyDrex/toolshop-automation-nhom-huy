"""Flaky clinic from the buổi 4 worksheet. Run explicitly against PROD."""

import pytest
from playwright.sync_api import expect

from conftest import new_email, register_user, strong_password
from pages.home_page import PRODUCT_LIST, HomePage


def test_patient1_search_hammer(page):
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    home.search("hammer")
    expect(home.search_completed).to_be_visible()
    names = home.product_names.all_inner_texts()
    assert names and all("hammer" in name.lower() for name in names), names


def test_patient2_sort_price_desc(page):
    home = HomePage(page).open()
    with page.expect_response(PRODUCT_LIST):
        home.sort_by("price,desc")
    expect(home.sorting_completed).to_be_visible()
    prices = home.prices()
    assert prices and prices == sorted(prices, reverse=True), prices


@pytest.fixture
def cart_id(api):
    response = api.post("/carts")
    assert response.status == 201, response.text()
    return response.json()["id"]


def test_patient3_a_create_cart(cart_id):
    assert cart_id


def test_patient3_b_add_product_to_its_own_cart(api, cart_id):
    catalogue = api.get("/products", params={"page": 1})
    assert catalogue.ok, catalogue.text()
    product = catalogue.json()["data"][0]
    response = api.post(f"/carts/{cart_id}", data={"product_id": product["id"], "quantity": 1})
    assert response.ok, response.text()


def test_patient4_register_clinic_user(api):
    response = register_user(api, new_email(), strong_password())
    assert response.status == 201, response.text()


def test_patient5_filter_prices_after_slider_moves(page):
    home = HomePage(page).open()
    expect(home.slider_max).to_be_visible()
    for _ in range(4):
        with page.expect_response(PRODUCT_LIST) as filtered:
            home.slider_max.press("PageDown")
    expect(home.slider_max).to_have_attribute("aria-valuenow", "20")
    assert filtered.value.ok, filtered.value.status
    names = [item["name"] for item in filtered.value.json()["data"]]
    assert names, "price filter returned no products"
    expect(home.product_names).to_have_text(names)
    prices = home.prices()
    assert prices and all(price <= 20 for price in prices), prices
