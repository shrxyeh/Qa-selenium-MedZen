# Risk Register — MedZen Selenium Framework

## R1 — No stable selectors (React auto-generated class names)
**Probability**: High
**Impact**: High — tests break on any CSS refactor
**Mitigation**:
1. Prefer `placeholder`, `aria-label`, `role`, button text (content-based)
2. Use `id` if present and stable
3. Avoid class-name selectors unless they are clearly BEM/semantic
4. Request `data-testid` attributes from frontend team for long-term stability
5. Run `locator_discovery.py` after any major UI refactor

## R2 — React SPA: elements not in DOM on page load
**Probability**: High
**Impact**: Medium — `NoSuchElementException` on fast asserts
**Mitigation**:
- Always use `WebDriverWait` + `EC.visibility_of_element_located`
- Never use `driver.find_element` directly — always through `BasePage.find()`
- `wait_for_spinner_gone()` before any list/table interaction

## R3 — OTP login confusion for new/expired test accounts
**Probability**: Low (accounts pre-configured)
**Impact**: High — all tests fail if login is broken
**Mitigation**:
- All 4 test accounts have passwords set and are admin-approved
- `test_invalid_email` smoke test validates graceful failure path
- Document in README: re-run `locator_discovery.py` if login fails

## R4 — Ticket state pollution between E2E tests
**Probability**: Medium
**Impact**: Medium — tests may see stale data
**Mitigation**:
- Each test creates a uniquely named ticket: `AutoTest_YYYYMMDDHHMMSS`
- Tests search by exact ticket name, not position in list
- Module teardown fixture auto-deletes all E2E test tickets via admin after each run

## R5 — File upload flakiness
**Probability**: Medium
**Impact**: Low — file upload is tested separately
**Mitigation**:
- Use `send_keys(absolute_path)` on the `input[type="file"]` element
- Do NOT use JavaScript click or drag-and-drop simulation
- Test file is a small plain text file (no binary corruption risk)
- Mark as `@pytest.mark.flaky(reruns=1)` if needed

## R6 — Dashboard locators differ between roles (different tabs/buttons)
**Probability**: Medium
**Impact**: Medium — RBAC tests may use wrong selectors
**Mitigation**:
- `DashboardPage.get_visible_tabs()` reads ALL tab texts dynamically
- RBAC assertions check for presence/absence by text, not by index
- Run RBAC tests headful first to visually verify

## R7 — CI Chrome version mismatch
**Probability**: Low (Selenium Manager auto-manages ChromeDriver)
**Impact**: Low
**Mitigation**:
- Use Selenium Manager (default in Selenium 4.6+); no manual chromedriver
- CI uses `ubuntu-latest` with `google-chrome-stable`
- Pin `selenium>=4.20.0` which includes stable Selenium Manager

## R8 — Slow SPA navigation causing timeout flakiness
**Probability**: Low-Medium
**Impact**: Medium — intermittent failures
**Mitigation**:
- `EXPLICIT_WAIT=15` default; bump to 30 for slow CI environments
- `wait_for_url_contains()` after every navigation instead of implicit sleep
- Network throttling not simulated in tests (out of scope)

## R9 — Async DOM updates after delete/create actions
**Probability**: Medium
**Impact**: Medium — stale element reads after mutations
**Mitigation**:
- After delete: `wait_for_gone(locator, timeout=10)` before asserting list state
- After create: navigate to "All" tab and wait for new card to appear
- Never assert immediately after a submit/delete action
