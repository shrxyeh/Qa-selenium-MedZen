"""
auth fixtures — role-based login factory.

Usage in tests:
    def test_something(login_as, browser):
        login_as("client")
        # browser is now on the dashboard as the client role
"""

import logging
import os

import pytest
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

# Role → credentials mapping (read from .env at import time)
_ROLE_CREDS = {
    "client": {
        "email": os.getenv("CLIENT_EMAIL", ""),
        "password": os.getenv("CLIENT_PASSWORD", ""),
    },
    "employee": {
        "email": os.getenv("EMPLOYEE_EMAIL", ""),
        "password": os.getenv("EMPLOYEE_PASSWORD", ""),
    },
    "freelancer": {
        "email": os.getenv("FREELANCER_EMAIL", ""),
        "password": os.getenv("FREELANCER_PASSWORD", ""),
    },
    "admin": {
        "email": os.getenv("ADMIN_EMAIL", ""),
        "password": os.getenv("ADMIN_PASSWORD", ""),
    },
}


def _do_login(driver, email: str, password: str) -> None:
    """
    Perform the two-step login:
      1. EmailInputPage: enter email → click Get OTP
      2. PasswordPage: enter password → submit
    """
    # Import here to avoid circular imports
    from pages.email_input_page import EmailInputPage
    from pages.password_page import PasswordPage
    from pages.dashboard_page import DashboardPage

    base_url = os.getenv("BASE_URL", "https://dev.medzeninnovations.in")
    timeout = int(os.getenv("EXPLICIT_WAIT", "15"))

    # Step 1 — Email input
    driver.get(f"{base_url}/email-input")
    email_page = EmailInputPage(driver, timeout=timeout)
    email_page.enter_email(email)
    email_page.click_get_otp()

    # Step 2 — Password (/password-input URL confirmed via locator_discovery.py)
    pwd_page = PasswordPage(driver, timeout=timeout)
    pwd_page.wait_for_password_page()   # wait for /password-input URL + input visible
    pwd_page.enter_password(password)
    pwd_page.click_login()

    # Wait for dashboard
    DashboardPage(driver, timeout=timeout).wait_for_dashboard()
    logger.info("Login successful. Current URL: %s", driver.current_url)


@pytest.fixture(scope="function")
def login_as(browser):
    """
    Factory fixture.  Call login_as('client') in a test to log in as that role.
    Returns the driver (already on the dashboard page).

    Example:
        def test_foo(login_as):
            login_as('client')
    """
    def _factory(role: str):
        role = role.lower()
        if role not in _ROLE_CREDS:
            raise ValueError(f"Unknown role '{role}'. Valid: {list(_ROLE_CREDS.keys())}")
        creds = _ROLE_CREDS[role]
        if not creds["email"] or not creds["password"]:
            raise EnvironmentError(
                f"Credentials for role '{role}' are missing. "
                f"Check {role.upper()}_EMAIL and {role.upper()}_PASSWORD in .env"
            )
        logger.info("Logging in as role: %s (%s)", role, creds["email"])
        _do_login(browser, creds["email"], creds["password"])
        return browser

    return _factory
