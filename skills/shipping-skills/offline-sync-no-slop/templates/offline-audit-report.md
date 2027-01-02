# Offline-First & Sync Audit Report (`offline-sync-no-slop`)

> **Intake Summary**
> - **Repository:** `<repo path>`
> - **Client Storage & Queue Files:** `<paths>`
> - **Service Worker / PWA Files:** `<paths or NONE>`
> - **Conflict Mechanism:** `<expectedVersion / If-Match / NONE>`

---

## a. Offline & Sync Surface Matrix

| Component / File (`file:line`) | Storage Layer | Replay Order & Cross-Tab Lock | Conflict Handling (`409`/`412`) | Logout / User-Switch Cleanup | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `<e.g., src/lib/offlineQueue.ts:12>` | `<IndexedDB / localStorage>` | `<FIFO + lock / Promise.all>` | `<yes / silent LWW>` | `<scoped + wiped / shared>` | `PASS`/`FAIL` |

---

## b. Confirmed Issues

### Issue #1 — `<Title>`
- **Severity:** `critical` | `high` | `medium` | `low`
- **Failure Mode:** `<Lost order / cross-user replay / stale bundle crash / silent overwrite>`
- **Rule & Reference:** `<Rule ID — Official Reference>`
- **Files and lines:** `<path:line>`
- **Fix:** `<Reviewable diff>`

---

## c. Offline-to-Reconnect Test Results

| Scenario | Expected | Actual | Result |
| :--- | :--- | :--- | :--- |
| Offline enqueue + reload persistence | All items + keys intact | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |
| Two-tab reconnect storm | FIFO, 1 flush per item | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |
| Two-device conflict (`409`/`412`) | Explicit conflict prompt, 0 overwrites | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |
| `401` expired session replay | Queue paused intact | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |
| Shared-device User A -> User B logout | 0 PII leaked, 0 cross-user replay | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |

---

## d. Remaining Risks & Missing Offline UX Decisions

- `<e.g., Maximum allowed offline age before requiring manager confirmation; conflict merge policy>`

---

## e. Exact Commands Run & Anything Not Verified

```bash
<commands and results>
```
