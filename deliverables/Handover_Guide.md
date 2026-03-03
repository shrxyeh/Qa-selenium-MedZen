# Handover Guide — MedZen Selenium Automation
**Last updated**: March 2026
**Maintained by**: Shreyash Naik

---

## 1. Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | 3.12+ | `python --version` |
| Google Chrome | Latest stable | Auto-managed by Selenium Manager |
| pip | Latest | `pip install --upgrade pip` |
| Allure CLI | 2.27+ | Only needed for HTML report generation |
| Git | Any | For repository access |

---

## 2. First-Time Setup

```bash
# Clone the repo
git clone https://github.com/shrxyeh/Qa-selenium-MedZen.git
cd Qa-selenium-MedZen/automation

# Install all dependencies
pip install -r requirements.txt

# Create your credentials file
copy NUL .env   # Windows
# touch .env   # Mac/Linux
# Then fill in the values listed below (never commit this file)
```

### Required `.env` values
```
BASE_URL=https://tickets.medzeninnovations.in
BROWSER=chrome
HEADLESS=false
EXPLICIT_WAIT=15
CLIENT_EMAIL=...       CLIENT_PASSWORD=...
EMPLOYEE_EMAIL=...     EMPLOYEE_PASSWORD=...
FREELANCER_EMAIL=...   FREELANCER_PASSWORD=...
ADMIN_EMAIL=...        ADMIN_PASSWORD=...
```

---

## 3. Running Tests

### Smoke tests (fastest — run first)
```bash
pytest -m smoke -v --alluredir=reports/allure-results
```

### E2E tests
```bash
pytest -m e2e -v --alluredir=reports/allure-results
```

### RBAC tests
```bash
pytest -m rbac -v --alluredir=reports/allure-results
```

### All tests (run per-file to avoid OTP rate limiting)
```bash
pytest tests/smoke/ -v --alluredir=reports/allure-results
pytest tests/rbac/ -v --alluredir=reports/allure-results
pytest tests/e2e/test_ticket_creation_variants.py -v --alluredir=reports/allure-results
pytest tests/e2e/test_ticket_detail.py -v --alluredir=reports/allure-results
pytest tests/e2e/test_ticket_lifecycle.py -v --alluredir=reports/allure-results
```

### Parallel execution (4 workers)
```bash
pytest -n 4 -m smoke --alluredir=reports/allure-results
```

### Headless mode (override .env)
```bash
HEADLESS=true pytest -m smoke --alluredir=reports/allure-results
```

### Using Makefile shortcuts
```bash
make install       # pip install -r requirements.txt
make smoke         # pytest -m smoke
make e2e           # pytest -m e2e
make rbac          # pytest -m rbac
make serve-report  # allure serve reports/allure-results
make clean         # Remove allure-results, pytest cache
```

---

## 4. Generating Allure Reports

### Interactive (local server)
```bash
allure serve reports/allure-results
# Opens browser automatically at http://localhost:PORT
```

### Static HTML export
```bash
allure generate reports/allure-results -o reports/allure-html --clean
# Open reports/allure-html/index.html in any browser
```

### On failure, every test automatically attaches:
- `screenshot_on_failure.png` — visual state at failure point
- `page_source_on_failure.html` — full DOM source
- `console_logs_on_failure.txt` — browser JS console errors

---

## 5. Adding New Tests

### Step 1 — Create or update a page object
```python
# pages/my_new_page.py
from pages.base_page import BasePage
from selenium.webdriver.common.by import By

class MyNewPage(BasePage):
    SOME_ELEMENT = (By.CSS_SELECTOR, "selector-here")

    def do_action(self):
        self.click(self.SOME_ELEMENT)
        return self
```

### Step 2 — Write the test
```python
# tests/smoke/test_my_feature.py
import allure
import pytest
from pages.my_new_page import MyNewPage

@allure.feature("My Feature")
@pytest.mark.smoke          # or e2e / rbac
def test_my_scenario(login_as, browser):
    login_as("client")
    page = MyNewPage(browser)
    page.do_action()
    assert page.is_visible(page.SOME_ELEMENT)
```

---

## 6. Locator Update Protocol

If tests break after a UI change:

1. Run `python utils/locator_discovery.py` to audit live selectors
2. Compare output with selectors in the affected page object
3. Update the locator constant in the page object
4. Re-run affected tests to confirm fix

**Selector priority order** (most to least stable):
1. `data-testid`
2. `id`
3. `aria-label` / `role`
4. `placeholder` text
5. Button/link visible text
6. Semantic CSS class
7. XPath with `text()` (last resort)

---

## 7. CI / CD (GitHub Actions)

### Secrets required in GitHub → Settings → Secrets:
```
BASE_URL
CLIENT_EMAIL, CLIENT_PASSWORD
EMPLOYEE_EMAIL, EMPLOYEE_PASSWORD
FREELANCER_EMAIL, FREELANCER_PASSWORD
ADMIN_EMAIL, ADMIN_PASSWORD
```

### Workflows:
| File | Trigger | Tests |
|------|---------|-------|
| `.github/workflows/smoke.yml` | Manual (`workflow_dispatch`) | smoke |
| `.github/workflows/nightly.yml` | Manual (`workflow_dispatch`) | e2e + rbac |

---

## 8. Troubleshooting

| Problem | Solution |
|---------|---------|
| `SessionNotCreatedException` | Chrome version mismatch — update Chrome; Selenium Manager auto-updates ChromeDriver |
| Login fails — `TimeoutException` on password field | Run `locator_discovery.py`; password page selector may have changed |
| Tests flaky in CI | Increase `EXPLICIT_WAIT` to 25-30 in CI secrets |
| `ModuleNotFoundError: pages` | Run pytest from `automation/` directory |
| Allure report empty | Ensure `--alluredir=reports/allure-results` was passed to pytest |
| OTP required at login | Test account may have expired; admin must re-approve the account |

---

## 9. Project Structure Reference

```
automation/
├── conftest.py             Root conftest (fixture registration + makereport hook)
├── pages/                  Page Object Model — actions/reads, no assertions
├── fixtures/               pytest fixtures (browser, login_as, attach_on_failure)
├── utils/                  Helpers (waits, data_gen, locator_discovery)
├── tests/
│   ├── smoke/              Fast login/page-load tests
│   ├── e2e/                Full ticket lifecycle
│   └── rbac/               Role permission matrix
├── deliverables/           Client-facing documentation
├── tasks/                  Architecture and risk documentation
└── reports/                Allure output (gitignored at runtime)
```
