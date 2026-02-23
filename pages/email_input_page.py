"""
EmailInputPage — /email-input

Step 1 of the two-step login flow.
Accepts an email address and clicks the 'Get OTP' button,
which for existing accounts navigates to the password page.
"""

import logging

from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class EmailInputPage(BasePage):
    # ── Locators ──────────────────────────────────────────────────────────────
    # NOTE: Confirm these after running: python utils/locator_discovery.py
    EMAIL_INPUT = (By.CSS_SELECTOR, "input[placeholder='Enter your email address']")
    GET_OTP_BUTTON = (By.XPATH, "//button[normalize-space()='Get OTP']")

    # Fallback selectors (tried if primary fails)
    EMAIL_INPUT_FALLBACK = (By.CSS_SELECTOR, "input[type='email']")
    GET_OTP_FALLBACK = (By.CSS_SELECTOR, "button[type='submit']")

    # ── Actions ───────────────────────────────────────────────────────────────

    def is_loaded(self) -> bool:
        """Return True if the email input field is visible."""
        return self.is_visible(self.EMAIL_INPUT) or self.is_visible(self.EMAIL_INPUT_FALLBACK)

    def enter_email(self, email: str) -> "EmailInputPage":
        logger.info("Entering email: %s", email)
        # Try primary locator, fall back to type='email'
        if self.is_visible(self.EMAIL_INPUT, timeout=5):
            self.type_text(self.EMAIL_INPUT, email)
        else:
            self.type_text(self.EMAIL_INPUT_FALLBACK, email)
        return self

    def click_get_otp(self) -> "EmailInputPage":
        logger.info("Clicking 'Get OTP' button")
        if self.is_visible(self.GET_OTP_BUTTON, timeout=5):
            self.click(self.GET_OTP_BUTTON)
        else:
            self.click(self.GET_OTP_FALLBACK)
        return self

    def get_error_message(self) -> str:
        """
        Return any inline error/validation message.
        Selector TBD — update after locator_discovery.py run.
        """
        error_locator = (By.CSS_SELECTOR, "[class*='error'], [class*='Error']")
        if self.is_visible(error_locator, timeout=3):
            return self.get_text(error_locator)
        return ""
