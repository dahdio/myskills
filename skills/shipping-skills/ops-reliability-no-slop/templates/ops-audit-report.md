# Production Ops & Reliability Audit Report (`ops-reliability-no-slop`)

> **Intake Summary**
> - **Repository:** `<repo path>`
> - **Runtime / Deployment:** `<Go / Node / Docker / systemd / cloud>`
> - **Backup Mechanism & Destination:** `<script / tool / off-host target or MISSING>`
> - **Written RPO / RTO / Retention:** `<values or MISSING — see Part d>`

---

## a. Reliability & Ops Readiness Matrix

| Control | Current State | Evidence (`file:line`) | Status |
| :--- | :--- | :--- | :--- |
| Automated consistent off-host backups | `<observed>` | `<file:line>` | `PASS`/`FAIL`/`PARTIAL` |
| Tested fresh-DB restore drill | `<observed>` | `<file:line>` | `PASS`/`FAIL`/`NOT_VERIFIED` |
| `SIGTERM` graceful shutdown & job drain | `<observed>` | `<file:line>` | `PASS`/`FAIL`/`PARTIAL` |
| Readiness probe (`503` + bounded timeout) | `<observed>` | `<file:line>` | `PASS`/`FAIL` |
| Outbound HTTP & DB pool timeouts | `<observed>` | `<file:line>` | `PASS`/`FAIL` |
| Structured logs & zero secret leaks | `<observed>` | `<file:line>` | `PASS`/`FAIL` |
| Scheduled job / backup failure alerting | `<observed>` | `<file:line>` | `PASS`/`FAIL` |

---

## b. Confirmed Issues

### Issue #1 — `<Title>`
- **Severity:** `critical` | `high` | `medium` | `low`
- **Failure Mode:** `<Exact outage or data-loss path>`
- **Rule & Reference:** `<Rule ID — Official Reference>`
- **Files and lines:** `<path:line>`
- **Fix:** `<Reviewable diff>`

---

## c. Reliability Drill Results (Disposable Local Env Only)

| Drill | Command | Expected | Actual | Result |
| :--- | :--- | :--- | :--- | :--- |
| Fresh-DB backup + restore | `<cmd>` | Exit `0`, row counts match, `/health` `200` | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |
| `SIGTERM` graceful drain | `<cmd>` | In-flight req `200`, exit `0` < timeout | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |
| Unreachable DB readiness | `<cmd>` | HTTP `503` in <= 3s | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |
| Secret-leak log grep | `<cmd>` | `0` leaked credentials | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |

---

## d. Remaining Risks & Missing Business Targets

1. **RPO / RTO / Retention Policy:** `<Confirmed or MISSING>`
2. **Operator Alert Channel:** `<Confirmed or MISSING>`
3. **Remaining Technical Risks:** `<List>`

---

## e. Exact Commands Run & Anything Not Verified

```bash
<commands and results>
```
