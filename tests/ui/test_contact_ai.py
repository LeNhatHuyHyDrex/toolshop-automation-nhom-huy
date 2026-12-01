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


@pytest.mark.regression
@pytest.mark.ui
def test_contact_nonempty_attachment_shows_file_error(private_toolshop, page, tmp_path):
    """Goal: validate attachment size.
    Precondition: the other form fields are valid on a private Toolshop.
    Expected: a nonempty text file triggers the attachment size error.
    """
    attachment = tmp_path / "nonempty.txt"
    attachment.write_text("Toolshop test fixture", encoding="utf-8")
    contact = ContactPage(page).open()
    contact.fill_form(
        "QA",
        "Tester",
        "tester@example.com",
        "Customer service",
        "This is a test of the attachment file size validation on a private instance.",
    )
    contact.attach(attachment).submit()
    expect(contact.attachment_error).to_have_text("File should be empty.")
