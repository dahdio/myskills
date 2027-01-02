---
name: ship-product-no-slop
description: >-
  Audit the full payment and subscription lifecycle (plan choice, checkout, confirmation,
  access control, renewal, failed renewal and grace period, cancellation, refund, pricing,
  and secrets security) before taking a first paying customer, fix the highest-impact issues
  locally, and prove the fixes work in test mode or sandbox. Use before launch, before
  switching to live keys, after any billing change, or when a customer reports a billing issue.
---

# Payment & Subscription Lifecycle Audit Skill (`ship-product-no-slop`)

Audit any product's billing integration end to end—across card/MoR providers (**Stripe**, **Paddle Billing**, **Lemon Squeezy**) and asynchronous mobile money gateways (**Safaricom M-Pesa Daraja**, **Selcom**, **AzamPay**, **ClickPesa**)—fix the highest-impact defects locally, and prove every fix in test mode or sandbox.

**Scope boundary:** This skill owns **lifecycle correctness, customer experience, pricing integrity, and payment security**. Deduplication, idempotency keys, and concurrency race conditions belong to `idempotency-no-slop`; database schema, constraints, and index design belong to `db-design-no-slop` (invoke those skills instead of duplicating them here).

**Supporting files:**
- Full tick-box checklist (including Step 3b): [checklists/payment-lifecycle.md](./checklists/payment-lifecycle.md)
- Mandatory 5-part report template: [templates/audit-report.md](./templates/audit-report.md)
- Test-mode & mobile-money sandbox execution matrix: [scenarios/test-matrix.md](./scenarios/test-matrix.md)
- Worked Example 1 (success-page activation bug): [examples/01-buggy-success-page-activation.md](./examples/01-buggy-success-page-activation.md)
- Worked Example 2 (retry job charging an already-paid invoice): [examples/02-retry-job-charging-paid-invoice.md](./examples/02-retry-job-charging-paid-invoice.md)
- Approved references & rule-to-source matrix: [REFERENCES.md](./REFERENCES.md)

---

## 1. When to Use

Load this skill before shipping or changing anything that touches money or paid entitlements:
- **Before launch:** Before onboarding the first paying customer.
- **Before switching to live keys:** Before replacing test/sandbox credentials with live provider credentials.
- **After any billing change:** Pricing updates, plan additions, webhook/callback edits, dunning/retry jobs, checkout or portal updates, tax/receipt changes, or access-gate changes.
- **When a customer reports a billing problem:** Paid but locked out, double-charged, revoked on first decline, missing receipt, or unable to cancel.

---

## 2. Intake

Perform intake read-only before editing any code. Record exact file paths (or explicitly mark each item **`MISSING`** in Part d):

1. **Payment provider(s) & SDKs:** Identify every integrated provider (`stripe`, `@paddle/paddle-node-sdk`, Lemon Squeezy, M-Pesa Daraja, Selcom, AzamPay, ClickPesa, or custom HTTP clients) and confirm test/sandbox vs. live endpoints. *(Ref: Stripe Docs "Testing"; Paddle/Lemon Squeezy Docs; M-Pesa Daraja, Selcom, AzamPay, ClickPesa Docs.)*
2. **Checkout & payment initiation code:** Locate plan selection UI, checkout/session creation endpoints, STK push / USSD / mobile-money intent endpoints, and success/cancel redirect pages. *(Ref: Stripe Docs "Checkout Fulfillment"; M-Pesa Daraja & Aggregator Docs.)*
3. **Webhook, callback, and reconciliation handlers:** Locate webhook routes, signature verification helpers, mobile-money callback routes, status-query/reconciliation jobs, and retry/dunning workers. *(Ref: Stripe Docs "Webhooks"; Paddle & Lemon Squeezy Webhooks Docs; Daraja/Selcom/AzamPay/ClickPesa Callback & Status Query Docs.)*
4. **Subscription, payment, and entitlement tables & access checks:** Locate subscription/license/payment/invoice/refund tables and every middleware/guard/query that decides whether a user has paid access. *(Ref: OWASP ASVS V4 "Access Control"; Stripe Docs "Subscription Lifecycle".)*
5. **Email, invoice, and fiscal receipt sending:** Locate payment receipt emails, failed-payment / update-card emails, cancellation emails, and local tax/fiscal receipt emitters (such as TRA EFD/VFD receipt integration where required). *(Ref: Stripe Docs "Revenue Recovery & Dunning"; TRA EFD/VFD Official Guidance.)*
6. **Written business policies (mandatory gap check):** Search docs/config/code for written:
   - Pricing, currencies, intervals, and approved plan catalog
   - Failed-renewal grace period length and retry schedule
   - Refund policy (full/partial eligibility and access revocation rules)
   - Tax/fiscal receipt applicability (e.g., TRA VFD/EFD requirement)
   **Never invent any missing policy.** Flag every missing policy in **Part d (Remaining Risks and Missing Business Decisions)**. *(Ref: Stripe Docs "Smart Retries & Dunning", "Refunds"; TRA EFD/VFD Official Guidance.)*

---

## 3. Step 1 — Trace the End-to-End Flow

Trace the exact code path from plan click to paid entitlement and document every hop with `file:line`:
`Plan Selection -> Checkout/Intent Creation -> Provider Payment -> Success/Return Page -> Webhook/Callback (or Status Query) -> Database State Update -> Paid Access Check`.

- **Rule L-01 — Mark verification vs. access-grant boundaries** *(Stripe Docs "Fulfill your orders"; OWASP ASVS V11 "Business Logic")*:
  - **What to look for:** Exact `file:line` where payment status is verified with the provider and exact `file:line` where paid access/entitlement is written and read.
  - **How to trigger:** Inspect the success/thank-you route (`GET /success?session_id=...`, `POST /activate`) and every client-side callback (`onSuccess`, query param `?paid=true`).
  - **Expected result:** Payment verification happens exclusively on the backend against signed provider events or authenticated server-to-server provider API queries; access checks read backend-persisted verified entitlement state only.
- **Rule L-02 — Success page load or refresh must NEVER grant access by itself** *(Stripe Docs "Fulfill your orders"; OWASP ASVS V11.1)*:
  - **What to look for:** Any success/return route or frontend effect that flips `isPro = true`, writes an `active` subscription, or grants credits merely because the URL loaded—without server-side verified payment state.
  - **How to trigger:** Visit the success URL directly with a forged/unpaid/stale `session_id` or refresh the success page 3 times in a row after a test purchase.
  - **Expected result:** Forged/unpaid URL returns pending or error and grants zero access; refreshing after a real purchase is a pure read (or idempotent status display) and never duplicates entitlements, credits, or receipts.
- **Rule L-03 — Payment bound to the authenticated user/tenant** *(OWASP ASVS V4.1–V4.2 "Access Control"; OWASP Authorization Cheat Sheet)*:
  - **What to look for:** How `user_id` / `tenant_id` / `branch_id` is attached at checkout creation (`client_reference_id`, `metadata`, `orderReference`, `externalreference`) and validated when confirming payment.
  - **How to trigger:** Attempt to create a checkout or submit a success/status lookup referencing another user's ID, `session_id`, or `order_id`.
  - **Expected result:** Checkout creation derives the actor strictly from the authenticated server session; confirmation binds the payment strictly to the server-stored intent/customer owner, never a client-supplied user ID.

---

## 4. Step 2 — Payment Confirmation (Card, MoR & Async Mobile Money)

Use the same verification standard across card/MoR webhooks and asynchronous mobile-money callbacks:

- **Rule C-01 — Cryptographic signature or callback verification before parsing business actions** *(Stripe Docs "Check webhook signatures"; Paddle Docs "Verify webhook signatures"; Lemon Squeezy Docs "Signing requests"; Selcom Docs "Digest & Signed-Fields"; AzamPay Docs "Callback Signature"; OWASP ASVS V11 & V14)*:
  - **What to look for:**
    - **Stripe:** Verify `Stripe-Signature` header using `stripe.webhooks.constructEvent(rawBody, sig, endpointSecret)` on the **unmodified raw request body**.
    - **Paddle Billing:** Verify `Paddle-Signature` header against raw body and signing secret.
    - **Lemon Squeezy:** Verify `X-Signature` HMAC-SHA256 hex digest against raw body and signing secret using constant-time comparison.
    - **Selcom / AzamPay / ClickPesa / M-Pesa Daraja:** Verify gateway signature headers/fields where provided (`Digest` + `Signed-Fields` + `Timestamp` on Selcom; `signature` on AzamPay; webhook verification on ClickPesa), **AND** whenever a mobile-money provider callback lacks cryptographic signing (e.g., standard M-Pesa Daraja `stkCallback`) or cannot be fully authenticated by signature alone, verify the transaction via an authenticated server-to-server **status query** before granting paid access.
  - **How to trigger:** Send a crafted POST with a modified body or invalid/missing signature header to the webhook/callback endpoint.
  - **Expected result:** Endpoint rejects the request with HTTP `400`/`401`/`403` and performs zero database state changes.
- **Rule C-02 — Authoritative confirmation event per flow (including delayed & async pending methods)** *(Stripe Docs "Checkout Fulfillment" & "Webhooks"; Paddle Docs "Webhooks"; Lemon Squeezy Docs "Webhooks"; M-Pesa Daraja, Selcom, AzamPay, ClickPesa Docs)*:
  - **What to look for:** Access is granted **only** on the authoritative settled/paid event matching the provider's official docs:
    - **Stripe Checkout (one-time/subscription):** `checkout.session.completed` **ONLY when `payment_status === 'paid'`** (or `'no_payment_required'` for 100%-discounted/trial sessions); for delayed payment methods where `payment_status === 'unpaid'`, keep status `pending` and fulfill ONLY on `checkout.session.async_payment_succeeded` (revoke/fail on `checkout.session.async_payment_failed`). For recurring invoices, `invoice.paid`.
    - **Paddle Billing:** `transaction.completed` (with `subscription.activated` / `subscription.updated` for subscription state).
    - **Lemon Squeezy:** `order_created` (status `paid`), `subscription_created`, `subscription_payment_success`, `subscription_payment_recovered`.
    - **M-Pesa Daraja STK Push:** Initiating `/mpesa/stkpush/v1/processrequest` returns `CheckoutRequestID` — this is **`pending` only**, NEVER paid! Fulfill ONLY when `Body.stkCallback.ResultCode === 0` (with `MpesaReceiptNumber`) OR confirmed via `/mpesa/stkpushquery/v1/query`. Non-zero `ResultCode` (e.g., `1032` user cancelled, `1` insufficient funds) marks the intent failed/cancelled.
    - **Selcom:** Fulfill ONLY on `payment_status === 'COMPLETED'` (reconciled by `order_id`, `transid`, `reference`, and fallback `order-status` query); `PENDING` keeps pending; `FAILED` marks failed.
    - **AzamPay:** Fulfill ONLY on `transactionstatus === 'success'` (reconciled by `externalreference`, `utilityref`, `transid`, `mnoreference`, and fallback status query); `pending`/`failed` do not grant access.
    - **ClickPesa:** Fulfill ONLY on webhook event `PAYMENT RECEIVED` with `status` in `SUCCESS` / `SETTLED` (reconciled by `orderReference` and fallback `GET /third-parties/payments/{orderReference}`); `PENDING`/`PROCESSING` keep pending; `FAILED` marks failed.
  - **How to trigger:** Simulate an initiated-but-unpaid delayed/STK push transaction (`payment_status = 'unpaid'` or `PENDING`), a failed/cancelled attempt (`ResultCode = 1032` / `FAILED`), and a settled confirmation.
  - **Expected result:** `pending`, `failed`, and `cancelled` never grant access; verified amount and currency match the server-created intent before fulfillment; settled event transitions to `active`/`paid`.
- **Rule C-03 — Reconciliation fallback & tab-closed fulfillment** *(Stripe Docs "Fulfill your orders"; M-Pesa Daraja `stkpushquery`; Selcom `order-status`; AzamPay status query; ClickPesa payment status query)*:
  - **What to look for:** Fulfillment runs from the server webhook/callback (and for mobile money, a server-side status-query reconciliation path if callbacks are delayed or dropped), never requiring the customer's browser to stay open or reach `/success`.
  - **How to trigger:** Complete checkout or mobile-money PIN approval in test mode/sandbox while blocking or skipping the browser redirect back to `/success`.
  - **Expected result:** Webhook/callback (or reconciliation poll) activates paid access in the database and sends the receipt even though the customer closed the tab.

*(Note: Duplicate/retried/out-of-order webhook deduplication tables, idempotency keys, and concurrent lock handling are audited under `idempotency-no-slop` and `db-design-no-slop`.)*

---

## 5. Step 3 — Subscription Lifecycle

Audit every subscription state transition against the provider's official status machine:

- **Rule S-01 — Complete provider status mapping** *(Stripe Docs "How subscriptions work: Subscription statuses"; Paddle Docs "Subscription statuses"; Lemon Squeezy Docs "Subscriptions")*:
  - **What to look for:** Exact mapping from every provider status to internal entitlement state:
    - **Stripe:** `incomplete` (no paid access), `incomplete_expired` (no access), `trialing` (access during trial), `active` (access), `past_due` (access kept during grace period per Step 3b), `unpaid` (no access), `canceled` (no access), `paused` (no access unless policy says read-only).
    - **Paddle Billing:** `trialing`, `active`, `past_due` (grace per Step 3b), `paused`, `canceled`.
    - **Lemon Squeezy:** `on_trial`, `active`, `past_due` (grace per Step 3b), `paused`, `unpaid`, `cancelled` (still has access until `ends_at`), `expired` (access removed).
    - **Mobile-money recurring/term licenses (self-managed periods):** Explicit `trial`, `active`, `past_due` / `grace`, `expired`, `cancelled` state machine backed by `paid_until` and grace-period expiry timestamps.
  - **How to trigger:** Inspect all webhook/status handlers (`customer.subscription.updated`, `customer.subscription.deleted`, `invoice.paid`, `invoice.payment_action_required`, `subscription.updated`, `subscription.canceled`, `subscription_updated`, `subscription_expired`) and access-check queries.
  - **Expected result:** No unknown status falls through to `active`, and every terminal status removes paid access.
- **Rule S-02 — Renewal success and payment-method-action-required handling** *(Stripe Docs "Using webhooks with subscriptions": `invoice.paid`, `invoice.payment_action_required`)*:
  - **What to look for:** `invoice.paid` updates `current_period_start`/`current_period_end` and keeps status `active`; `invoice.payment_action_required` (e.g., 3DS/SCA challenge) prompts the customer via hosted invoice URL / billing portal instead of silently canceling.
  - **How to trigger:** Advance a Stripe test clock across a renewal boundary with a valid card (`pm_card_visa`) and with a 3DS card (`pm_card_authenticationRequired`).
  - **Expected result:** Valid renewal extends period seamlessly with zero access interruption; 3DS challenge surfaces an action-required notice with payment link.
- **Rule S-03 — Cancel at period end keeps access until period truly ends, then revokes** *(Stripe Docs "Cancel subscriptions": `cancel_at_period_end`, `customer.subscription.deleted`; Paddle Docs `scheduled_change.action = 'cancel'`; Lemon Squeezy `subscription_cancelled` vs `subscription_expired`)*:
  - **What to look for:** Setting `cancel_at_period_end = true` (or Lemon Squeezy `cancelled` with future `ends_at`) displays cancellation scheduled + end date while **retaining paid access** until `current_period_end`; access is revoked ONLY when the period ends (`customer.subscription.deleted` / `subscription.canceled` / `subscription_expired` or `now > paid_until`).
  - **How to trigger:** Cancel at period end via portal/API, verify access immediately after cancel, then advance the Stripe test clock past `current_period_end` (or simulate period expiry).
  - **Expected result:** Access works before `current_period_end` and is denied immediately after the terminal expiry event fires.

---

## 6. Step 3b — Failed Renewal Is NOT Cancellation (Mandatory Gate)

Every single check below is required for recurring subscriptions and term-based licenses:

- **Rule R-01 — First decline moves to `past_due` (grace period), NOT immediate revocation** *(Stripe Docs "Revenue recovery & Smart Retries", "Subscription statuses"; Paddle Docs "Subscription past_due"; Lemon Squeezy Docs "Dunning")*:
  - **What to look for:** Handler for `invoice.payment_failed` / `transaction.payment_failed` / `subscription.past_due` / `subscription_payment_failed` must transition subscription to `past_due` (starting the grace window) and keep paid access enabled during the grace period.
  - **How to trigger:** Attach declining payment method (`pm_card_chargeDeclined`) to an active subscription and advance the Stripe test clock to renewal (or simulate failed renewal in sandbox).
  - **Expected result:** Provider status = `past_due`, DB status = `past_due`, paid access = **allowed**, billing warning banner shown.
- **Rule R-02 — Grace period & retry schedule match written policy (or flagged missing)** *(Stripe Docs "Smart Retries"; Paddle Docs "Tactical Retries"; Lemon Squeezy Docs "Dunning")*:
  - **What to look for:** Compare configured provider dunning settings (Stripe Smart Retries / retry schedule + final subscription action, Paddle/Lemon Squeezy dunning config, or custom mobile-money grace days) against the repo's written billing policy.
  - **How to trigger:** Inspect billing config, cron/worker retry intervals, and policy docs.
  - **Expected result:** Implementation matches written policy exactly; if no policy is written, flag it as a missing business decision in Part d without inventing one.
- **Rule R-03 — Successful retry inside grace restores clean `active` state cleanly** *(Stripe Docs "Revenue recovery": `invoice.paid`; Paddle `subscription.updated`; Lemon Squeezy `subscription_payment_recovered`)*:
  - **What to look for:** When a retry succeeds during `past_due`, status returns to `active`, grace warnings clear, period dates advance, and no duplicate invoice, duplicate subscription row, or duplicate receipt is created.
  - **How to trigger:** Switch the customer's payment method back to `pm_card_visa` inside the grace window and advance the test clock to the next retry attempt.
  - **Expected result:** Status = `active`, zero access gap occurred, exactly 1 paid invoice and 1 receipt sent.
- **Rule R-04 — Access removed ONLY after all retries fail and grace period ends** *(Stripe Docs "Smart Retries": `unpaid` / `customer.subscription.deleted`; Paddle `subscription.canceled`/`paused`; Lemon Squeezy `subscription_expired`)*:
  - **What to look for:** Entitlement revocation happens only on the post-dunning terminal state (`unpaid` / `canceled` / `customer.subscription.deleted` / `subscription_expired` / grace window elapsed).
  - **How to trigger:** Keep `pm_card_chargeDeclined` attached and advance the test clock past all retries and the full grace period.
  - **Expected result:** Access remains active during grace and is revoked only when retries exhaust and grace ends.
- **Rule R-05 — Card update while a retry is scheduled uses the new card with one paid invoice** *(Stripe Docs "Customer Portal" & "Updating payment methods on open invoices")*:
  - **What to look for:** Updating the customer's default payment method (via Stripe Customer Portal or payment-method endpoint) pays or binds to the open past-due invoice without leaving an independent custom retry job charging the old card or double-charging.
  - **How to trigger:** While subscription is `past_due` with a scheduled retry, update card to `pm_card_visa` (and allow the scheduled retry window to pass).
  - **Expected result:** New card pays the open invoice; scheduled retry does not create a second charge; final state is 1 paid invoice and `active` subscription.
- **Rule R-06 — Every queued retry job re-fetches live invoice status immediately before charging** *(Stripe Docs "Invoices: status" — `open`, `paid`, `void`, `uncollectible`; OWASP ASVS V11 "Business Logic")*:
  - **What to look for:** Any app-managed retry/dunning worker (Stripe custom retry, or mobile-money renewal reminder/push worker) MUST query the provider's live invoice/payment status (and subscription status) **immediately before attempting payment**, and abort/skip if the invoice is already `paid`, `void`, `uncollectible`, or the subscription is `canceled`/`expired`.
  - **How to trigger:** Queue a retry job for an open past-due invoice, pay that invoice manually (e.g., via hosted invoice page or manual mobile-money payment) before the job executes, then run the queued job.
  - **Expected result:** Job re-checks live status, sees `paid` (or `void`/`canceled`), logs skip, issues **zero** charge/STK push, and sends zero dunning emails.
- **Rule R-07 — Dunning emails stop immediately once paid** *(Stripe Docs "Revenue recovery & dunning emails")*:
  - **What to look for:** Dunning email scheduler/worker checks live invoice status (`open` only) before sending every reminder and cancels pending dunning messages on `invoice.paid` / `subscription_payment_recovered`.
  - **How to trigger:** Trigger scheduled dunning step after the invoice is paid.
  - **Expected result:** Zero additional failed-payment or update-card emails are sent after payment succeeds.

---

## 7. Step 4 — Customer Experience & Compliance

- **Rule X-01 — Payment receipts, invoices, and local fiscal receipts (TRA EFD/VFD where required)** *(Stripe Docs "Receipts & Invoices"; TRA Official EFD/VFD Guidance)*:
  - **What to look for:** Every completed purchase and renewal delivers a receipt/invoice (email or downloadable link with amount, currency, tax, date, and reference). Where Tanzania Revenue Authority (TRA) fiscalization applies, verify EFD/VFD receipt issuance stores the TRA fiscal receipt number, **Receipt Verification Code**, and `https://verify.tra.go.tz/...` QR URL (and issues a fiscal credit note on refunds where required). Flag if TRA applicability is unconfirmed.
  - **How to trigger:** Complete a test purchase/renewal and inspect outbound email/receipt records and stored fiscal receipt fields.
  - **Expected result:** Receipt generated/sent once per paid invoice; TRA verification code + QR present when required (never faked in production).
- **Rule X-02 — Lifecycle emails (failed payment / update-card, cancellation confirmation)** *(Stripe Docs "Customer emails & dunning", "Customer Portal")*:
  - **What to look for:** Failed renewal sends an email containing a working update-payment-method link (Stripe Customer Portal / Paddle update URL / Lemon Squeezy `update_payment_method` URL); cancellation sends confirmation stating exact access end date.
  - **How to trigger:** Trigger `invoice.payment_failed` and subscription cancellation in test mode and inspect email queue/provider config.
  - **Expected result:** Clear actionable emails triggered for each state transition without exposing secrets.
- **Rule X-03 — Self-serve cancellation and billing management** *(Stripe Docs "Customer Portal"; Paddle & Lemon Squeezy Customer Portal Docs)*:
  - **What to look for:** Authenticated paying users have a working self-serve route to update payment method, view invoices, and cancel their subscription (e.g., Stripe `billingPortal.sessions.create` / Paddle or Lemon Squeezy portal URL / in-app cancel endpoint)—never "email support to cancel".
  - **How to trigger:** Call the billing-portal / cancel endpoint as an authenticated subscriber.
  - **Expected result:** Valid portal session or self-serve cancellation succeeds for the authenticated subscriber only.
- **Rule X-04 — Full refunds, partial refunds, and disputes/chargebacks** *(Stripe Docs "Refunds" [`charge.refunded`], "Disputes" [`charge.dispute.created`, `charge.dispute.closed`]; Paddle `adjustment.created`; Lemon Squeezy `order_refunded`)*:
  - **What to look for:** Explicit handlers for full refunds, partial refunds (distinguishing `amount_refunded === amount` vs partial!), and disputes (`charge.dispute.created`). Verify behavior matches the written refund policy (flag if missing!).
  - **How to trigger:** Issue a full refund and a partial refund in test mode/sandbox, and trigger a test dispute (`charge.dispute.created`).
  - **Expected result:** Refund records match provider amounts; full vs. partial refund follows written entitlement policy; dispute alerts ops/admin and handles access per policy without crashing.
- **Rule X-05 — Clear customer UI states (`failed`, `pending`, `past_due`, `expired`)** *(Stripe Docs "Checkout" & "Revenue recovery"; M-Pesa/Aggregator Pending UX)*:
  - **What to look for:** Distinct UI states for `pending` (e.g., "Waiting for mobile-money PIN / bank confirmation" with polling), `failed` (clear retry action), `past_due` (non-blocking warning banner + update-card CTA while keeping access), and `expired`/`canceled` (upgrade/resubscribe CTA).
  - **How to trigger:** Render/inspect the app under each database subscription/payment state.
  - **Expected result:** No silent infinite spinner on `failed`, no false "Success!" on `pending`, and no premature lockout banner on `past_due`.

---

## 8. Step 5 — Pricing Integrity & Payment Security

- **Rule P-01 — Server-owned plan catalog & trusted price IDs (never trust frontend amounts or IDs)** *(OWASP ASVS V11.1 "Business Logic"; Stripe Docs "Checkout Sessions")*:
  - **What to look for:** Where plan prices, currencies, billing intervals, and provider price IDs (`price_...`, Paddle `pri_...`, Lemon Squeezy `variant_id`) are defined. Backend checkout/intent endpoints MUST accept an approved internal plan key (e.g., `planCode: "pro_monthly"`) and map it server-side to the trusted provider price ID and amount—NEVER accepting raw `amount`, `unit_amount`, `currency`, or arbitrary `priceId` from the request body.
  - **How to trigger:** Send a checkout/payment-initiation request with tampered `amount: 1`, `priceId: "price_cheap"`, or `currency: "USD"`.
  - **Expected result:** Backend ignores or rejects client-supplied amounts/unapproved price IDs and creates the provider session strictly from the server-side catalog.
- **Rule P-02 — Config & secrets strictly out of code, browser bundles, responses, and logs** *(The Twelve-Factor App "III. Config"; OWASP Secrets Management Cheat Sheet; OWASP Logging Cheat Sheet; OWASP ASVS V7.1 & V14)*:
  - **What to look for:** Secret keys (`sk_live_`, `sk_test_`, `whsec_`, `rk_live_`, Paddle/Lemon Squeezy API keys, Daraja Consumer Secret / Passkey, Selcom/AzamPay/ClickPesa API secrets) must live solely in environment/secret stores—never hardcoded in git, never prefixed with `NEXT_PUBLIC_` / `VITE_` / `REACT_APP_`, never returned in API JSON responses, and never logged in error/debug logs.
  - **How to trigger:** Grep codebase, frontend env prefixes, API serializers, and webhook error loggers for secret key patterns and raw auth headers.
  - **Expected result:** Zero secrets in repo, client bundles, public HTTP responses, or logs.
- **Rule P-03 — Coupons, upgrades, downgrades, and proration** *(Stripe Docs "Discounts" & "Prorations"; OWASP ASVS V11.1)*:
  - **What to look for:** Coupons/promo codes validated server-side (or inside provider Checkout); plan upgrades/downgrades update the provider subscription with explicit `proration_behavior` and synchronize internal entitlements/limits on webhook confirmation (never granting upgraded quotas before payment/subscription update confirms).
  - **How to trigger:** Apply an invalid/expired coupon, upgrade from starter to pro, and downgrade back in test mode.
  - **Expected result:** Invalid coupon rejected; upgrade/downgrade syncs plan, period, and limits accurately.
- **Rule P-04 — Cross-user authorization on billing records (IDOR prevention)** *(OWASP ASVS V4.2 "Operation Level Access Control"; OWASP Authorization Cheat Sheet)*:
  - **What to look for:** Every payment history, invoice download, receipt view, portal session, and cancel endpoint scopes queries by the authenticated `user_id` / `tenant_id` (derived from session/JWT, never query/body params).
  - **How to trigger:** Authenticate as User A and request User B's payment ID, invoice ID, receipt URL, or cancel endpoint.
  - **Expected result:** HTTP `403` or `404` with zero leaked fields from User B's records.

---

## 9. Step 6 — Prove It (Test Mode / Sandbox & Disposable Accounts Only)

Execute every applicable scenario in [scenarios/test-matrix.md](./scenarios/test-matrix.md) using **provider test mode or sandbox and disposable test accounts only** (use **Stripe Test Clocks** to fast-forward renewals and retries).

Required scenarios (11):
1. **New purchase**
2. **Success page refresh** (and direct hit with unpaid/forged session ID)
3. **Successful renewal**
4. **Failed renewal:** confirm `past_due` (or provider equivalent) and paid access **kept** during grace period
5. **Failed renewal -> successful retry inside grace period:** confirm clean `active` restored, zero access gap, 1 paid invoice, 1 receipt
6. **Failed renewal -> all retries fail and grace period ends:** confirm access **removed** only after grace expires
7. **Customer updates card while a retry is scheduled:** confirm new card used, no double-charge, 1 paid invoice
8. **Customer pays invoice manually while a retry job is queued:** confirm retry job re-checks live status and skips
9. **Cancellation at period end and expiry:** confirm access kept until `current_period_end`, then removed upon expiry
10. **Full refund:** confirm provider refund record, DB status, and entitlement behavior per written policy
11. **Partial refund:** confirm provider partial refund record, DB status, and entitlement behavior per written policy

**Mandatory triple-check after EVERY scenario:** Compare (1) **Provider record** (invoice/payment/subscription status), (2) **Database status** (tables & columns), and (3) **Real access check** (calling a paid endpoint as the test user). Run the automated test suite and review `git diff` for unintended changes.

---

## 10. Output Format (Mandatory — Always All Five Parts)

Use [templates/audit-report.md](./templates/audit-report.md) verbatim. Every audit MUST output all five parts backed by concrete `file:line` and test evidence:

- **a. Lifecycle Table:** Columns `Event`, `Expected`, `Actual`, `Status` (`PASS`, `FAIL`, `PARTIAL`, `NOT_VERIFIED`).
- **b. Confirmed Issues:** Every issue with `Severity` (`critical`, `high`, `medium`, `low`), `Root cause`, `Files and lines`, `Rule & Reference`, and `Fix`.
- **c. Before and After Verification Report:** Side-by-side provider record, DB status, and real access results for purchases, renewals, failed renewals & retries, cancellations, and refunds.
- **d. Remaining Risks and Missing Business Decisions:** Explicit list of missing policies (pricing catalog, grace period, retry schedule, refund policy, TRA fiscal receipt policy) and remaining technical risks.
- **e. Exact Test Commands and Results:** Exact commands executed, exit codes/summaries, and explicit disclosure of every scenario that could **not** be verified live (and why).

---

## 11. Guardrails (Non-Negotiable)

1. **Never make real charges, issue real refunds, or touch production subscriptions.** Use provider test mode / sandbox and disposable test accounts exclusively.
2. **Never grant paid access from frontend state or a redirect alone.** Always verify server-side via signed webhook/callback or authenticated provider status query.
3. **Never treat a failed renewal as a cancellation.** First decline enters `past_due` / grace; access is revoked only after retries exhaust and grace ends.
4. **Never attempt a queued payment without re-checking live invoice/payment status first.** Skip immediately if already `paid`, `void`, `uncollectible`, or `canceled`.
5. **Never invent provider events, statuses, API fields, retry schedules, grace periods, or refund policies.** Verify against official provider docs and flag missing business policies in Part d.
6. **Preserve existing customer data, payment history, and access rules.** Never destroy historical payment/receipt records.
7. **Show every code or schema change as a reviewable diff.** Never push or deploy without explicit user approval.
