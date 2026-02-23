"""
artifacts fixture — auto-attach debugging artifacts to Allure on test failure.

Attached on failure:
  1. Screenshot (PNG)
  2. Page source (HTML)
  3. Browser console logs (TXT)

This fixture is autouse=True so every test gets artifact capture without
needing to explicitly declare it.
"""

import logging

import allure
import pytest

logger = logging.getLogger(__name__)


@pytest.fixture(scope="function", autouse=True)
def attach_on_failure(request, browser):
    """Attach screenshot, page source, and console logs to Allure on test failure."""
    yield

    # Check if the test call phase failed
    call_report = getattr(request.node, "rep_call", None)
    if call_report is None or not call_report.failed:
        return

    logger.info("Test failed — attaching artifacts to Allure report.")

    # 1. Screenshot
    try:
        screenshot = browser.get_screenshot_as_png()
        allure.attach(
            screenshot,
            name="screenshot_on_failure",
            attachment_type=allure.attachment_type.PNG,
        )
    except Exception as exc:
        logger.warning("Could not capture screenshot: %s", exc)

    # 2. Page source
    try:
        allure.attach(
            browser.page_source,
            name="page_source_on_failure",
            attachment_type=allure.attachment_type.HTML,
        )
    except Exception as exc:
        logger.warning("Could not capture page source: %s", exc)

    # 3. Browser console logs
    try:
        logs = browser.get_log("browser")
        log_text = "\n".join(
            f"[{entry['level']}] {entry['message']}" for entry in logs
        )
        allure.attach(
            log_text,
            name="console_logs_on_failure",
            attachment_type=allure.attachment_type.TEXT,
        )
    except Exception as exc:
        logger.warning("Could not capture console logs: %s", exc)
