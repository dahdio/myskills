# Auth, RBAC & Multi-Tenant Audit Report (`auth-multitenant-no-slop`)

> **Intake Summary**
> - **Repository:** `<repo path>`
> - **Auth Mechanism:** `<Cookie session / JWT / OAuth / PIN>`
> - **Tenant Hierarchy:** `<e.g., tenant -> branch -> user>`
> - **DB Role & RLS Posture:** `<e.g., postgres BYPASSRLS (RLS blocks PostgREST only) OR app_user non-BYPASSRLS with SET LOCAL>`

---

## a. Auth & Tenant Boundary Matrix

| Surface / Route (`file:line`) | Auth Required | Role / Privilege Boundary | DB Tenant Scope (`yes`/`no`) | RLS Reality | Status |
| :--- | :---: | :--- | :---: | :--- | :--- |
| `<e.g., GET /api/invoices/:id (invoices.ts:24)>` | `yes` | `owner, manager` | `no` | `BYPASSRLS` | `FAIL` |

---

## b. Confirmed Issues

### Issue #1 — `<Title>`
- **Severity:** `critical` | `high` | `medium` | `low`
- **Vulnerability Class:** `<e.g., Cross-Tenant IDOR / Vertical Escalation / Session Fixation / Weak Hash>`
- **Rule & Reference:** `<Rule ID — Official Reference>`
- **Files and lines:** `<path/to/file:line>`
- **Fix:** `<Exact fix diff>`

---

## c. Negative Cross-Tenant & Privilege Escalation Test Results

| Scenario | Actor | Target | Expected | Actual | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Cross-tenant read (`GET`) | Tenant A `owner` | Tenant B record ID | `403`/`404`, 0 leaked fields | `<actual>` | `PASS`/`FAIL` |
| Cross-tenant write (`POST`/`PUT`/`DELETE`) | Tenant A `owner` | Tenant B `branch_id` / ID | `403`/`404`, 0 DB rows changed | `<actual>` | `PASS`/`FAIL` |
| Platform-admin escalation | Tenant A `owner` | Platform billing/admin route | `403` | `<actual>` | `PASS`/`FAIL` |
| Revoked session replay | Logged-out / demoted user | Protected route | `401`/`403` | `<actual>` | `PASS`/`FAIL` |

---

## d. Remaining Risks & Missing Access Decisions

- `<List undocumented role/branch boundaries or unhardened secondary paths>`

---

## e. Exact Commands Run & Anything Not Verified

```bash
<exact negative test commands and exit codes>
```
