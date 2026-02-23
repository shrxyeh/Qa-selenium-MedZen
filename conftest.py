"""
Root conftest.py — applies to all tests.

Declares pytest_plugins so fixtures from fixtures/ are discovered automatically.
Also defines the makereport hook required by the attach_on_failure artifact fixture.
"""

import pytest

# Register fixture modules — order matters (driver before auth before artifacts)
pytest_plugins = [
    "fixtures.driver",
    "fixtures.auth",
    "fixtures.artifacts",
]


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Store the test report on the test item so attach_on_failure can check
    whether the *call* phase (not setup/teardown) failed.
    """
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
