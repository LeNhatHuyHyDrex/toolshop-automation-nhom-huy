import pytest
from playwright.sync_api import expect

from pages.contact_page import ContactPage


@pytest.mark.regression
@pytest.mark.ui
def test_contact_without_subject_shows_error(page):
    """An empty subject shows validation when the contact form is submitted."""
    contact = ContactPage(page).open()
    contact.submit()
    expect(contact.errors.first).to_be_visible()
