"""
debug_ticket_creation.py — LOCAL diagnostic script.

Run this from the automation/ folder:
    python scripts/debug_ticket_creation.py

It will:
  1. Log in as client
  2. Click the "+ New Ticket" FAB
  3. Save the page HTML at each step of the wizard (step1.html, step2.html, step3.html)
  4. Take a screenshot at each step (step1.png, step2.png, step3.png)

Open the HTML files in a browser and look for:
  - What placeholder text does the Step 2 input actually have?
  - What placeholder does the ticket number field have on Step 3?
  - What is the exact text on the "Create Ticket" submit button?

Output goes to: automation/debug_output/
"""

import os
import sys
import time

from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

load_dotenv()

BASE_URL  = os.getenv("BASE_URL", "https://dev.medzeninnovations.in")
EMAIL     = os.getenv("CLIENT_EMAIL", "")
PASSWORD  = os.getenv("CLIENT_PASSWORD", "")
OUT_DIR   = os.path.join(os.path.dirname(__file__), "..", "debug_output")

os.makedirs(OUT_DIR, exist_ok=True)


def save(driver, name: str) -> None:
    """Save screenshot and page source for a given step."""
    png_path  = os.path.join(OUT_DIR, f"{name}.png")
    html_path = os.path.join(OUT_DIR, f"{name}.html")
    driver.save_screenshot(png_path)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(driver.page_source)
    print(f"  Saved: {png_path}")
    print(f"  Saved: {html_path}")


def wait(driver, seconds: int = 3) -> None:
    time.sleep(seconds)


def main() -> None:
    if not EMAIL or not PASSWORD:
        print("ERROR: CLIENT_EMAIL / CLIENT_PASSWORD not set in .env")
        sys.exit(1)

    options = webdriver.ChromeOptions()
    # Run headed (non-headless) so you can watch what's happening
    # Comment out the next two lines to run headless
    # options.add_argument("--headless=new")
    # options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1280,900")

    print("Starting Chrome...")
    driver = webdriver.Chrome(options=options)
    wait_obj = WebDriverWait(driver, 30)

    try:
        # ── Login ──────────────────────────────────────────────────────────────
        print("\n1. Navigating to email input page...")
        driver.get(f"{BASE_URL}/email-input")
        wait_obj.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[type='email'], input[placeholder*='email' i]")
        ))
        driver.find_element(By.CSS_SELECTOR,
            "input[type='email'], input[placeholder*='email' i]"
        ).send_keys(EMAIL)

        # Click "Get OTP" / "Next" / submit
        for btn_text in ["Get OTP", "Next", "Continue", "Submit"]:
            btns = driver.find_elements(By.XPATH,
                f"//button[contains(normalize-space(),'{btn_text}')]")
            if btns:
                btns[0].click()
                break

        print("2. Waiting for password page...")
        wait_obj.until(EC.url_contains("password"))
        wait(driver, 1)

        pwd_input = wait_obj.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[type='password']")
        ))
        pwd_input.send_keys(PASSWORD)

        for btn_text in ["Login", "Sign in", "Submit", "Continue"]:
            btns = driver.find_elements(By.XPATH,
                f"//button[contains(normalize-space(),'{btn_text}')]")
            if btns:
                btns[0].click()
                break

        print("3. Waiting for dashboard...")
        wait_obj.until(EC.url_contains("dashboard"))
        wait(driver, 2)
        print(f"   Dashboard URL: {driver.current_url}")
        save(driver, "dashboard")

        # ── Click New Ticket FAB ───────────────────────────────────────────────
        print("\n4. Clicking the + New Ticket FAB button...")
        fab = wait_obj.until(EC.presence_of_element_located(
            (By.XPATH, "//button[contains(@class,'fixed') or contains(normalize-space(),'New Ticket')]")
        ))
        driver.execute_script("arguments[0].click();", fab)
        wait(driver, 2)
        print(f"   After FAB click URL: {driver.current_url}")

        # ── Step 1 ────────────────────────────────────────────────────────────
        print("\n5. Waiting for Step 1 (project name input)...")
        wait_obj.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[placeholder='Eg. Project A']")
        ))
        wait(driver, 1)
        save(driver, "step1")
        print("   Step 1 loaded. Filling project name...")

        driver.find_element(By.CSS_SELECTOR,
            "input[placeholder='Eg. Project A']"
        ).send_keys("DEBUG_Ticket_Test")

        # ── Click Next (Step 1 → Step 2) ──────────────────────────────────────
        print("\n6. Clicking Next (Step 1 -> Step 2)...")
        next_btns = driver.find_elements(By.XPATH,
            "//button[contains(normalize-space(),'Next')]")
        for btn in next_btns:
            if btn.is_displayed():
                driver.execute_script("arguments[0].click();", btn)
                break
        wait(driver, 2)

        # ── Step 2 ────────────────────────────────────────────────────────────
        print("\n7. Step 2 — saving page source & screenshot...")
        save(driver, "step2")

        # Print ALL visible input placeholders on Step 2
        inputs = driver.find_elements(By.XPATH,
            "//input | //textarea")
        print("   Visible inputs on Step 2:")
        for inp in inputs:
            try:
                if inp.is_displayed():
                    print(f"     placeholder='{inp.get_attribute('placeholder')}'  "
                          f"type='{inp.get_attribute('type')}'  "
                          f"name='{inp.get_attribute('name')}'")
            except Exception:
                pass

        # Fill the first visible text input (excluding the project name input from Step 1)
        for inp in inputs:
            try:
                ph = inp.get_attribute("placeholder") or ""
                if inp.is_displayed() and "Project A" not in ph and inp.get_attribute("type") != "file":
                    inp.clear()
                    inp.send_keys("Debugging ticket creation flow")
                    print(f"   Typed into input with placeholder='{ph}'")
                    break
            except Exception:
                pass

        # Click Next (Step 2 → Step 3)
        print("\n8. Clicking Next (Step 2 → Step 3)...")
        next_btns = driver.find_elements(By.XPATH,
            "//button[contains(normalize-space(),'Next')]")
        for btn in next_btns:
            if btn.is_displayed():
                driver.execute_script("arguments[0].click();", btn)
                break
        wait(driver, 3)

        # ── Step 3 ────────────────────────────────────────────────────────────
        print("\n9. Step 3 — saving page source & screenshot...")
        save(driver, "step3")

        # Print ALL visible inputs on Step 3
        inputs = driver.find_elements(By.XPATH, "//input | //textarea")
        print("   Visible inputs on Step 3:")
        for inp in inputs:
            try:
                if inp.is_displayed():
                    print(f"     placeholder='{inp.get_attribute('placeholder')}'  "
                          f"value='{inp.get_attribute('value')}'  "
                          f"readonly='{inp.get_attribute('readonly')}'")
            except Exception:
                pass

        # Print ALL visible buttons on Step 3
        buttons = driver.find_elements(By.XPATH, "//button")
        print("   Visible buttons on Step 3:")
        for btn in buttons:
            try:
                if btn.is_displayed() and btn.text.strip():
                    print(f"     text='{btn.text.strip()}'  "
                          f"class='{btn.get_attribute('class')}'")
            except Exception:
                pass

        print("\n✅ Done! Check debug_output/ for step1/step2/step3 HTML and PNG files.")
        print("   The printed input placeholders above tell us what locators to use.")
        wait(driver, 5)  # brief pause so you can see the browser

    finally:
        driver.quit()


if __name__ == "__main__":
    main()
