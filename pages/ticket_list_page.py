"""
TicketListPage — the ticket queue/list view.

Available to all roles; content varies by role.
Employee has 'Assigned Tickets' tab; client has 'All tickets' only; etc.

All locators confirmed from live DOM (2026-02-23).
"""

import logging
import time
from typing import List, Optional

from selenium.webdriver.common.by import By
from selenium.webdriver import ActionChains
from selenium.common.exceptions import TimeoutException

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class TicketListPage(BasePage):
    # ── Locators ──────────────────────────────────────────────────────────────

    # Filter tabs — plain <button> elements (class: 'px-4 py-1.5 rounded-full ...').
    # No role='tab', no class 'tab'. Confirmed from live DOM inspection.
    TAB_BY_TEXT = (
        By.XPATH,
        "//button[normalize-space()='All' or normalize-space()='On going'"
        " or normalize-space()='Closed' or normalize-space()='Assigned Tickets'"
        " or normalize-space()='All tickets']",
    )

    # Ticket cards — confirmed from live DOM (2026-02-23).
    # Each card is a div with classes 'rounded-2xl' and 'space-y-2.5'.
    # No 'ticket' or 'card' class present.
    TICKET_CARD = (
        By.XPATH,
        "//*[contains(@class,'rounded-2xl') and contains(@class,'space-y-2')]",
    )

    # Ticket title — confirmed from live DOM (2026-02-23).
    # h3 with class 'line-clamp-1' inside each card.
    TICKET_TITLE_H3 = (By.XPATH, "//h3[contains(@class,'line-clamp')]")

    # Empty state
    EMPTY_STATE = (
        By.XPATH,
        "//*[contains(.,'No tickets') or contains(.,'no tickets')]",
    )

    # Export button
    EXPORT_BUTTON = (By.XPATH, "//button[normalize-space()='Export']")

    # Three-dot menu trigger on ticket cards.
    # Confirmed class from live DOM: "p-1 rounded-full hover:bg-gray-200 transition-colors relative z-20"
    # Admin-only feature: only admin dashboard renders this button on cards.
    THREE_DOT_BUTTON = (
        By.XPATH,
        "//button[contains(@class,'p-1') and contains(@class,'rounded-full')"
        " and contains(@class,'hover:bg-gray-200')]",
    )

    # Delete option in the open dropdown (text='Delete', red colour — admin only)
    MENU_DELETE = (
        By.XPATH,
        "//button[normalize-space()='Delete' and contains(@class,'text-red-600')]",
    )

    # Confirmation buttons shown after clicking Delete (no role='dialog' in DOM)
    CONFIRM_YES = (By.XPATH, "//button[normalize-space()='Yes']")
    CONFIRM_NO  = (By.XPATH, "//button[normalize-space()='No']")

    # ── Actions & Reads ───────────────────────────────────────────────────────

    def get_active_tab_text(self) -> str:
        """Return the text of the currently active/selected tab."""
        active = (
            By.XPATH,
            "//*[@role='tab'][@aria-selected='true' or contains(@class,'active') or contains(@class,'selected')]",
        )
        if self.is_visible(active, timeout=5):
            return self.get_text(active)
        return ""

    def get_all_tab_texts(self) -> List[str]:
        """Return list of all visible tab labels."""
        try:
            self.wait_for_presence(self.TAB_BY_TEXT, timeout=5)
            all_tabs = self.driver.find_elements(*self.TAB_BY_TEXT)
            return [t.text.strip() for t in all_tabs if t.is_displayed() and t.text.strip()]
        except Exception:
            return []

    def click_tab(self, tab_name: str) -> "TicketListPage":
        """Click a tab by its visible text.

        Uses click_first_visible() to handle hidden DOM duplicates — React
        renders a hidden copy of tab buttons that causes wait_for_clickable()
        to time out when the hidden node appears first in the DOM.
        """
        logger.info("Clicking tab: %s", tab_name)
        locator = (By.XPATH, f"//button[normalize-space()='{tab_name}']")
        self.click_first_visible(locator)
        self.wait_for_spinner_gone()
        return self

    def get_ticket_cards(self) -> List:
        """Return all visible ticket card elements."""
        try:
            self.wait_for_presence(self.TICKET_CARD, timeout=5)
            all_cards = self.driver.find_elements(*self.TICKET_CARD)
            return [c for c in all_cards if c.is_displayed()]
        except Exception:
            return []

    def get_ticket_titles(self) -> List[str]:
        """Return list of all visible ticket title strings.

        Confirmed structure (2026-02-23):
          <h3 class='text-base font-semibold ... line-clamp-1'> ticket name </h3>
        Querying h3[line-clamp] directly is more reliable than searching within cards.
        """
        try:
            self.wait_for_presence(self.TICKET_TITLE_H3, timeout=10)
            all_h3 = self.driver.find_elements(*self.TICKET_TITLE_H3)
            return [h.text.strip() for h in all_h3 if h.is_displayed() and h.text.strip()]
        except Exception:
            return []

    def wait_for_ticket_in_list(self, title: str, timeout: int = 30) -> bool:
        """Wait until a ticket with the given title appears visible in the list.

        Uses get_all_visible_titles() polling loop — more reliable than XPath
        contains(.) because it matches against Selenium's rendered innerText,
        which avoids false-negatives caused by React DOM duplicates or
        whitespace differences in XPath string-value evaluation.
        """
        deadline = time.time() + timeout
        while time.time() < deadline:
            if any(title in t for t in self.get_ticket_titles()):
                return True
            time.sleep(0.5)
        # Final check after deadline
        return any(title in t for t in self.get_ticket_titles())

    def find_ticket_by_title(self, title: str) -> Optional[object]:
        """Return the first h3 whose text contains the given title."""
        locator = (By.XPATH, f"//h3[contains(.,'{title}')]")
        if self.is_visible(locator, timeout=5):
            return self.find(locator)
        return None

    def click_ticket_by_title(self, title: str) -> "TicketListPage":
        """Click on a ticket card to open its detail panel.

        Clicks the card container div (which has cursor-pointer), not just
        the h3 title (h3 alone is not considered 'clickable' by EC).
        If the ticket is not visible on the current tab, switches to 'All' first.
        """
        logger.info("Clicking ticket: %s", title)
        # Target the clickable card div that contains the h3 title
        locator = (
            By.XPATH,
            f"//*[contains(@class,'rounded-2xl') and contains(@class,'cursor-p')]"
            f"[.//h3[contains(.,'{title}')]]",
        )
        if not self.is_visible(locator, timeout=3):
            logger.info("Ticket not visible on current tab — switching to 'All'")
            self.click_tab("All")
        self.click(locator)
        return self

    def is_empty_state_visible(self) -> bool:
        return self.is_visible(self.EMPTY_STATE)

    def has_export_button(self) -> bool:
        return self.is_visible(self.EXPORT_BUTTON)

    # ── Delete flow (admin-only) ───────────────────────────────────────────────

    def has_three_dot_menu_button(self) -> bool:
        """Return True if the three-dot (⋮) menu button is visible on any card."""
        return self.is_visible(self.THREE_DOT_BUTTON, timeout=3)

    def open_three_dot_menu_on_card(self, title: str) -> "TicketListPage":
        """Click the three-dot (⋮) button on the card that contains the given title.

        The button uses Tailwind hover:bg-gray-200 — it is always in the DOM but
        may only become truly interactive after a hover event. In headless CI,
        wait_for_clickable() reliably times out. Strategy:
          1. Hover over the card via ActionChains to trigger hover state.
          2. Use JS click to bypass pointer-events/opacity restrictions.
        """
        logger.info("Opening three-dot menu on card: %s", title)
        card_locator = (
            By.XPATH,
            f"//*[contains(@class,'rounded-2xl')][.//h3[contains(.,'{title}')]]",
        )
        button_locator = (
            By.XPATH,
            f"//*[contains(@class,'rounded-2xl')][.//h3[contains(.,'{title}')]]"
            f"//button[contains(@class,'p-1') and contains(@class,'rounded-full')]",
        )
        # Hover over the card to trigger any hover-dependent visibility
        self.wait_for_presence(card_locator, timeout=10)
        cards = self.driver.find_elements(*card_locator)
        if cards:
            ActionChains(self.driver).move_to_element(cards[0]).perform()

        # JS click bypasses pointer-events:none / opacity restrictions on hover-only buttons
        self.wait_for_presence(button_locator, timeout=5)
        for btn in self.driver.find_elements(*button_locator):
            self.driver.execute_script("arguments[0].scrollIntoView(true);", btn)
            self.driver.execute_script("arguments[0].click();", btn)
            logger.debug("Three-dot menu opened via JS click")
            return self

        raise TimeoutException(
            f"Three-dot button not found in DOM for ticket '{title}'"
        )

    def open_three_dot_menu_on_first_card(self) -> "TicketListPage":
        """Click the three-dot button on the first visible ticket card."""
        logger.info("Opening three-dot menu on first visible card")
        self.click(self.THREE_DOT_BUTTON)
        return self

    def is_delete_option_visible(self) -> bool:
        """Return True if the Delete option is visible in the open dropdown."""
        return self.is_visible(self.MENU_DELETE, timeout=2)

    def confirm_delete(self) -> "TicketListPage":
        """Click 'Yes' in the delete confirmation prompt."""
        logger.info("Confirming delete (clicking Yes)")
        self.wait_for_visible(self.CONFIRM_YES, timeout=5)
        self.click(self.CONFIRM_YES)
        self.wait_for_spinner_gone()
        return self

    def delete_ticket_by_title(self, title: str) -> "TicketListPage":
        """Full delete flow: ensure ticket visible → open ⋮ menu → Delete → Yes.

        Switches to 'All' tab first if the ticket is not on the current tab.
        Waits for the card to disappear from the DOM before returning.
        """
        logger.info("Deleting ticket: %s", title)
        card_locator = (
            By.XPATH,
            f"//*[contains(@class,'rounded-2xl') and contains(@class,'cursor-p')]"
            f"[.//h3[contains(.,'{title}')]]",
        )
        if not self.is_visible(card_locator, timeout=3):
            logger.info("Ticket not on current tab — switching to 'All'")
            self.click_tab("All")
        self.open_three_dot_menu_on_card(title)
        self.wait_for_visible(self.MENU_DELETE, timeout=5)
        self.click(self.MENU_DELETE)
        self.confirm_delete()
        # Wait for the card to actually disappear before returning
        title_locator = (By.XPATH, f"//h3[contains(@class,'line-clamp') and contains(.,'{title}')]")
        self.wait_for_gone(title_locator, timeout=10)
        logger.info("Ticket deleted and confirmed gone: %s", title)
        return self
