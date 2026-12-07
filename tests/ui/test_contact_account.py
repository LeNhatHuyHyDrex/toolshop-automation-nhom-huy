"""UI - contact form and account page (spec 3.2, group "lien he, tai khoan", situation "tai tep len")."""
import pytest
from playwright.sync_api import expect

from pages.account_page import AccountPage
from pages.contact_page import ContactPage

pytestmark = pytest.mark.ui

MESSAGE = "Automated test message from our group, long enough to pass the validation rule."


@pytest.mark.smoke
def test_contact_empty_form_shows_required_errors(page):
    """Goal: client-side validation of the contact form.
    Precondition: none.
    Expected: "Subject is required" and "Message is required"."""
    contact = ContactPage(page).open().submit()
    expect(contact.errors.filter(has_text="Subject is required")).to_be_visible()
    expect(contact.errors.filter(has_text="Message is required")).to_be_visible()


@pytest.mark.regression
def test_contact_without_subject_shows_error(page):
    """Goal: the subject field has its own required message.
    Precondition: a fresh contact form, subject left blank.
    Expected: the subject field shows exactly "Subject is required"."""
    contact = ContactPage(page).open()
    contact.submit()
    expect(contact.subject_error).to_have_text("Subject is required")


@pytest.mark.regression
def test_contact_attachment_with_content_is_rejected(page, tmp_path):
    """Goal: upload a file with the contact form; the rule "only empty files" is enforced.
    Precondition: a .txt file that contains text, all other fields valid (subject "Webmaster").
    Expected: exactly one error, "File should be empty."."""
    note = tmp_path / "note.txt"
    note.write_text("not empty")
    contact = ContactPage(page).open().fill_form("QA", "Bot", "qa@example.com", "webmaster", MESSAGE)
    contact.attach(note).submit()
    expect(contact.errors).to_have_text(["File should be empty."])


@pytest.mark.regression
def test_account_logged_in_user_sees_own_name(logged_in_page):
    """Goal: reuse a saved login (storage_state, fixture auth_state in conftest.py).
    Precondition: the group's own account, logged in once per session.
    Expected: the account page opens with title "My account" and the menu shows "QA Bot"."""
    account = AccountPage(logged_in_page).open()
    expect(account.title).to_have_text("My account")
    expect(account.nav_menu).to_contain_text("QA Bot")
