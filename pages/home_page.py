import re

from pages.base_page import BasePage

# PROD loads the grid with "QUERY /products", BUGGY with "GET /products?...". Not /products/search.
PRODUCT_LIST = re.compile(r"/products(\?.*)?$")


class HomePage(BasePage):
    path = "/"

    def __init__(self, page):
        super().__init__(page)
        # Search and sort
        self.search_box = page.get_by_test_id("search-query")
        self.search_button = page.get_by_test_id("search-submit")
        self.search_caption = page.get_by_test_id("search-caption")
        self.search_completed = page.get_by_test_id("search_completed")
        self.search_result_count = page.get_by_test_id("search-result-count")
        self.no_results = page.get_by_test_id("no-results")
        self.sort_select = page.get_by_test_id("sort")
        self.sorting_completed = page.get_by_test_id("sorting_completed")
        # Product grid
        self.product_names = page.get_by_test_id("product-name")
        self.product_prices = page.get_by_test_id("product-price")
        # Filters and slider (spec 3.2)
        self.filter_completed = page.get_by_test_id("filter_completed")
        self.price_slider_max = page.get_by_role("slider").nth(1)
        # Next page. PROD: <button data-test="pagination-next">. BUGGY: <li class="pagination-next"><a>
        # without data-test. Test id first, CSS as fallback, so the same page object works on both.
        self.pagination_next = page.get_by_test_id("pagination-next").or_(page.locator(".pagination-next a"))
        # Footer link that opens a new tab. By role, not test id: the Toolshop used in CI (Docker)
        # has "GitHub repo" without data-test, the public site has "GitHub Source code...".
        self.footer_github = page.get_by_role("link", name=re.compile(r"^GitHub"))

    def open(self):
        """Return only after the first product list has arrived.

        Race in Toolshop: if you search before the initial list arrives, the late initial list
        overwrites the search results. Waiting for that response is synchronisation, not an assertion.
        """
        with self.page.expect_response(lambda r: PRODUCT_LIST.search(r.url) is not None):
            super().open()
        return self

    def search(self, keyword: str):
        self.search_box.fill(keyword)
        self.search_button.click()
        return self

    def sort_by(self, value: str):
        """value: name,asc | name,desc | price,asc | price,desc"""
        self.sort_select.select_option(value)
        return self

    def filter_by_category(self, category: str):
        """Tick a category checkbox in the sidebar, e.g. "Hammer"."""
        self.page.get_by_label(category, exact=True).check()
        return self

    def lower_max_price(self, presses: int) -> list[str]:
        """Press PageDown on the right slider handle (each press = 20 dollars).

        Every press reloads the product list. Returns the product names of the last response,
        so the test can wait for the grid to show exactly those products.
        """
        self.price_slider_max.focus()
        for _ in range(presses):
            with self.page.expect_response(lambda r: PRODUCT_LIST.search(r.url) is not None) as last:
                self.page.keyboard.press("PageDown")
        return [p["name"] for p in last.value.json()["data"]]

    def go_to_next_page(self):
        """Click the next-page control and wait for the new product list."""
        with self.page.expect_response(lambda r: PRODUCT_LIST.search(r.url) is not None):
            self.pagination_next.click()
        return self

    def open_github_in_new_tab(self):
        """Click the GitHub link in the footer and return the new tab (a Playwright Page)."""
        with self.page.context.expect_page() as new_tab:
            self.footer_github.click()
        return new_tab.value

    def product_card(self, name: str):
        # Exact name match: "Pliers" must not match "Combination Pliers".
        return self.product_names.filter(has_text=re.compile(rf"^\s*{re.escape(name)}\s*$"))

    def open_product(self, name: str):
        from pages.product_page import ProductPage

        self.product_card(name).first.click()
        return ProductPage(self.page)

    def prices(self) -> list[float]:
        return [float(p.replace("$", "")) for p in self.product_prices.all_inner_texts()]
