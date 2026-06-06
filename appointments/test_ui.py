import pytest
from playwright.sync_api import Page, expect
BASE_URL = "http://127.0.0.1:8000"
@pytest.fixture(scope="function")
def page(browser):
    page = browser.new_page()
    yield page
    page.close()
def test_empty_fields_validation(page: Page):
    """При пустых полях форма не отправляется"""
    page.goto(f"{BASE_URL}/patient/appointments/")
    page.wait_for_selector(".btn-primary", timeout=10000)
    page.click(".btn-primary:first-child")
    page.click("button[type='submit']")
    # Проверяем, что URL начинается с /patient/data/ (форма не отправилась)
    assert page.url.startswith(f"{BASE_URL}/patient/data/")
    print("\nФорма не отправилась с пустыми полями")