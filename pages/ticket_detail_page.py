"""
TicketDetailPage — ticket detail view (split panel or full page).

Observed from screenshots:
- Left panel: ticket list
- Right panel: ticket detail with title, "Works to do" section, Client/Internal tab toggle,
  message thread, message input bar

⚠️  Locators are TENTATIVE. Confirm via locator_discovery.py or HTML inspection.
"""

import logging
from typing import List

from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class TicketDetailPage(BasePage):
    # ── Locators ──────────────────────────────────────────────────────────────

    # Back button / breadcrumb
    BACK_BUTTON = (By.XPATH, "//button[contains(@aria-label,'back') or contains(@class,'back')]")

    # Ticket title in the detail panel (confirmed from live DOM 2026-02-23).
    # Detail panel appears as a right-side panel; URL stays /dashboard.
    # Title is: <h1 class='text-lg font-bold text-gray-900 truncate'>
    # Distinguished from header h1 ('text-xl font-semibold') by 'truncate' class.
    TICKET_TITLE = (By.CSS_SELECTOR, "h1[class*='truncate']")
    TICKET_TITLE_FALLBACK = (By.XPATH, "//h1[contains(@class,'font-bold') and contains(@class,'text-lg')]")

    # Status badge
    STATUS_BADGE = (
        By.XPATH,
        "//*[contains(@class,'status') or contains(@class,'badge') or contains(@class,'tag')]",
    )

    # "Works to do" section
    WORKS_TO_DO_SECTION = (By.XPATH, "//*[contains(text(),'Works to do')]")
    EDIT_BUTTON = (By.XPATH, "//button[contains(normalize-space(),'Edit')]")

    # Message tabs (Client / Internal)
    CLIENT_TAB = (By.XPATH, "//*[@role='tab' or contains(@class,'tab')][normalize-space()='Client']")
    INTERNAL_TAB = (By.XPATH, "//*[@role='tab' or contains(@class,'tab')][normalize-space()='Internal']")

    # Message thread
    MESSAGES = (By.CSS_SELECTOR, "[class*='message'], [class*='chat']")

    # Message input
    MESSAGE_INPUT = (
        By.CSS_SELECTOR,
        "input[placeholder*='message' i], textarea[placeholder*='message' i], [contenteditable='true']",
    )
    SEND_BUTTON = (
        By.XPATH,
        "//button[@type='submit' or contains(@aria-label,'send') or contains(@class,'send')]",
    )

    # Empty conversation state
    NO_MESSAGES = (By.XPATH, "//*[contains(text(),'No messages') or contains(text(),'Start the conversation')]")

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
        logger.info("Sending message: %s", text[:40])
        self.type_text(self.MESSAGE_INPUT, text)
        self.click(self.SEND_BUTTON)
        return self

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
