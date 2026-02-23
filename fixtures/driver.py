"""
browser fixture — creates and tears down a WebDriver instance.

- Reads BROWSER and HEADLESS from .env
- Uses Selenium Manager (no manual ChromeDriver needed)
- Sets implicit_wait to 0 (all waits are explicit)
- scope=function: each test gets a fresh browser
"""

import logging
import os

import pytest
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

load_dotenv()
logger = logging.getLogger(__name__)


@pytest.fixture(scope="function")
def browser():
    browser_name = os.getenv("BROWSER", "chrome").lower()
    headless = os.getenv("HEADLESS", "false").lower() == "true"

    logger.info("Starting %s browser (headless=%s)", browser_name, headless)

    if browser_name == "chrome":
        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--log-level=3")
        options.add_experimental_option("excludeSwitches", ["enable-logging"])
        options.add_experimental_option(
            "prefs", {"profile.default_content_setting_values.notifications": 2}
        )
        driver = webdriver.Chrome(options=options)

    elif browser_name == "firefox":
        options = FirefoxOptions()
        if headless:
            options.add_argument("--headless")
        driver = webdriver.Firefox(options=options)

    else:
        raise ValueError(f"Unsupported BROWSER value: '{browser_name}'. Use 'chrome' or 'firefox'.")

    driver.implicitly_wait(0)  # Explicit waits only — never implicit
    driver.set_page_load_timeout(30)
    driver.maximize_window()

    logger.info("Browser started. Session ID: %s", driver.session_id)
    yield driver

    logger.info("Tearing down browser session.")
    driver.quit()
