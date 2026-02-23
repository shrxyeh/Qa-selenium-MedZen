"""
DashboardPage — post-login landing page (all roles).

Each role sees a slightly different dashboard:
- Client:     + New Ticket button | tab: "All tickets" only | no Export
- Employee:   Export button | tabs: All / On going / Closed / Assigned Tickets | no New Ticket
- Freelancer: tabs: All / On going / Closed | no New Ticket | no Export
- Admin:      + New Ticket | Export | tabs: All / On going / Closed | "Admin" label in header

This page object reads the dashboard state — assertions live in test files.
"""

import logging
from typing import List

from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class DashboardPage(BasePage):
    # ── Known post-login URLs (confirmed from live app) ───────────────────────
    # Non-admin roles: /dashboard
    # Admin role:      /admin-dashboard
    DASHBOARD_URL_FRAGMENT = "dashboard"   # present in both

    # ── Locators ──────────────────────────────────────────────────────────────

    # Header motto (visible for ALL roles after login)
    # NOTE: text has a \n in the DOM ("Let's make today\nproductive!")
    # Use contains(., ...) — matches descendant text nodes, handles multiline
    HEADER_MOTTO = (
        By.XPATH,
        "//*[contains(., \"Let's make today\") and not(self::html) and not(self::body)]",
    )

    # Role-specific header elements
    # "Admin" appears as a label above the motto in admin's header
    ADMIN_LABEL = (
        By.XPATH,
        "//*[normalize-space()='Admin' and not(self::button)]",
    )

    # Create-ticket FAB — bottom-right blue "+" floating action button (client & admin).
    # The UI uses a fixed-position circular FAB with a "+" icon rather than a labelled button.
    # Locator matches: Tailwind `fixed` FAB | legacy "New Ticket" text button (fallback).
    NEW_TICKET_BUTTON = (
        By.XPATH,
        "//button[contains(@class,'fixed') or contains(normalize-space(),'New Ticket')]",
    )

    # Export button (employee & admin only).
    # Broadened to match button, anchor, or span — and uses contains() so "Export CSV"
    # or similar labels also match.
    EXPORT_BUTTON = (
        By.XPATH,
        "//*[(self::button or self::a or self::span or @role='button') and "
        "contains(normalize-space(),'Export')]",
    )

    # Tab items — identified by known tab label texts (confirmed from live app)
    # These are the texts visible in the tab bar across all roles
    TAB_ITEMS = (
        By.XPATH,
        "//*[normalize-space()='On going' or normalize-space()='Closed'"
        " or normalize-space()='Assigned Tickets' or normalize-space()='All'"
        " or normalize-space()='All tickets']",
    )

    # Ticket cards in the list
    TICKET_CARDS = (
        By.XPATH,
        "//*[contains(@class,'ticket') or contains(@class,'card')]",
    )

    # Search input in header
    SEARCH_INPUT = (
        By.CSS_SELECTOR,
        "input[placeholder*='Search'], input[placeholder*='search']",
    )

    # ── Actions & Reads ───────────────────────────────────────────────────────

    def wait_for_dashboard(self, timeout: int = 30) -> "DashboardPage":
        """
        Wait until the dashboard is fully loaded.

        Strategy:
        1. Wait for URL to leave all login pages
        2. Wait for spinner to disappear
        3. Wait for tab buttons to appear in DOM (present for all roles)
        4. For admin-dashboard: also wait for New Ticket button to be visible
        """
        from selenium.webdriver.support.ui import WebDriverWait
        logger.info("Waiting for dashboard to load ...")

        _LOGIN_PATHS = ("/email-input", "/password-input", "/admin-password")
        WebDriverWait(self.driver, timeout).until(
            lambda d: not any(p in d.current_url for p in _LOGIN_PATHS),
            message=f"Dashboard URL not reached within {timeout}s. Current: {self.driver.current_url}",
        )
        self.wait_for_spinner_gone(timeout=10)

        # Wait for tab bar — present on every dashboard for every role.
        # Uses wait_for_presence (not visibility) to avoid the hidden-duplicate issue.
        try:
            self.wait_for_presence(self.TAB_ITEMS, timeout=20)
        except Exception:
            logger.warning("Dashboard tab items not found within 20s — URL check passed, continuing.")

        # Admin dashboard renders extra components; wait until New Ticket button
        # is visible before returning so callers can assert on it immediately.
        # Uses is_any_visible() to handle the hidden-DOM-duplicate pattern.
        if "admin-dashboard" in self.driver.current_url:
            try:
                WebDriverWait(self.driver, 25).until(
                    lambda d: any(
                        e.is_displayed()
                        for e in d.find_elements(*self.NEW_TICKET_BUTTON)
                    )
                )
            except Exception:
                logger.warning("Admin New Ticket button not visible within 25s — continuing.")

        logger.info("Dashboard loaded. URL: %s", self.get_current_url())
        return self

    def get_header_motto(self) -> str:
        return self.get_text(self.HEADER_MOTTO)

    def has_new_ticket_button(self) -> bool:
        return self.is_any_visible(self.NEW_TICKET_BUTTON, timeout=20)

    def has_export_button(self) -> bool:
        return self.is_any_visible(self.EXPORT_BUTTON, timeout=20)

    def get_visible_tabs(self) -> List[str]:
        """Return list of visible tab label strings.

        NOTE: The DOM may contain hidden duplicates of tab elements.
        EC.visibility_of_all_elements_located fails when any match is hidden,
        so we use presence_of_element_located (at least one exists) then filter
        the full set by is_displayed().
        """
        self.wait_for_spinner_gone()
        try:
            # Wait until at least one tab element is present in DOM
            self.wait_for_presence(self.TAB_ITEMS, timeout=10)
            # Find all matches (includes hidden duplicates) and keep only visible ones
            all_tabs = self.driver.find_elements(*self.TAB_ITEMS)
            return [t.text.strip() for t in all_tabs if t.is_displayed() and t.text.strip()]
        except Exception:
            return []

    def get_role_label(self) -> str:
        """
        Return the role label from the header.
        Returns 'Admin' for admin users, empty string for others.
        """
        if self.is_visible(self.ADMIN_LABEL, timeout=3):
            return self.get_text(self.ADMIN_LABEL)
        return ""

    def click_new_ticket(self) -> "DashboardPage":
        logger.info("Clicking + New Ticket")
        self.click_first_visible(self.NEW_TICKET_BUTTON, timeout=25)
        return self

    def click_tab(self, tab_name: str) -> "DashboardPage":
        """Click a tab by its visible text.

        Uses click_first_visible() to handle hidden DOM duplicates — React
        renders a hidden copy of tab buttons that would cause wait_for_clickable()
        to time out if the hidden node appears first in the DOM.
        """
        logger.info("Clicking tab: %s", tab_name)
        locator = (By.XPATH, f"//button[normalize-space()='{tab_name}']")
        self.click_first_visible(locator)
        return self

    def get_ticket_count(self) -> int:
        """Return number of visible ticket cards."""
        try:
            cards = self.find_all(self.TICKET_CARDS, timeout=5)
            return len(cards)
        except Exception:
            return 0
