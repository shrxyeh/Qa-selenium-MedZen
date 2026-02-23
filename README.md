# MedZen Innovations — Selenium Automation Framework

End-to-end test suite for the MedZen Innovations ticketing platform.
**Target**: https://tickets.medzeninnovations.in
**Author**: Shreyash Naik

**Stack**: Python 3.12 · Selenium 4 · pytest · Allure · pytest-xdist

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy and fill credentials
cp .env.example .env
# Edit .env with real credentials

# 3. Run smoke tests
pytest -m smoke -v --alluredir=reports/allure-results

# 4. View report
allure serve reports/allure-results
```

---

## Test Suites

| Command | Suite | Tests |
|---------|-------|-------|
| `pytest -m smoke` | Login sanity, page load | 6 |
| `pytest -m e2e` | Full ticket lifecycle | 5 |
| `pytest -m rbac` | Role permission matrix | 10 |
| `pytest` | All tests | 21 |

### Parallel execution
```bash
pytest -n 4 -m smoke --alluredir=reports/allure-results
```

---

## Environment Variables (`.env`)

| Variable | Description | Example |
|----------|-------------|---------|
| `BASE_URL` | App base URL | `https://tickets.medzeninnovations.in` |
| `BROWSER` | `chrome` or `firefox` | `chrome` |
| `HEADLESS` | `true` / `false` | `false` |
| `EXPLICIT_WAIT` | Default wait timeout (s) | `15` |
| `CLIENT_EMAIL` | Client role email | `...` |
| `CLIENT_PASSWORD` | Client role password | `...` |
| `EMPLOYEE_EMAIL` | Employee role email | `...` |
| `EMPLOYEE_PASSWORD` | Employee role password | `...` |
| `FREELANCER_EMAIL` | Freelancer role email | `...` |
| `FREELANCER_PASSWORD` | Freelancer role password | `...` |
| `ADMIN_EMAIL` | Admin role email | `...` |
| `ADMIN_PASSWORD` | Admin role password | `...` |

---

## Login Flow

The app uses a **two-step login**:
1. Enter email on `/email-input` → click **Get OTP**
2. Enter password on the next page → submit

> OTP is only sent at first-time registration. Once a password is set and the account is admin-approved, login uses email + password only.

---

## Allure Reporting

```bash
# Generate static HTML report
allure generate reports/allure-results -o reports/allure-html --clean

# Serve interactive report locally
allure serve reports/allure-results
```

On test failure, the following are auto-attached:
- Screenshot (PNG)
- Page source (HTML)
- Browser console logs (TXT)

---

## CI / CD

| Workflow | Trigger | Tests |
|----------|---------|-------|
| `.github/workflows/smoke.yml` | Push / PR to main | smoke (headless) |
| `.github/workflows/nightly.yml` | 02:00 UTC daily | e2e + rbac (headless) |

### Required GitHub Secrets
```
BASE_URL, BROWSER, CLIENT_EMAIL, CLIENT_PASSWORD,
EMPLOYEE_EMAIL, EMPLOYEE_PASSWORD,
FREELANCER_EMAIL, FREELANCER_PASSWORD,
ADMIN_EMAIL, ADMIN_PASSWORD
```

---

## Project Structure

```
automation/
├── pages/          Page Object Model
├── fixtures/       pytest fixtures (browser, auth, artifacts)
├── utils/          Helpers (waits, data_gen, locator_discovery)
├── tests/          Test files (smoke/, e2e/, rbac/)
├── config/         Non-secret defaults
├── deliverables/   Client-facing documentation
└── reports/        Allure results (gitignored)
```
