"""
BasePage — foundation for all Page Objects.

Rules:
- NO assertions here (assertions belong in test files)
- All element access goes through wait-guarded methods
- Every interaction uses WebDriverWait + ExpectedConditions
- Zero time.sleep() calls
"""

import logging
from typing import List, Optional

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

logger = logging.getLogger(__name__)


class BasePage:
    # Common spinner/loader — override in subclass if app uses a different selector
    SPINNER = (By.CSS_SELECTOR, "[class*='spinner'], [class*='loading'], [class*='loader']")

    def __init__(self, driver: WebDriver, timeout: int = 15):
        self.driver = driver
        self.timeout = timeout

    # ── Navigation ────────────────────────────────────────────────────────────

    def open(self, url: str) -> "BasePage":
        logger.info("Navigating to: %s", url)
        self.driver.get(url)
        return self

    def get_title(self) -> str:
        return self.driver.title

    def get_current_url(self) -> str:
        return self.driver.current_url

    # ── Wait primitives ───────────────────────────────────────────────────────

    def wait_for_visible(self, locator: tuple, timeout: Optional[int] = None) -> WebElement:
        t = timeout or self.timeout
        return WebDriverWait(self.driver, t).until(
            EC.visibility_of_element_located(locator),
            message=f"Element not visible within {t}s: {locator}",
        )

    def wait_for_clickable(self, locator: tuple, timeout: Optional[int] = None) -> WebElement:
        t = timeout or self.timeout
        return WebDriverWait(self.driver, t).until(
            EC.element_to_be_clickable(locator),
            message=f"Element not clickable within {t}s: {locator}",
        )

    def wait_for_url_contains(self, partial: str, timeout: Optional[int] = None) -> bool:
        t = timeout or self.timeout
        return WebDriverWait(self.driver, t).until(
            EC.url_contains(partial),
            message=f"URL did not contain '{partial}' within {t}s",
        )

    def wait_for_text_in_element(
        self, locator: tuple, text: str, timeout: Optional[int] = None
    ) -> bool:
        t = timeout or self.timeout
        return WebDriverWait(self.driver, t).until(
            EC.text_to_be_present_in_element(locator, text),
            message=f"Text '{text}' not found in {locator} within {t}s",
        )

    def wait_for_gone(self, locator: tuple, timeout: Optional[int] = None) -> bool:
        t = timeout or self.timeout
        return WebDriverWait(self.driver, t).until(
            EC.invisibility_of_element_located(locator),
            message=f"Element still visible after {t}s: {locator}",
        )

    def wait_for_all_visible(
        self, locator: tuple, timeout: Optional[int] = None
    ) -> List[WebElement]:
        t = timeout or self.timeout
        return WebDriverWait(self.driver, t).until(
            EC.visibility_of_all_elements_located(locator),
            message=f"Not all elements visible within {t}s: {locator}",
        )

    def wait_for_presence(self, locator: tuple, timeout: Optional[int] = None) -> WebElement:
        t = timeout or self.timeout
        return WebDriverWait(self.driver, t).until(
            EC.presence_of_element_located(locator),
            message=f"Element not present in DOM within {t}s: {locator}",
        )

    def wait_for_spinner_gone(self, timeout: int = 10) -> None:
        """Wait for any loading spinner to disappear."""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.invisibility_of_element_located(self.SPINNER)
            )
        except TimeoutException:
            logger.warning("Spinner still visible after %ss — continuing.", timeout)

    # ── Element actions ───────────────────────────────────────────────────────

    def find(self, locator: tuple, timeout: Optional[int] = None) -> WebElement:
        """Find element after waiting for it to be visible."""
        return self.wait_for_visible(locator, timeout)

    def find_all(self, locator: tuple, timeout: Optional[int] = None) -> List[WebElement]:
        """Find all matching visible elements."""
        return self.wait_for_all_visible(locator, timeout)

    def click(self, locator: tuple, timeout: Optional[int] = None) -> "BasePage":
        """Wait for clickable, then click."""
        el = self.wait_for_clickable(locator, timeout)
        logger.debug("Clicking: %s", locator)
        el.click()
        return self

    def type_text(self, locator: tuple, text: str, timeout: Optional[int] = None) -> "BasePage":
        """Clear field then type text."""
        el = self.wait_for_visible(locator, timeout)
        el.clear()
        el.send_keys(text)
        return self

    def get_text(self, locator: tuple, timeout: Optional[int] = None) -> str:
        """Return trimmed text of element."""
        return self.find(locator, timeout).text.strip()

    def get_attribute(self, locator: tuple, attr: str, timeout: Optional[int] = None) -> str:
        return self.find(locator, timeout).get_attribute(attr) or ""

    # ── Visibility checks (non-raising) ──────────────────────────────────────

    def is_visible(self, locator: tuple, timeout: int = 3) -> bool:
        """Return True if element is visible within timeout, False otherwise."""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    def is_any_visible(self, locator: tuple, timeout: int = 3) -> bool:
        """Return True if ANY element matching locator is visible within timeout.

        Handles React's hidden-DOM-duplicate pattern where find_element() returns
        a hidden node first, causing is_visible() to falsely return False.
        Uses find_elements() + is_displayed() across all matches.
        """
        def _check(driver):
            try:
                return any(e.is_displayed() for e in driver.find_elements(*locator))
            except Exception:
                return False

        try:
            WebDriverWait(self.driver, timeout).until(_check)
            return True
        except TimeoutException:
            return False

    def click_first_visible(self, locator: tuple, timeout: Optional[int] = None) -> "BasePage":
        """Click the first visible element matching locator.

        Handles React's hidden-DOM-duplicate pattern where wait_for_clickable()
        finds the hidden first node and times out waiting for it to become
        clickable. Finds all matching elements and clicks the first displayed one.
        """
        t = timeout or self.timeout

        def _any_visible(driver):
            try:
                return any(e.is_displayed() for e in driver.find_elements(*locator))
            except Exception:
                return False

        WebDriverWait(self.driver, t).until(
            _any_visible,
            message=f"No visible element found for {locator} within {t}s",
        )
        for el in self.driver.find_elements(*locator):
            try:
                if el.is_displayed():
                    el.click()
                    logger.debug("Clicked first visible: %s", locator)
                    return self
            except Exception:
                continue
        raise TimeoutException(f"No visible element could be clicked for {locator}")

    def is_present(self, locator: tuple, timeout: int = 3) -> bool:
        """Return True if element is present in DOM (may not be visible)."""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    # ── Artifact helpers (called by fixtures on failure) ──────────────────────

    def take_screenshot(self) -> bytes:
        """Return raw PNG screenshot bytes."""
        return self.driver.get_screenshot_as_png()

    def get_page_source(self) -> str:
        """Return current page HTML source."""
        return self.driver.page_source

    def get_console_logs(self) -> str:
        """Return browser console logs as a formatted string."""
        try:
            logs = self.driver.get_log("browser")
            return "\n".join(
                f"[{entry['level']}] {entry['message']}" for entry in logs
            )
        except Exception as exc:
            return f"Console logs unavailable: {exc}"

    # ── Select helpers ────────────────────────────────────────────────────────

    def select_dropdown_by_text(self, locator: tuple, visible_text: str) -> "BasePage":
        """
        Select a <select> option by visible text.
        For custom React dropdowns use click_option_by_text instead.
        """
        from selenium.webdriver.support.ui import Select
        el = self.find(locator)
        Select(el).select_by_visible_text(visible_text)
        return self

    def click_option_by_text(self, option_text: str) -> "BasePage":
        """
        For custom (non-native) dropdowns: find and click an option by its visible text.
        Assumes options are rendered as li / div / span after the dropdown is opened.
        """
        option_locator = (
            By.XPATH,
            f"//*[contains(@role,'option') or self::li][normalize-space()='{option_text}']",
        )
        self.click(option_locator)
        return self
