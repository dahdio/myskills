# API Abuse & Security Headers Audit Report (`api-abuse-no-slop`)

> **Intake Summary**
> - **Repository:** `<repo path>`
> - **Public / Costly Surfaces:** `<paths>`
> - **Upload / Export / Fetch Surfaces:** `<paths>`
> - **CORS & Header Middleware:** `<paths>`

---

## a. API Exposure & Defense Matrix

| Endpoint / Surface (`file:line`) | Exposure | Abuse / Cost Risk | Protections Present | Status |
| :--- | :--- | :--- | :--- | :--- |
| `<e.g., POST /api/console/import-menu-photo>` | `auth` | LLM cost amplification + fake image upload | `<observed>` | `PASS`/`FAIL`/`PARTIAL` |

---

## b. Confirmed Issues

### Issue #1 — `<Title>`
- **Severity:** `critical` | `high` | `medium` | `low`
- **Attack Vector:** `<Exact exploit or cost-amplification path>`
- **Rule & Reference:** `<Rule ID — Official Reference>`
- **Files and lines:** `<path:line>`
- **Fix:** `<Reviewable diff>`

---

## c. Negative Abuse Test Results (Local Env Only)

| Test | Payload / Trigger | Expected | Actual | Result |
| :--- | :--- | :--- | :--- | :--- |
| Fake image & path traversal | HTML-as-`.jpg`, `../.env` | `400`/`404`/`415` | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |
| Rate limit + `X-Forwarded-For` spoof | Burst > cap with fake IPs | `429` + `Retry-After` | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |
| CSV formula injection | `=HYPERLINK("http://evil")` | Neutralized cell | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |
| SSRF block | `http://169.254.169.254/` | `400`/`422` | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |
| CORS & security headers | `Origin: https://evil.example` | No reflection; CSP/`nosniff` | `<actual>` | `PASS`/`FAIL`/`NOT_VERIFIED` |

---

## d. Remaining Risks & Missing Quota Decisions

- `<e.g., Per-tenant daily cap on AI photo imports and WhatsApp test alerts>`

---

## e. Exact Commands Run & Anything Not Verified

```bash
<commands and results>
```
