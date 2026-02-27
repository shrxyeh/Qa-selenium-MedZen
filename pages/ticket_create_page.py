"""
TicketCreatePage — the 3-step 'Create New Ticket' modal.

Available to: Client and Admin only.

Step 1 (confirmed from screenshot):
  - Project name* (required)
  - Description
  - Type of project* (dropdown, default 'General')
  - Attach files (optional)
  - 'Next' button

Step 2 (confirmed from screenshot 2026-02-23):
  - Title: "Add works in points"
  - One or more text inputs (placeholder "Eg. This project A includes everything...")
  - '+ Add one more point' button to add extra points
  - 'Next' button to proceed

Step 3 (confirmed from screenshot 2026-02-23):
  - Ticket number* (placeholder "MZI ****") — auto-generated, read-only
  - UID*           (placeholder "MED *****") — auto-generated, read-only
  - Priority*      (dropdown, default "P1 – Critical")
  - 'Create Ticket' button
"""

import logging
import os

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class TicketCreatePage(BasePage):
    # ── Locators — Ticket creation view container ─────────────────────────────
    # NOTE: Ticket creation is a FULL-PAGE VIEW (not a popup dialog).
    # After clicking "+New Ticket" the app navigates to a step wizard.
    # The outermost identifiable wrapper is a div with class 'max-w-4xl'.
    # We detect "modal is open" by waiting for the first step's project name input.
    MODAL = (By.XPATH, "//*[contains(@class,'max-w-4xl')]")
    MODAL_TITLE = (By.XPATH, "//*[contains(text(),'Create New Ticket') or contains(text(),'New Ticket')]")

    # Step indicators
    STEP_INDICATOR = (By.CSS_SELECTOR, "[class*='step'], [class*='Step']")

    # ── Step 1 locators ───────────────────────────────────────────────────────
    # Confirmed placeholder from live app: "Eg. Project A"
    PROJECT_NAME_INPUT = (By.CSS_SELECTOR, "input[placeholder='Eg. Project A']")
    DESCRIPTION_INPUT = (
        By.CSS_SELECTOR,
        "textarea[placeholder*='description' i], textarea[placeholder*='Description'], textarea",
    )

    # Type of project dropdown (custom React select)
    TYPE_DROPDOWN_TRIGGER = (
        By.XPATH,
        "//*[normalize-space()='General' or contains(@class,'select') or contains(@class,'dropdown')][1]",
    )

    # File input (hidden) — use send_keys with absolute path
    FILE_INPUT = (By.CSS_SELECTOR, "input[type='file']")

    # Navigation buttons
    NEXT_BUTTON = (By.XPATH, "//button[normalize-space()='Next']")
    BACK_BUTTON_MODAL = (By.XPATH, "//button[normalize-space()='Back' or normalize-space()='Previous']")
    # "Create Ticket" is the confirmed button text for client Step 3.
    # Admin wizard may use a different label — include common alternatives.
    SUBMIT_BUTTON = (
        By.XPATH,
        "//button[normalize-space()='Create Ticket'"
        " or normalize-space()='Submit'"
        " or normalize-space()='Create'"
        " or normalize-space()='Save'"
        " or normalize-space()='Confirm'"
        " or normalize-space()='Save Ticket']",
    )
    CLOSE_BUTTON = (
        By.XPATH,
        "//*[@role='dialog']//*[@aria-label='close' or @aria-label='Close' or contains(@class,'close')]",
    )

    # ── Step 2 locators (confirmed 2026-02-23) ────────────────────────────────
    # Placeholder confirmed from screenshot: "Eg. This project A includes everything..."
    # Use 'includes everything' to distinguish from Step 1's "Eg. Project A"
    WORK_POINT_INPUT = (
        By.XPATH,
        "//input["
        "contains(@placeholder,'includes everything')"
        " or contains(@placeholder,'This project A')"
        " or contains(@placeholder,'project A includes')"
        " or contains(@placeholder,'everything')"
        " or contains(@placeholder,'work') or contains(@placeholder,'point')"
        "]",
    )
    ADD_POINT_BUTTON = (
        By.XPATH,
        "//button[contains(normalize-space(),'Add one more point')]",
    )

    # ── Step 3 locators (confirmed 2026-02-23) ────────────────────────────────
    # Ticket number and UID are auto-generated (read-only) — no input needed
    TICKET_NUMBER_INPUT = (By.XPATH, "//input[contains(@placeholder,'MZI')]")
    UID_INPUT           = (By.XPATH, "//input[contains(@placeholder,'MED')]")

    # Priority dropdown — native <select> element (confirmed from step3.html 2026-02-23).
    # Options: P1 - Critical, P2 - High, P3 - Medium, P4 - Low, P5 - Very Low
    # Use select_dropdown_by_text() (not click_option_by_text) for native selects.
    PRIORITY_DROPDOWN = (
        By.XPATH,
        "//select[.//option[contains(.,'P1') or contains(.,'Critical')]][1]",
    )

    # Success / confirmation
    SUCCESS_TOAST = (
        By.XPATH,
        "//*[contains(@class,'toast') or contains(@class,'success') or contains(@role,'alert')]"
        "[contains(text(),'created') or contains(text(),'success') or contains(text(),'Created')]",
    )

    # ── Actions ───────────────────────────────────────────────────────────────

    def wait_for_modal(self) -> "TicketCreatePage":
        logger.info("Waiting for Create New Ticket page to load ...")
        # Primary signal: wait for Step 1 project name input to be visible.
        # More specific than the broad 'max-w-4xl' container (a Tailwind width class
        # shared by many elements) and confirms Step 1 is actually interactive.
        # Uses is_any_visible() to handle React's hidden-DOM-duplicate pattern.
        if not self.is_any_visible(self.PROJECT_NAME_INPUT, timeout=30):
            # Fallback: outer container — raises TimeoutException with a message if absent
            self.wait_for_visible(self.MODAL, timeout=10)
        return self

    def fill_step1(
        self,
        project_name: str,
        description: str = "",
        project_type: str = "General",
    ) -> "TicketCreatePage":
        logger.info("Filling Step 1: project='%s', type='%s'", project_name, project_type)

        # Dispatch native input/change events after send_keys to ensure React's
        # controlled input state is committed before clicking Next.
        el = self.wait_for_visible(self.PROJECT_NAME_INPUT)
        el.clear()
        el.send_keys(project_name)
        self.driver.execute_script(
            """
            var setter = Object.getOwnPropertyDescriptor(
                window.HTMLInputElement.prototype, 'value'
            ).set;
            setter.call(arguments[0], arguments[1]);
            arguments[0].dispatchEvent(new Event('input',  { bubbles: true }));
            arguments[0].dispatchEvent(new Event('change', { bubbles: true }));
            """,
            el, project_name,
        )

        # Click the description field to trigger blur on the project name input,
        # which activates the Next button in the React component.
        if self.is_visible(self.DESCRIPTION_INPUT, timeout=3):
            desc_els = self.driver.find_elements(*self.DESCRIPTION_INPUT)
            visible_desc = [e for e in desc_els if e.is_displayed()]
            if visible_desc:
                visible_desc[0].click()
        if description and self.is_visible(self.DESCRIPTION_INPUT, timeout=3):
            self.type_text(self.DESCRIPTION_INPUT, description)

        # Type of project — only change if not default
        if project_type and project_type != "General":
            if self.is_visible(self.TYPE_DROPDOWN_TRIGGER, timeout=3):
                self.click(self.TYPE_DROPDOWN_TRIGGER)
                self.click_option_by_text(project_type)

        return self

    def attach_file(self, file_path: str) -> "TicketCreatePage":
        """
        Attach a file to the ticket.
        Uses send_keys on the hidden file input — does NOT simulate drag-and-drop.
        """
        abs_path = os.path.abspath(file_path)
        logger.info("Attaching file: %s", abs_path)
        # Make the hidden input visible if needed via JS
        file_inputs = self.driver.find_elements(*self.FILE_INPUT)
        if file_inputs:
            self.driver.execute_script(
                "arguments[0].style.display = 'block'; arguments[0].style.visibility = 'visible';",
                file_inputs[0],
            )
            file_inputs[0].send_keys(abs_path)
        return self

    def click_next(self) -> "TicketCreatePage":
        logger.info("Clicking Next")
        # Use click_first_visible() to handle React's hidden-DOM-duplicate pattern
        # (hidden "Next" button may appear first in DOM order).
        self.click_first_visible(self.NEXT_BUTTON, timeout=20)
        return self

    def fill_step2(self, work_point: str = "Automate ticket creation flow.") -> "TicketCreatePage":
        """
        Fill Step 2 — 'Add works in points'.

        Confirmed from live DOM (2026-02-23 debug run):
          - Step 2 loads with ZERO work-point inputs
          - Must click '+ Add one more point' first — this creates the first input
          - Input placeholder: 'Eg. This project A includes everything...'
          - 'Next' button to proceed
        """
        logger.info("Filling Step 2: work point='%s'", work_point)

        # Confirm Step 1→Step 2 transition: wait for the Step 1 project name input
        # to become invisible. If it's still visible, the transition hasn't completed.
        try:
            self.wait_for_gone(self.PROJECT_NAME_INPUT, timeout=10)
            logger.debug("Step 1→Step 2 transition confirmed (PROJECT_NAME_INPUT gone).")
        except Exception:
            logger.warning(
                "fill_step2: PROJECT_NAME_INPUT still visible — "
                "Step 1 transition may not have completed."
            )

        # Step 2 starts empty — click '+ Add one more point' to create the first input.
        # Timeout increased to 20s to allow for slow React re-renders.
        if self.is_any_visible(self.ADD_POINT_BUTTON, timeout=20):
            self.click_first_visible(self.ADD_POINT_BUTTON)
            logger.debug("Clicked '+ Add one more point' to create first work-point input")
        else:
            logger.warning("'Add one more point' button not found on Step 2")

        # Now wait for the work-point input to appear and fill it.
        if self.is_any_visible(self.WORK_POINT_INPUT, timeout=10):
            for el in self.driver.find_elements(*self.WORK_POINT_INPUT):
                if el.is_displayed():
                    el.clear()
                    el.send_keys(work_point)
                    logger.debug("Typed work point into visible WORK_POINT_INPUT")
                    break
        else:
            # Fallback: use any visible text input that isn't the navbar Search box
            inputs = self.driver.find_elements(
                By.XPATH, "//input[@type='text' or not(@type)] | //textarea"
            )
            filled = False
            for inp in inputs:
                try:
                    ph = inp.get_attribute("placeholder") or ""
                    if inp.is_displayed() and "Search" not in ph and inp.get_attribute("type") != "file":
                        inp.clear()
                        inp.send_keys(work_point)
                        logger.debug("Fallback: typed work point into input placeholder='%s'", ph)
                        filled = True
                        break
                except Exception:
                    pass
            if not filled:
                logger.warning("Work point input not found even after clicking '+ Add one more point'.")

        self.click_next()
        return self

    def fill_step3(self, priority: str = "") -> "TicketCreatePage":
        """
        Fill Step 3 — Ticket Details.

        Confirmed from live DOM (2026-02-23 debug run):
          - Ticket number (disabled input, placeholder 'MZI ****') — backend auto-populates
          - UID           (disabled input, placeholder 'MED *****') — backend auto-populates
          - Priority      (standard <select>, default 'P1 – Critical')
          - 'Create Ticket' submit button

        Does NOT click 'Create Ticket' — call submit() separately.
        """
        logger.info("Filling Step 3: priority='%s' (empty = keep default P1-Critical)", priority)

        # Wait for the auto-generated ticket number to be populated by the backend.
        # Clicking 'Create Ticket' before the backend assigns a ticket number causes
        # a validation error and keeps the URL on /create-ticket.
        # 45s timeout: CI backend is slow and chromedriver startup overhead adds latency.
        try:
            WebDriverWait(self.driver, 45).until(
                lambda d: any(
                    (e.get_attribute("value") or "").strip()
                    for e in d.find_elements(*self.TICKET_NUMBER_INPUT)
                )
            )
            logger.debug("Step 3 ready: ticket number field is populated.")
        except Exception:
            logger.warning(
                "Ticket number not auto-populated within 45s — submitting anyway."
            )

        if priority and self.is_any_visible(self.PRIORITY_DROPDOWN, timeout=5):
            self.select_dropdown_by_text(self.PRIORITY_DROPDOWN, priority)
        return self

    def submit(self) -> "TicketCreatePage":
        logger.info("Submitting ticket creation form")
        self.click_first_visible(self.SUBMIT_BUTTON, timeout=20)
        return self

    def wait_for_success(self, timeout: int = 15) -> bool:
        """Return True if ticket was created successfully.

        After 'Create Ticket' the app navigates back to /dashboard —
        that URL change is the primary success signal (confirmed from live app).
        Falls back to toast visibility check if URL hasn't changed.
        """
        try:
            self.wait_for_url_contains("/dashboard", timeout=timeout)
            return True
        except Exception:
            return self.is_visible(self.SUCCESS_TOAST, timeout=3)

    def close_modal(self) -> "TicketCreatePage":
        if self.is_visible(self.CLOSE_BUTTON, timeout=3):
            self.click(self.CLOSE_BUTTON)
        return self
