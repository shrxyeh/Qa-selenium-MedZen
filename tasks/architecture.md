# Architecture — MedZen Selenium Framework

## Folder Structure

```
automation/
├── conftest.py                 ← root conftest; declares pytest_plugins
├── pytest.ini                  ← markers, addopts, log config
├── requirements.txt
├── .env                        ← credentials (GITIGNORED)
├── .env.example                ← placeholder template (committed)
├── .gitignore
├── Makefile                    ← shortcut commands
├── config/
│   └── settings.yaml           ← non-secret defaults
├── tasks/                      ← architecture and risk docs
├── pages/                      ← Page Object Model
│   ├── base_page.py            ← shared wait/action helpers
│   ├── email_input_page.py
│   ├── password_page.py
│   ├── dashboard_page.py
│   ├── ticket_list_page.py
│   ├── ticket_detail_page.py
│   └── ticket_create_page.py
├── fixtures/
│   ├── driver.py               ← browser fixture (Selenium Manager)
│   ├── auth.py                 ← login_as(role) factory
│   └── artifacts.py            ← auto-attach on failure
├── utils/
│   ├── waits.py                ← EC wrappers
│   ├── data_gen.py             ← Faker + timestamp helpers
│   └── locator_discovery.py    ← standalone element-dumper script
├── tests/
│   ├── conftest.py
│   ├── smoke/
│   │   └── test_login_smoke.py
│   ├── e2e/
│   │   └── test_ticket_lifecycle.py
│   └── rbac/
│       └── test_role_permissions.py
├── deliverables/               ← client docs
└── reports/
    └── allure-results/         ← GITIGNORED, generated at runtime
```

## Page Object Model Conventions

- Page objects: **actions + reads only** (no assertions)
- Assertions: **tests only** (`assert` statements live in test files)
- Locators: stored as **class-level tuples** `(By.X, "selector")`
- All interactions go through `BasePage` methods (wait before act)
- Each method returns `self` where chaining makes sense

The POM separation makes tests resilient — when a locator changes, only the page object needs updating, not every test that uses it.

## Test Strategy

### Markers
| Marker | Purpose | Run frequency |
|--------|---------|---------------|
| `smoke` | Login sanity + page load | On demand |
| `e2e` | Full ticket lifecycle | On demand |
| `rbac` | Role permission matrix | On demand |

### Test isolation
- Each test performs its own login (function-scoped browser fixture)
- E2E tests create uniquely-named tickets (timestamp suffix) to avoid collisions
- No shared state between test functions
- Module-scoped teardown fixture auto-deletes E2E test tickets via admin after each run

## Fixture Architecture

```
browser (function scope)
  └── login_as(role) factory
        └── EmailInputPage → PasswordPage → DashboardPage
              └── test body receives browser driver
```

`attach_on_failure` is `autouse=True` (scope=function) — fires after every test.

## Environment Strategy

| Source | Purpose |
|--------|---------|
| `.env` | Secrets (credentials, URLs) — gitignored |
| `config/settings.yaml` | Non-secret defaults |
| CLI env vars | Override for CI (`HEADLESS=true pytest`) |

Load order: `.env` → `settings.yaml` → env var overrides.

## Wait Strategy

- `implicitly_wait = 0` always
- All element access goes through `WebDriverWait` + `ExpectedConditions`
- `wait_for_spinner_gone()` in BasePage for SPA loading spinners
- Zero `time.sleep()` calls anywhere in test code

## Reporting Strategy

- **Allure 2.x** with `allure-pytest`
- Every test has `@allure.feature`, `@allure.story`, `@allure.severity`
- On failure: screenshot (PNG) + page source (HTML) + console logs (TXT) auto-attached
- Local: `allure serve reports/allure-results`
- CI: allure-results uploaded as GitHub Actions artifact

## CI Strategy

| Workflow | Trigger | Tests | Mode |
|----------|---------|-------|------|
| `smoke.yml` | Manual (`workflow_dispatch`) | `smoke` | headless |
| `nightly.yml` | Manual (`workflow_dispatch`) | `e2e` + `rbac` | headless |
