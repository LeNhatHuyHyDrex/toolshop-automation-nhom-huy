import pytest
from playwright.sync_api import expect

from pages.contact_page import ContactPage


@pytest.mark.regression
@pytest.mark.ui
def test_contact_without_subject_shows_error(page):
    """Goal: validate the subject field.
    Precondition: the subject is still blank on a fresh contact form.
    Expected: the subject field shows its own required message.
    """
    contact = ContactPage(page).open()
    contact.submit()
    expect(contact.subject_error).to_have_text("Subject is required")
