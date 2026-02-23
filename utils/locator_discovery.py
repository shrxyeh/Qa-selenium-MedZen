"""
Locator Discovery
=================
Standalone script that navigates the MedZen app and dumps all interactive
elements with their attributes as JSON. Useful for auditing selectors after
a UI change.

Usage:
    cd automation/
    python utils/locator_discovery.py

Output:
    JSON report for each page, printed to stdout and saved to
    reports/locator_discovery.json. Lists every input, button, select,
    textarea, and anchor element with:
    - tag, id, name, type, placeholder, aria-label, data-testid, class, text
"""

import json
import os
import sys
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

BASE_URL = os.getenv("BASE_URL", "https://tickets.medzeninnovations.in")
EMPLOYEE_EMAIL = os.getenv("EMPLOYEE_EMAIL", "")
EMPLOYEE_PASSWORD = os.getenv("EMPLOYEE_PASSWORD", "")
WAIT = 15


def _build_driver() -> webdriver.Chrome:
    opts = Options()
    opts.add_argument("--window-size=1920,1080")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(options=opts)
    driver.implicitly_wait(0)
    return driver


def _wait_for(driver, locator, timeout=WAIT):
    return WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located(locator)
    )


def _dump_page_elements(driver, page_label: str) -> dict:
    """Collect all interactive element attributes on the current page."""
    tags = ["input", "button", "select", "textarea", "a"]
    results = []

    for tag in tags:
        elements = driver.find_elements(By.TAG_NAME, tag)
        for el in elements:
            try:
                info = {
                    "tag": tag,
                    "id": el.get_attribute("id") or "",
                    "name": el.get_attribute("name") or "",
                    "type": el.get_attribute("type") or "",
                    "placeholder": el.get_attribute("placeholder") or "",
                    "aria-label": el.get_attribute("aria-label") or "",
                    "data-testid": el.get_attribute("data-testid") or "",
                    "class": (el.get_attribute("class") or "")[:80],
                    "text": el.text.strip()[:60],
                    "visible": el.is_displayed(),
                    "href": el.get_attribute("href") or "" if tag == "a" else "",
                }
                results.append(info)
            except Exception:
                pass

    return {"page": page_label, "url": driver.current_url, "elements": results}


def main():
    driver = _build_driver()
    report = []

    try:
        print(f"\n[1/3] Navigating to {BASE_URL}/email-input ...")
        driver.get(f"{BASE_URL}/email-input")

        try:
            _wait_for(driver, (By.TAG_NAME, "input"))
        except Exception:
            print("  WARNING: No <input> found on email-input page within timeout.")

        time.sleep(2)
        dump1 = _dump_page_elements(driver, "email_input_page")
        report.append(dump1)
        print(f"  Found {len(dump1['elements'])} elements on email input page.")

        if not EMPLOYEE_EMAIL:
            print("  EMPLOYEE_EMAIL not set in .env — skipping login steps.")
        else:
            print(f"\n[2/3] Entering email: {EMPLOYEE_EMAIL}")
            inputs = driver.find_elements(By.TAG_NAME, "input")
            if inputs:
                inputs[0].clear()
                inputs[0].send_keys(EMPLOYEE_EMAIL)

            buttons = driver.find_elements(By.TAG_NAME, "button")
            if buttons:
                print(f"  Buttons found: {[b.text for b in buttons]}")
                for btn in buttons:
                    if btn.is_displayed() and btn.is_enabled():
                        btn.click()
                        break

            time.sleep(3)

            dump2 = _dump_page_elements(driver, "password_page")
            report.append(dump2)
            print(f"  Found {len(dump2['elements'])} elements on password page.")

            if EMPLOYEE_PASSWORD:
                print(f"\n[3/3] Entering password ...")
                pwd_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='password']")
                if not pwd_inputs:
                    pwd_inputs = driver.find_elements(By.TAG_NAME, "input")

                if pwd_inputs:
                    for pi in pwd_inputs:
                        if pi.is_displayed():
                            pi.clear()
                            pi.send_keys(EMPLOYEE_PASSWORD)
                            break

                buttons = driver.find_elements(By.TAG_NAME, "button")
                for btn in buttons:
                    if btn.is_displayed() and btn.is_enabled():
                        btn.click()
                        break

                time.sleep(4)

                dump3 = _dump_page_elements(driver, "dashboard_page")
                report.append(dump3)
                print(f"  Found {len(dump3['elements'])} elements on dashboard.")

    finally:
        driver.quit()

    print("\n" + "=" * 70)
    print("LOCATOR DISCOVERY REPORT")
    print("=" * 70)
    print(json.dumps(report, indent=2, ensure_ascii=False))

    out_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "reports",
        "locator_discovery.json",
    )
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"\nReport saved to: {out_path}")


if __name__ == "__main__":
    main()
