"""
Smoke Tests — Login & Page Load

6 tests verifying that all roles can log in and the landing page loads correctly.

Markers: smoke
"""

import os
import time

import allure
import pytest
from dotenv import load_dotenv

from pages.email_input_page import EmailInputPage

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "https://tickets.medzeninnovations.in")


@allure.feature("Authentication")
@allure.story("Email Input Page")
@pytest.mark.smoke
def test_page_title(browser):
    """Email input page loads and title contains 'MedZen'."""
    browser.get(f"{BASE_URL}/email-input")
    page = EmailInputPage(browser)

    assert page.is_loaded(), "Email input field not found on /email-input"
    title = browser.title
    assert "MedZen" in title or "medzen" in title.lower(), (
        f"Expected 'MedZen' in page title, got: '{title}'"
    )


@allure.feature("Authentication")
@allure.story("Login — Client")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
def test_client_login(login_as, browser):
    """Client can log in and lands on /dashboard."""
    login_as("client")

    assert "/dashboard" in browser.current_url, (
        f"Client did not land on /dashboard after login. URL: {browser.current_url}"
    )


@allure.feature("Authentication")
@allure.story("Login — Employee")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
def test_employee_login(login_as, browser):
    """Employee can log in and lands on /dashboard."""
    login_as("employee")

    assert "/dashboard" in browser.current_url, (
        f"Employee did not land on /dashboard after login. URL: {browser.current_url}"
    )


@allure.feature("Authentication")
@allure.story("Login — Freelancer")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
def test_freelancer_login(login_as, browser):
    """Freelancer can log in and lands on /dashboard."""
    login_as("freelancer")

    assert "/dashboard" in browser.current_url, (
        f"Freelancer did not land on /dashboard after login. URL: {browser.current_url}"
    )


@allure.feature("Authentication")
@allure.story("Login — Admin")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
def test_admin_login(login_as, browser):
    """Admin can log in and lands on /admin-dashboard."""
    login_as("admin")

    assert "admin-dashboard" in browser.current_url, (
        f"Admin did not land on /admin-dashboard after login. URL: {browser.current_url}"
    )


@allure.feature("Authentication")
@allure.story("Login — Invalid Email")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.smoke
def test_invalid_email_does_not_proceed(browser):
    """Submitting a format-invalid email keeps the user off /dashboard.

    Uses a string without '@' so the frontend rejects it without sending
    an OTP request to the backend.
    """
    browser.get(f"{BASE_URL}/email-input")
    page = EmailInputPage(browser)
    page.enter_email("notanemail")

    try:
        page.click_get_otp()
    except Exception:
        pass  # Button was disabled — frontend correctly blocked the invalid input

    time.sleep(2)

    assert "/dashboard" not in browser.current_url, (
        f"User with invalid email landed on dashboard — this should not happen. "
        f"URL: {browser.current_url}"
    )
