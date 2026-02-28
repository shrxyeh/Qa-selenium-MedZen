# Coverage Matrix — MedZen Innovations
**Version**: 2.1 | **Date**: February 2026 | **Status**: 41 tests, 0 failures ✅

---

## Feature × Role × Test Mapping

| Feature | Client | Employee | Freelancer | Admin | Test ID(s) | Marker |
|---------|--------|----------|------------|-------|------------|--------|
| **Login** | ✅ SM-002 | ✅ SM-003 | ✅ SM-004 | ✅ SM-005 | SM-002..005 | smoke |
| **Invalid login** | ✅ SM-006 | — | — | — | SM-006 | smoke |
| **Wrong password error** | ✅ SM-007 | — | — | — | SM-007 | smoke |
| **Empty email validation** | ✅ SM-008 | — | — | — | SM-008 | smoke |
| **Cancel wizard returns to dashboard** | ✅ SM-009 | — | — | — | SM-009 | smoke |
| **Page title loads** | ✅ SM-001 | — | — | — | SM-001 | smoke |
| **+ New Ticket visible** | ✅ RBAC-001 | ❌ RBAC-003 | ❌ RBAC-005 | ✅ RBAC-008 | RBAC-001,003,005,008 | rbac |
| **Export button visible** | ❌ RBAC-002 | ✅ RBAC-003 | ❌ RBAC-005 | ✅ RBAC-008 | RBAC-002,003,005,008 | rbac |
| **Assigned Tickets tab** | n/a | ✅ RBAC-004 | ❌ RBAC-006 | n/a | RBAC-004,006 | rbac |
| **Admin label in header** | ❌ n/a | ❌ n/a | ❌ n/a | ✅ RBAC-007 | RBAC-007 | rbac |
| **Delete ticket** | ❌ RBAC-010 | — | — | ✅ RBAC-009 | RBAC-009,010 | rbac |
| **Freelancer views ticket list** | — | — | ✅ RBAC-011 | — | RBAC-011 | rbac |
| **Freelancer opens ticket detail** | — | — | ✅ RBAC-012 | — | RBAC-012 | rbac |
| **Search input accessible** | ✅ RBAC-013 | — | — | — | RBAC-013 | rbac |
| **Create ticket (basic)** | ✅ E2E-001 | ❌ n/a | ❌ n/a | — | E2E-001 | e2e |
| **Create ticket (with description)** | ✅ VAR-001 | — | — | — | VAR-001 | e2e |
| **Create ticket (priority P3)** | ✅ VAR-002 | — | — | — | VAR-002 | e2e |
| **Create ticket (multiple work points)** | ✅ VAR-003 | — | — | — | VAR-003 | e2e |
| **Admin creates ticket** | — | — | — | ⚠️ VAR-004 | VAR-004 | e2e |
| **Cancel wizard mid-step** | ✅ VAR-005 | — | — | — | VAR-005 | e2e |
| **View ticket** | ✅ E2E-004 | ✅ E2E-002 | — | — | E2E-002,004 | e2e |
| **Employee opens ticket detail** | — | ⚠️ E2E-003 | — | — | E2E-003 | e2e |
| **Ticket detail title** | ✅ DET-001 | — | — | — | DET-001 | e2e |
| **Works to do section** | — | ⚠️ DET-002 | — | — | DET-002 | e2e |
| **Status badge visible** | ⚠️ DET-003 | — | — | — | DET-003 | e2e |
| **Back navigation** | ⚠️ DET-004 | — | — | — | DET-004 | e2e |
| **Client sends message** | ✅ DET-005 | — | — | — | DET-005 | e2e |
| **Internal tab (employee)** | — | ✅ DET-006 | — | — | DET-006 | e2e |
| **Employee changes status** | — | ⚠️ DET-007 | — | — | DET-007 | e2e |
| **Description shown in detail** | ✅ DET-008 | — | — | — | DET-008 | e2e |
| **Employee sends message** | — | ⚠️ DET-009 | — | — | DET-009 | e2e |
| **File attachment** | ⚠️ E2E-005 | — | — | — | E2E-005 | e2e |

**Legend**: ✅ = tested/verified working | ❌ = tested/verified absent (correct) | ⚠️ = tested/known platform bug (xfail/skip) | — = not in scope for this role

---

## Coverage Summary

| Marker | Tests | Features Covered |
|--------|-------|-----------------|
| smoke | 9 | Login (all roles), page load, validation, cancel flow |
| e2e | 19 | Ticket lifecycle, detail view, creation variants, file upload, employee messaging |
| rbac | 13 | New Ticket, Export, Assigned tab, Admin label, Delete, Freelancer access, Search |
| **Total** | **41** | |

---

## Known Platform Bugs (discovered during testing)

| Bug ID | Severity | Description |
|--------|----------|-------------|
| BUG-001 | Critical | Ticket number (MZI****) never populated by backend |
| BUG-002 | High | Admin wizard Step 2 broken — Add work points button missing |
| BUG-003 | High | File upload broken platform-wide — backend fails to generate presigned URL |
| BUG-004 | Medium | Work points not visible for Employee role; Edit > Add also non-functional (Client and Admin unaffected) |
| BUG-005 | Medium | Status change UI absent for all roles |
| BUG-006 | Medium | Employee messaging broken in both tabs — messages silently dropped (Client and Admin messaging works correctly) |
| BUG-007 | High | OTP sent to any email without registration check — causes AWS SES bounces and SES suspension risk |
