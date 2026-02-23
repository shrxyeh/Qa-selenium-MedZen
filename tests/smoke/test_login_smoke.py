"""
Smoke Tests — Login & Page Load

6 tests verifying that all roles can log in and the landing page loads correctly.
These tests run on every push/PR (fast, stable, critical path only).

Markers: smoke
"""

import os

import allure
import pytest
from dotenv import load_dotenv

from pages.email_input_page import EmailInputPage
from pages.password_page import PasswordPage
from pages.dashboard_page import DashboardPage

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "https://dev.medzeninnovations.in")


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
    login_as("client")  # wait_for_dashboard() asserts /dashboard URL internally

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
    """Admin can log in and dashboard shows the 'Admin' role label."""
    login_as("admin")
    dashboard = DashboardPage(browser)

    assert "dashboard" in browser.current_url, (
        f"Admin did not land on a dashboard URL after login. URL: {browser.current_url}"
    )
    dashboard.wait_for_spinner_gone(timeout=10)
    assert dashboard.is_visible(dashboard.ADMIN_LABEL, timeout=20), (
        "Admin role label not visible in header for admin user"
    )


@allure.feature("Authentication")
@allure.story("Login — Invalid Email")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.smoke
def test_invalid_email_does_not_proceed(browser):
    """
    Entering an unknown/random email and clicking Get OTP should either:
    - Show an error message, OR
    - Stay on the same page (not navigate to dashboard)

    We verify the user does NOT end up on the dashboard.
    """
    browser.get(f"{BASE_URL}/email-input")
    page = EmailInputPage(browser)
    page.enter_email("nonexistent_test_user_zzz@invalid-domain-xyz.com")
    page.click_get_otp()

    # Should NOT be on dashboard — URL should still be on email-input or password-input
    import time
    time.sleep(3)  # Allow any redirect to complete

    on_dashboard = "/dashboard" in browser.current_url
    assert not on_dashboard, (
        f"User with invalid email landed on dashboard — this should not happen. URL: {browser.current_url}"
    )
