# Coverage Matrix — MedZen Innovations
**Version**: 1.2 | **Date**: 2026-02-23 | **Status**: 21/21 tests passing ✅

---

## Feature × Role × Test Mapping

| Feature | Client | Employee | Freelancer | Admin | Test ID(s) | Marker |
|---------|--------|----------|------------|-------|------------|--------|
| **Login** | ✅ SM-002 | ✅ SM-003 | ✅ SM-004 | ✅ SM-005 | SM-002..005 | smoke |
| **Invalid login** | ✅ SM-006 | — | — | — | SM-006 | smoke |
| **Page title loads** | ✅ SM-001 | — | — | — | SM-001 | smoke |
| **+ New Ticket visible** | ✅ RBAC-001 | ❌ RBAC-003 | ❌ RBAC-005 | ✅ RBAC-008 | RBAC-001,003,005,008 | rbac |
| **Export button visible** | ❌ RBAC-002 | ✅ RBAC-003 | ❌ RBAC-005 | ✅ RBAC-008 | RBAC-002,003,005,008 | rbac |
| **Assigned Tickets tab** | n/a | ✅ RBAC-004 | ❌ RBAC-006 | n/a | RBAC-004,006 | rbac |
| **Admin label in header** | ❌ n/a | ❌ n/a | ❌ n/a | ✅ RBAC-007 | RBAC-007 | rbac |
| **Delete ticket** | ❌ RBAC-010 | — | — | ✅ RBAC-009 | RBAC-009,010 | rbac |
| **Create ticket** | ✅ E2E-001 | ❌ n/a | ❌ n/a | — | E2E-001 | e2e |
| **View ticket** | ✅ E2E-004 | ✅ E2E-002 | — | — | E2E-002,004 | e2e |
| **Open ticket detail** | — | ✅ E2E-003 | — | — | E2E-003 | e2e |
| **File attachment** | ✅ E2E-005 | — | — | — | E2E-005 | e2e |

**Legend**: ✅ = tested/verified present | ❌ = tested/verified absent | — = not in scope for this role | n/a = feature doesn't apply

---

## Coverage Summary

| Marker | Tests | Features Covered |
|--------|-------|-----------------|
| smoke | 6 | Login (all roles), page load, invalid login |
| e2e | 5 | Ticket create, view, detail open, file upload |
| rbac | 10 | New Ticket, Export, Assigned tab, Admin label, Delete per role |
| **Total** | **21** | |

---

## Gaps & Known Limitations

| Gap | Risk | Priority | Notes |
|-----|------|----------|-------|
| Ticket status transition (In Progress → Resolved) | Medium | P2 | Detail panel opens correctly; status-change click not yet automated |
| Admin-only settings/config screens | Low | P3 | Out of current scope |
| Freelancer assigned-ticket detail view | Low | P3 | Future sprint |
| Message thread (send/receive) | Low | P3 | Infrastructure exists in `ticket_detail_page.py`; test TBD |
| Cross-role comment visibility | Low | P3 | Future sprint |

## Resolved Items (previously gaps)

| Item | Resolution Date | Notes |
|------|----------------|-------|
| Ticket Steps 2 & 3 fields | 2026-02-23 | Screenshots received; `fill_step2/3()` implemented and verified |
| Ticket creation modal locator | 2026-02-23 | Not a modal — full page at `/create-ticket`; locator updated |
| Tab click locators | 2026-02-23 | Tabs are plain `<button>` — no `role='tab'` or `class~tab`; fixed |
| Ticket card locator | 2026-02-23 | Tailwind `rounded-2xl cursor-pointer` card; title in `h3.line-clamp-1` |
| Admin delete ticket | 2026-02-23 | Three-dot menu confirmed (class `p-1 rounded-full`); Delete→Yes flow automated; RBAC-009/010 added |
| E2E portal cleanup | 2026-02-23 | Module teardown fixture auto-deletes test tickets via admin login after each E2E run |
