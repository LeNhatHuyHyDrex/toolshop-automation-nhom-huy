"""UI - product list: search, sort and pagination (spec 3.2, group "danh sach, tim kiem")."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_search_keyword_shows_only_matching_products(page):
    """Goal: search filters the product grid.
    Precondition: none.
    Expected: the caption shows the keyword and every product name contains "pliers"."""
    home = HomePage(page).open().search("pliers")
    expect(home.search_completed).to_be_visible()
    expect(home.search_caption).to_contain_text("pliers")
    names = home.product_names.all_inner_texts()
    assert names, "search returned no products"
    assert all("pliers" in n.lower() for n in names), names


@pytest.mark.regression
def test_search_unknown_keyword_shows_no_results_message(page):
    """Goal: the empty search state tells the shopper that nothing was found.
    Precondition: no product name contains "zzz-no-such-tool".
    Expected: the counter says 0, the message "There are no products found." is shown, the grid is empty."""
    home = HomePage(page).open().search("zzz-no-such-tool")
    expect(home.search_result_count).to_have_text("0 products found for 'zzz-no-such-tool'")
    expect(home.no_results).to_have_text("There are no products found.")
    expect(home.product_names).to_have_count(0)


@pytest.mark.regression
@pytest.mark.parametrize("order", ["price,asc", "price,desc"])
def test_sort_by_price_orders_products(page, order):
    """Goal: sorting by price orders the product grid.
    Precondition: none.
    Expected: the prices on the first page are sorted in the chosen direction."""
    home = HomePage(page).open().sort_by(order)
    expect(home.sorting_completed).to_be_visible()
    prices = home.prices()
    assert prices, "no prices on the first page"
    assert prices == sorted(prices, reverse=order.endswith("desc")), prices


@pytest.mark.regression
def test_catalogue_next_page_shows_other_products(page, api):
    """Goal: the whole catalogue can be browsed page by page.
    Precondition: the API reports more products than fit on one page.
    Expected: after "next page" the first product on the grid is a different one."""
    meta = api.get("/products", params={"page": 1}).json()
    assert meta["total"] > meta["per_page"], "precondition: the catalogue fits on one page"
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    first_page = home.product_names.all_inner_texts()
    home.go_to_next_page()
    expect(home.product_names.first).not_to_have_text(first_page[0])
