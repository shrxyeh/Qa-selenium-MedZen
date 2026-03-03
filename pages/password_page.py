"""
PasswordPage — step 2 of the two-step login flow.

URL: /password-input  (confirmed via locator_discovery.py)

After entering an email on EmailInputPage and clicking 'Get OTP',
the app navigates to /password-input where the user enters their password.

Confirmed locators (locator_discovery.py run 2026-02-22):
  - Password input: input[type='password'] placeholder='Enter password'
  - Login button:   button text='Login' (type=submit)
  - Back button:    button text='Back'  (type=submit) — do NOT click this
"""

import logging

from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class PasswordPage(BasePage):
    # ── Locators ──────────────────────────────────────────────────────────────
    PASSWORD_INPUT    = (By.CSS_SELECTOR, "input[placeholder='Create password']")
    CONFIRM_PASSWORD_INPUT = (By.CSS_SELECTOR, "input[placeholder='Confirm password']")

    # Fallback for old single-field layout
    PASSWORD_INPUT_FALLBACK = (By.CSS_SELECTOR, "input[type='password']")

    # Button — new UI uses "Create Password & Continue"; old used "Login"
    LOGIN_BUTTON = (By.XPATH,
        "//button[normalize-space()='Create Password & Continue' "
        "or normalize-space()='Login']"
    )

    # Last-resort fallback: any submit button that isn't Back / Forgot password
    LOGIN_BUTTON_FALLBACK = (
        By.XPATH,
        "//button[@type='submit'"
        " and normalize-space() != 'Back'"
        " and normalize-space() != 'Forgot password?'"
        " and string-length(normalize-space()) > 1]",
    )

    # Error message
    ERROR_MSG = (By.CSS_SELECTOR, "[class*='error'], [class*='Error'], [role='alert']")

    # ── Actions ───────────────────────────────────────────────────────────────

    def wait_for_password_page(self) -> "PasswordPage":
        try:
            self.wait_for_url_contains("/password-input", timeout=10)
        except Exception:
            logger.warning(
                "URL did not reach /password-input (possible admin/different flow). "
                "Falling back to element visibility check."
            )
        # Wait for either the new or old password input
        try:
            self.wait_for_visible(self.PASSWORD_INPUT, timeout=30)
        except Exception:
            self.wait_for_visible(self.PASSWORD_INPUT_FALLBACK, timeout=10)
        return self

    def is_loaded(self) -> bool:
        return (self.is_visible(self.PASSWORD_INPUT) or
                self.is_visible(self.PASSWORD_INPUT_FALLBACK))

    def enter_password(self, password: str) -> "PasswordPage":
        logger.info("Entering password")
        # Fill primary field
        if self.is_visible(self.PASSWORD_INPUT, timeout=5):
            self.type_text(self.PASSWORD_INPUT, password)
        else:
            self.type_text(self.PASSWORD_INPUT_FALLBACK, password)
        # Fill confirm field if present (new UI has two password fields)
        if self.is_visible(self.CONFIRM_PASSWORD_INPUT, timeout=3):
            logger.info("Confirm password field found — filling it")
            self.type_text(self.CONFIRM_PASSWORD_INPUT, password)
        return self

    def click_login(self) -> "PasswordPage":
        logger.info("Clicking Login button")
        if self.is_visible(self.LOGIN_BUTTON, timeout=5):
            self.click(self.LOGIN_BUTTON)
        else:
            logger.info("Primary button not found — using fallback submit selector")
            self.click(self.LOGIN_BUTTON_FALLBACK)
        return self

    def get_error_message(self) -> str:
        """Return inline error text, empty string if none."""
        if self.is_visible(self.ERROR_MSG, timeout=3):
            return self.get_text(self.ERROR_MSG)
        return ""
