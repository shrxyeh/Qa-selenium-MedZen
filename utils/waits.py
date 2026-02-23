"""
Wait helpers — thin wrappers around WebDriverWait + ExpectedConditions.
Import these into page objects or use directly in fixtures.
"""

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


def wait_until_visible(driver, locator, timeout: int = 15):
    """Wait until element is visible; returns the element."""
    return WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located(locator)
    )


def wait_until_clickable(driver, locator, timeout: int = 15):
    """Wait until element is clickable; returns the element."""
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable(locator)
    )


def wait_until_text_present(driver, locator, text: str, timeout: int = 15) -> bool:
    """Wait until element contains specified text."""
    return WebDriverWait(driver, timeout).until(
        EC.text_to_be_present_in_element(locator, text)
    )


def wait_until_url_contains(driver, partial: str, timeout: int = 15) -> bool:
    """Wait until the current URL contains the given string."""
    return WebDriverWait(driver, timeout).until(
        EC.url_contains(partial)
    )


def wait_until_gone(driver, locator, timeout: int = 15) -> bool:
    """Wait until element is no longer visible (e.g. spinner)."""
    return WebDriverWait(driver, timeout).until(
        EC.invisibility_of_element_located(locator)
    )


def wait_for_all_visible(driver, locator, timeout: int = 15):
    """Wait until all matching elements are visible; returns list."""
    return WebDriverWait(driver, timeout).until(
        EC.visibility_of_all_elements_located(locator)
    )


def wait_for_presence(driver, locator, timeout: int = 15):
    """Wait until element is present in DOM (may not be visible)."""
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located(locator)
    )


def is_element_visible(driver, locator, timeout: int = 3) -> bool:
    """Non-raising check: returns True if element is visible within timeout."""
    try:
        WebDriverWait(driver, timeout).until(
            EC.visibility_of_element_located(locator)
        )
        return True
    except TimeoutException:
        return False
