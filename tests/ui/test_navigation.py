"""UI - header and footer (spec 3.2, group "dieu huong", situation "tab moi")."""
import re

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = pytest.mark.ui


@pytest.mark.regression
def test_header_labels_are_spelled_correctly(page):
    """Goal: the main controls carry the right labels.
    Precondition: none.
    Expected: the menu link reads "Contact" and the search button reads "Search"."""
    home = HomePage(page).open()
    expect(home.nav_contact).to_have_text("Contact")
    expect(home.search_button).to_have_text("Search")


@pytest.mark.regression
def test_footer_github_link_opens_in_new_tab(page):
    """Goal: an external link opens in a new tab and the shop stays open.
    Precondition: none.
    Expected: a second tab opens on the Toolshop GitHub repository, the first tab keeps the shop."""
    home = HomePage(page).open()
    github_tab = home.open_github_in_new_tab()
    expect(github_tab).to_have_url(re.compile(r"github\.com/testsmith-io/practice-software-testing"))
    expect(home.product_names.first).to_be_visible()
    github_tab.close()
