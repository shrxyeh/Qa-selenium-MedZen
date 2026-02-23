.PHONY: install smoke e2e rbac all report serve-report discover clean

# ── Setup ──────────────────────────────────────────────────────────────────────
install:
	pip install -r requirements.txt

# ── Locator discovery (run before first test implementation) ───────────────────
discover:
	python utils/locator_discovery.py

# ── Test runs ──────────────────────────────────────────────────────────────────
smoke:
	pytest -m smoke --alluredir=reports/allure-results

smoke-headless:
	HEADLESS=true pytest -m smoke --alluredir=reports/allure-results

e2e:
	pytest -m e2e --alluredir=reports/allure-results

rbac:
	pytest -m rbac --alluredir=reports/allure-results

all:
	pytest --alluredir=reports/allure-results

# Parallel run (4 workers)
parallel:
	pytest -n 4 -m smoke --alluredir=reports/allure-results

# ── Reporting ──────────────────────────────────────────────────────────────────
report:
	allure generate reports/allure-results -o reports/allure-html --clean

serve-report:
	allure serve reports/allure-results

# ── Cleanup ────────────────────────────────────────────────────────────────────
clean:
	rm -rf reports/allure-results reports/allure-html .pytest_cache __pycache__
