# Test Plan — MedZen Innovations Platform
**Version**: 1.0
**Date**: February 2026
**Author**: Shreyash Naik, QA Automation Engineer
**Prepared for**: MedZen Innovations

---

## 1. Scope

### In Scope
- User authentication (two-step login) for all four roles
- Role-based access control (RBAC) — UI element visibility per role
- Ticket lifecycle: creation, viewing, status transitions, messaging
- File attachment during ticket creation
- Dashboard load and basic navigation for all roles
- Admin delete ticket capability

### Out of Scope
- API-level testing (UI automation only)
- Performance / load testing
- Mobile / responsive layout
- Email delivery verification
- Third-party integrations (payment, external services)
- Admin panel configuration screens (beyond ticket management)

---

## 2. Objectives

1. Verify all four roles (Client, Employee, Freelancer, Admin) can log in successfully
2. Confirm RBAC boundaries are enforced in the UI
3. Validate the full ticket lifecycle end-to-end
4. Provide automated regression coverage for every push to `main`
5. Deliver an Allure report suite demonstrating correctness and test health

---

## 3. Test Strategy

### 3.1 Test Levels

| Level | Marker | Scope | Frequency |
|-------|--------|-------|-----------|
| **Smoke** | `smoke` | Login, page load, basic navigation | Every push/PR |
| **End-to-End** | `e2e` | Full ticket lifecycle across roles | Nightly |
| **RBAC** | `rbac` | Permission matrix — UI element presence/absence | Nightly |

### 3.2 Test Design Approach
- **Page Object Model (POM)**: actions and reads in page objects; assertions in test files
- **Explicit waits only**: `WebDriverWait` + `ExpectedConditions`; zero `time.sleep()`
- **Data isolation**: E2E tests generate unique ticket names (timestamp suffix)
- **Artifact capture**: screenshot + page source + console logs auto-attached on failure
- **Self-cleaning**: E2E teardown fixture auto-deletes test tickets via admin after every run

### 3.3 Test Environment
| Parameter | Value |
|-----------|-------|
| Target URL | https://tickets.medzeninnovations.in |
| Browser | Chrome (headless in CI, headful locally) |
| Python | 3.12+ |
| Framework | Selenium 4 / pytest / Allure |

---

## 4. Test Suite Summary

### Smoke (6 tests)
| Test ID | Test Name | Assertion |
|---------|-----------|-----------|
| SM-001 | test_page_title | Page title contains 'MedZen' |
| SM-002 | test_client_login | Dashboard loads after login |
| SM-003 | test_employee_login | Dashboard loads after login |
| SM-004 | test_freelancer_login | Dashboard loads after login |
| SM-005 | test_admin_login | Dashboard loads + 'Admin' label visible |
| SM-006 | test_invalid_email_does_not_proceed | Invalid email does NOT land on dashboard |

### End-to-End (5 tests)
| Test ID | Test Name | Assertion |
|---------|-----------|-----------|
| E2E-001 | test_client_create_ticket | Ticket appears in list after creation |
| E2E-002 | test_employee_view_ticket | Employee can see client-created ticket |
| E2E-003 | test_employee_change_status | Ticket detail panel opens correctly |
| E2E-004 | test_client_sees_ticket_in_list | Client can find their ticket |
| E2E-005 | test_ticket_with_file_attachment | Ticket creation succeeds with file upload |

### RBAC (10 tests)
| Test ID | Test Name | Assertion |
|---------|-----------|-----------|
| RBAC-001 | test_client_has_new_ticket_button | Client sees + New Ticket |
| RBAC-002 | test_client_has_no_export_button | Client does NOT see Export |
| RBAC-003 | test_employee_has_export_no_new_ticket | Employee sees Export, not New Ticket |
| RBAC-004 | test_employee_has_assigned_tickets_tab | Employee sees Assigned Tickets tab |
| RBAC-005 | test_freelancer_has_no_export_no_new_ticket | Freelancer sees neither |
| RBAC-006 | test_freelancer_has_no_assigned_tickets_tab | Freelancer lacks Assigned Tickets tab |
| RBAC-007 | test_admin_has_admin_label_in_header | Admin sees 'Admin' label |
| RBAC-008 | test_admin_has_new_ticket_and_export | Admin sees both buttons |
| RBAC-009 | test_admin_can_delete_ticket | Admin can delete a ticket via three-dot menu |
| RBAC-010 | test_client_has_no_delete_option | Client has no delete access |

---

## 5. Entry and Exit Criteria

### Entry Criteria
- Test environment is accessible at BASE_URL
- All four test accounts are admin-approved and have passwords set
- Python 3.12+ and Chrome installed
- `pip install -r requirements.txt` completes without errors

### Exit Criteria
- 100% smoke tests pass
- 100% e2e tests pass
- 100% RBAC tests pass
- Allure report generated with failure attachments where applicable

---

## 6. Risks and Mitigations
See [tasks/risks.md](../tasks/risks.md) for the full risk register.

| Top Risk | Mitigation |
|----------|-----------|
| No data-testid selectors | Use placeholder/aria/text-based selectors |
| SPA async rendering | WebDriverWait on every interaction |
| Ticket state pollution | Timestamp-unique ticket names per test; admin teardown cleanup |
| Login flow changes | Locator discovery script to re-audit |

---

## 7. Defect Management
- Failures logged in Allure with screenshot + page source + console logs
- Defects reported to frontend team with selector stability recommendation
- Flaky tests get `@pytest.mark.flaky(reruns=1)` and root cause documented
