"""
Shared cleanup utility for E2E test modules.

admin_delete_tickets() logs in as admin and deletes test tickets by title.
Used in module-scoped cleanup fixtures that run after E2E tests to keep
the portal clean.
"""

import logging
import os

from selenium import webdriver
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


def admin_delete_tickets(ticket_titles: list) -> None:
    """Open a fresh browser as admin and delete the given test tickets by title."""
    from fixtures.auth import _do_login
    from pages.ticket_list_page import TicketListPage

    if not ticket_titles:
        return

    admin_email = os.getenv("ADMIN_EMAIL", "")
    admin_password = os.getenv("ADMIN_PASSWORD", "")
    if not admin_email or not admin_password:
        logger.warning("Admin credentials missing — skipping E2E ticket cleanup.")
        return

    options = webdriver.ChromeOptions()
    if os.getenv("HEADLESS", "false").lower() == "true":
        options.add_argument("--headless=new")

    driver = webdriver.Chrome(options=options)
    try:
        _do_login(driver, admin_email, admin_password)
        ticket_list = TicketListPage(driver)
        ticket_list.click_tab("All")
        existing = ticket_list.get_ticket_titles()
        for title in ticket_titles:
            if any(title in t for t in existing):
                try:
                    ticket_list.delete_ticket_by_title(title)
                    logger.info("Cleanup: deleted ticket '%s'", title)
                    existing = ticket_list.get_ticket_titles()
                except Exception as exc:
                    logger.warning("Cleanup: failed to delete '%s': %s", title, exc)
            else:
                logger.info(
                    "Cleanup: ticket '%s' not found (already gone or not created)", title
                )
    finally:
        driver.quit()
