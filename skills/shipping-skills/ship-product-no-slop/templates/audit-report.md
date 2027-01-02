# Payment & Subscription Lifecycle Audit Report (`ship-product-no-slop`)

> **Audit Metadata (Intake Summary)**
> - **Repository / Path:** `<repo path>`
> - **Audit Date:** `<YYYY-MM-DD>`
> - **Provider(s) Detected:** `<e.g., Stripe (test mode) / Paddle Billing / Lemon Squeezy / M-Pesa Daraja / Selcom / AzamPay / ClickPesa>`
> - **Checkout / Intent Files:** `<exact file paths>`
> - **Webhook / Callback / Retry Files:** `<exact file paths>`
> - **Access Check & Subscription Tables:** `<exact file paths>`
> - **Receipts / Emails / Fiscalization:** `<exact file paths or MISSING>`
> - **Written Policies Found:** Pricing (`<path or MISSING>`), Grace Period & Retry Schedule (`<path or MISSING>`), Refund Policy (`<path or MISSING>`), TRA EFD/VFD Policy (`<path, N/A, or MISSING>`)
> - **Scope Note:** Webhook deduplication/race conditions -> `idempotency-no-slop`; schema/index design -> `db-design-no-slop`.

---

## a. Lifecycle Table

| Event / Stage | Expected | Actual | Status |
| :--- | :--- | :--- | :--- |
| Plan selection & server price mapping | Backend maps approved plan key to server-owned price ID/amount; rejects tampered client amount | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Success page load & refresh | Pure read; never grants access on forged/unpaid URL or duplicates grant on refresh | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Webhook / callback signature & verification | Rejects invalid/missing signature (`400`/`401`/`403`); verifies mobile-money status server-side | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| New purchase (tab closed before return) | Authoritative settled event activates access & sends receipt even if browser closes | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Pending / delayed / failed checkout | Pending/failed/cancelled never grant paid access | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Successful renewal | Period advances cleanly, status remains `active`, 1 receipt sent | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Failed renewal (1st decline — Step 3b) | Moves to `past_due`, starts grace period, **keeps paid access** | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Successful retry inside grace (Step 3b) | Restores `active`, no access gap, 1 paid invoice, 1 receipt, dunning stops | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| All retries fail & grace ends (Step 3b) | Moves to `unpaid`/`canceled`/`expired` and revokes paid access | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Card update during scheduled retry (Step 3b) | New card pays open invoice; scheduled retry does not double-charge | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Manual pay while retry job queued (Step 3b) | Queued retry re-fetches live invoice status and skips (`paid`/`void`/`canceled`) | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Cancel at period end & expiry | Keeps access until `current_period_end`, revokes upon terminal expiry event | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Full refund & partial refund | Records exact refunded amount; distinguishes full vs. partial per written policy | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Disputes / chargebacks | Handles `charge.dispute.created` / alerts & policy action | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Customer emails, portal & fiscal receipts | Receipt (+ TRA VFD where required), update-card email, cancel email, self-serve portal | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |
| Secrets & cross-user authorization (IDOR) | Zero secrets in client/logs/code; User A cannot read/modify User B's billing records | `<Observed behavior + file:line>` | `PASS` / `FAIL` / `PARTIAL` / `NOT_VERIFIED` |

---

## b. Confirmed Issues

Repeat this block for every confirmed issue (ordered `critical` -> `high` -> `medium` -> `low`):

### Issue #1 — `<Short title>`
- **Severity:** `critical` | `high` | `medium` | `low`
- **Rule & Reference:** `<Rule ID — Approved Official Reference>`
- **Root cause:** `<Concrete technical explanation — no vague advice>`
- **Files and lines:** `<path/to/file.ts:42-67>`
- **Fix:** `<Exact fix applied or proposed as reviewable diff>`

```diff
--- a/<path/to/file>
+++ b/<path/to/file>
@@ -1,5 +1,8 @@
- <buggy code>
+ <fixed code>
```

---

## c. Before and After Verification Report

| Area / Scenario | Before (Provider / DB / Real Access) | After (Provider / DB / Real Access) | Proof |
| :--- | :--- | :--- | :--- |
| New purchase & tab-closed return | `<Before state>` | `<Provider: ... \| DB: ... \| Access: ...>` | `<Test / command output>` |
| Success page refresh / forged session | `<Before state>` | `<Provider: ... \| DB: ... \| Access: ...>` | `<Test / command output>` |
| Successful renewal | `<Before state>` | `<Provider: ... \| DB: ... \| Access: ...>` | `<Test / command output>` |
| Failed renewal (1st decline -> grace) | `<Before state>` | `<Provider: ... \| DB: ... \| Access: ...>` | `<Test / command output>` |
| Retry succeeds inside grace / all retries fail | `<Before state>` | `<Provider: ... \| DB: ... \| Access: ...>` | `<Test / command output>` |
| Card update / manual pay during queued retry | `<Before state>` | `<Provider: ... \| DB: ... \| Access: ...>` | `<Test / command output>` |
| Cancel at period end & expiry | `<Before state>` | `<Provider: ... \| DB: ... \| Access: ...>` | `<Test / command output>` |
| Full refund & partial refund | `<Before state>` | `<Provider: ... \| DB: ... \| Access: ...>` | `<Test / command output>` |

---

## d. Remaining Risks and Missing Business Decisions

### Missing Business Decisions (Do NOT Invent — Requires Owner Sign-Off)
1. **Pricing & Plan Catalog:** `<Written source found or MISSING>`
2. **Failed-Renewal Grace Period & Retry Schedule:** `<Written source found or MISSING>`
3. **Refund Policy (Full vs. Partial & Entitlement Revocation):** `<Written source found or MISSING>`
4. **TRA EFD/VFD / Local Tax Receipt Policy:** `<Required, N/A, or MISSING>`

### Remaining Technical Risks
- `<List any unfixed medium/low risks or sandbox limitations>`

---

## e. Exact Test Commands and Results

```bash
# Exact commands run
<command 1>
<command 2>
```

- **Results:** `<Exact pass/fail counts, exit codes, and key log excerpts>`
- **Not Verified (and why):** `<Explicitly list every scenario from Step 6 that could not be executed live, e.g., missing Stripe test clock credentials or mobile-money sandbox keys>`
