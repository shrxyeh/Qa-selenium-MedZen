"""
TicketDetailPage — ticket detail view (split panel).

Opens on the right side of /dashboard when a ticket card is clicked.
URL remains /dashboard throughout; no navigation occurs.

Role visibility:
- Client/Internal message tabs: employee and admin only
- Status change controls: employee and admin only
"""

import logging
from typing import List

from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class TicketDetailPage(BasePage):
    # ── Locators ──────────────────────────────────────────────────────────────

    BACK_BUTTON = (
        By.XPATH,
        "//button[contains(@aria-label,'back') or contains(@aria-label,'Back')"
        " or contains(@aria-label,'close') or contains(@aria-label,'Close')]",
    )

    # Panel title: <h1 class='text-lg font-bold text-gray-900 truncate'>
    # The 'truncate' class distinguishes it from the header h1 ('text-xl font-semibold').
    TICKET_TITLE = (By.CSS_SELECTOR, "h1[class*='truncate']")
    TICKET_TITLE_FALLBACK = (By.XPATH, "//h1[contains(@class,'font-bold') and contains(@class,'text-lg')]")

    STATUS_BADGE = (
        By.XPATH,
        "//*[contains(@class,'status') or contains(@class,'badge') or contains(@class,'tag')]",
    )

    # Status change trigger — employee/admin only
    STATUS_CHANGE_TRIGGER = (
        By.XPATH,
        "//button[contains(@class,'status') or contains(@aria-label,'status')]"
        " | //*[contains(normalize-space(),'Change Status') or contains(normalize-space(),'Update Status')]",
    )

    WORKS_TO_DO_SECTION = (By.XPATH, "//*[contains(.,'Works to do')]")
    EDIT_BUTTON = (By.XPATH, "//button[contains(normalize-space(),'Edit')]")

    # Message tabs — visible for employee/admin; not shown for client
    CLIENT_TAB = (By.XPATH, "//*[@role='tab' or contains(@class,'tab')][normalize-space()='Client']")
    INTERNAL_TAB = (By.XPATH, "//*[@role='tab' or contains(@class,'tab')][normalize-space()='Internal']")

    MESSAGES = (By.CSS_SELECTOR, "[class*='message'], [class*='chat']")

    # <input placeholder='Message...' type='text'>
    MESSAGE_INPUT = (By.CSS_SELECTOR, "input[placeholder='Message...']")

    SEND_BUTTON = (
        By.XPATH,
        "//button[@type='submit' or contains(@aria-label,'send') or contains(@aria-label,'Send')]",
    )

    NO_MESSAGES = (By.XPATH, "//*[contains(.,'No messages') or contains(.,'Start the conversation')]")

    # ── Actions & Reads ───────────────────────────────────────────────────────

    def get_ticket_title(self) -> str:
        if self.is_visible(self.TICKET_TITLE, timeout=10):
            return self.get_text(self.TICKET_TITLE)
        return self.get_text(self.TICKET_TITLE_FALLBACK)

    def get_status(self) -> str:
        """Return the ticket status badge text."""
        if self.is_visible(self.STATUS_BADGE, timeout=5):
            return self.get_text(self.STATUS_BADGE)
        return ""

    def click_client_tab(self) -> "TicketDetailPage":
        self.click(self.CLIENT_TAB)
        return self

    def click_internal_tab(self) -> "TicketDetailPage":
        self.click(self.INTERNAL_TAB)
        return self

    def send_message(self, text: str) -> "TicketDetailPage":
        """Type a message and submit it.

        Presses Enter after typing (primary pattern for chat-style inputs).
        Falls back to clicking the Send button if Enter doesn't work.
        """
        from selenium.webdriver.common.keys import Keys
        logger.info("Sending message: %s", text[:40])
        self.type_text(self.MESSAGE_INPUT, text)
        # Press Enter — most common submit mechanism for chat-style inputs
        for el in self.driver.find_elements(*self.MESSAGE_INPUT):
            if el.is_displayed():
                el.send_keys(Keys.RETURN)
                return self
        # Fallback: click explicit Send button
        if self.is_visible(self.SEND_BUTTON, timeout=3):
            self.click(self.SEND_BUTTON)
        return self

    def change_status(self, new_status: str) -> bool:
        """Attempt to change ticket status. Returns True on success, False if UI not found.

        Requires employee/admin role. The STATUS_CHANGE_TRIGGER locator is tentative
        until the employee detail DOM is confirmed via debug_ticket_detail.py as employee.
        """
        if not self.is_visible(self.STATUS_CHANGE_TRIGGER, timeout=5):
            return False
        self.click(self.STATUS_CHANGE_TRIGGER)
        option_locator = (
            By.XPATH,
            f"//*[normalize-space()='{new_status}']"
            f"[contains(@role,'option') or self::li or self::button]",
        )
        if self.is_visible(option_locator, timeout=3):
            self.click(option_locator)
            return True
        return False

    def get_messages(self) -> List[str]:
        try:
            msgs = self.find_all(self.MESSAGES, timeout=5)
            return [m.text.strip() for m in msgs if m.text.strip()]
        except Exception:
            return []

    def is_no_messages_state(self) -> bool:
        return self.is_visible(self.NO_MESSAGES)

    def click_edit(self) -> "TicketDetailPage":
        self.click(self.EDIT_BUTTON)
        return self

    def click_back(self) -> "TicketDetailPage":
        self.click(self.BACK_BUTTON)
        return self
