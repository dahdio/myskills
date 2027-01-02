# Payment & Subscription Lifecycle Checklist (`ship-product-no-slop`)

Use this checklist alongside [SKILL.md](../SKILL.md) and [scenarios/test-matrix.md](../scenarios/test-matrix.md). Tick a box only after verifying actual code (`file:line`) or executing the test-mode/sandbox check. If a business policy is missing, leave unchecked and record it in **Part d (Missing Business Decisions)**—never invent one.

---

## 0. Intake
- [ ] Identified every payment provider, SDK, and test/sandbox vs. live endpoint *(Stripe, Paddle, Lemon Squeezy, Daraja/Selcom/AzamPay/ClickPesa Docs)*.
- [ ] Located checkout/intent initiation routes, return/success pages, webhook/callback handlers, reconciliation jobs, retry/dunning jobs, subscription/payment tables, and paid-access checks *(OWASP ASVS V4, Provider Docs)*.
- [ ] Located receipt/invoice email senders and local fiscal receipt integration (TRA EFD/VFD where applicable) *(Stripe Docs; TRA Guidance)*.
- [ ] Verified written business policies exist (or flagged each missing one in Part d): pricing/currencies/intervals, grace period length, retry schedule, refund policy, TRA fiscalization requirement *(Stripe Docs; TRA Guidance)*.
- [ ] Scope verified: webhook deduplication/race conditions delegated to `idempotency-no-slop`; schema/index design delegated to `db-design-no-slop`.

## 1. Step 1 — Flow Trace
- [ ] **L-01:** Mapped exact `file:line` for every hop: plan selection -> checkout/intent -> provider -> success page -> webhook/callback -> DB write -> paid access check *(Stripe Docs "Fulfill your orders"; OWASP ASVS V11)*.
- [ ] **L-02:** Loading or refreshing the success/thank-you page (including with a forged or unpaid `session_id`) **never** grants paid access, credits, or duplicate receipts *(Stripe Docs; OWASP ASVS V11.1)*.
- [ ] **L-03:** Every checkout/intent binds the authenticated server-session user/tenant, and payment confirmation credits only that bound owner *(OWASP ASVS V4.1–V4.2; OWASP Authorization Cheat Sheet)*.

## 2. Step 2 — Payment Confirmation
- [ ] **C-01:** Webhook/callback cryptographic signatures verified on raw body (`Stripe-Signature`, `Paddle-Signature`, `X-Signature`, Selcom `Digest`/`Signed-Fields`, AzamPay `signature`); unsigned or partially signed mobile-money callbacks verified via authenticated server-to-server status query before granting access *(Stripe, Paddle, Lemon Squeezy, Daraja/Selcom/AzamPay/ClickPesa Docs; OWASP ASVS V11 & V14)*.
- [ ] **C-01 (Negative Test):** Invalid/missing signature returns HTTP `400`/`401`/`403` with zero DB changes *(Provider Docs)*.
- [ ] **C-02:** Access granted ONLY on authoritative settled event (`checkout.session.completed` with `payment_status === 'paid'` or `checkout.session.async_payment_succeeded`, `invoice.paid`, Paddle `transaction.completed`, Lemon Squeezy `order_created`/`subscription_payment_success`, Daraja `ResultCode === 0`, Selcom `payment_status === 'COMPLETED'`, AzamPay `transactionstatus === 'success'`, ClickPesa `PAYMENT RECEIVED` `SUCCESS`/`SETTLED`) *(Official Provider Docs)*.
- [ ] **C-02 (Non-Success Paths):** `pending`, `unpaid`, `failed`, and `cancelled` (e.g., Daraja `ResultCode: 1032`) never grant paid access, and verified amount + currency match the server-created intent *(Official Provider Docs)*.
- [ ] **C-03:** Customer closing the browser tab before returning to `/success` still receives paid access and receipt via webhook/callback (and mobile-money status-query reconciliation) *(Stripe Docs; Daraja/Selcom/AzamPay/ClickPesa Docs)*.

## 3. Step 3 — Subscription Lifecycle
- [ ] **S-01:** Every official provider status is mapped explicitly (`incomplete`, `incomplete_expired`, `trialing`/`on_trial`, `active`, `past_due`, `unpaid`, `canceled`/`cancelled`, `expired`, `paused`) with no unsafe default granting access *(Stripe, Paddle, Lemon Squeezy Docs)*.
- [ ] **S-02:** Renewal success (`invoice.paid` / `subscription_payment_success`) extends period dates seamlessly; `invoice.payment_action_required` (3DS/SCA) notifies customer with action link *(Stripe Docs)*.
- [ ] **S-03:** Cancel at period end (`cancel_at_period_end = true` / Lemon Squeezy `cancelled`) retains access until `current_period_end` / `ends_at`, and removes access immediately when the terminal expiry event fires (`customer.subscription.deleted`, `subscription.canceled`, `subscription_expired`) *(Stripe, Paddle, Lemon Squeezy Docs)*.

## 4. Step 3b — Failed Renewal Is NOT Cancellation
- [ ] **R-01:** First renewal decline moves subscription to `past_due` (or provider equivalent) and starts the grace period—paid access is **NOT** revoked on the first decline *(Stripe, Paddle, Lemon Squeezy Docs)*.
- [ ] **R-02:** Grace period duration and retry schedule match the written billing policy (or flagged as missing decision in Part d) *(Stripe, Paddle, Lemon Squeezy Docs)*.
- [ ] **R-03:** Successful retry inside grace restores clean `active` state with zero access gap, zero duplicate invoice, and zero duplicate receipt *(Stripe, Paddle, Lemon Squeezy Docs)*.
- [ ] **R-04:** Paid access is removed **only** after all retries are exhausted and the grace period ends *(Stripe, Paddle, Lemon Squeezy Docs)*.
- [ ] **R-05:** Updating payment card while a retry is scheduled uses the new card, does not double-charge, and results in exactly one paid invoice *(Stripe Docs)*.
- [ ] **R-06:** Every queued retry/dunning job re-fetches live invoice/payment status from the provider immediately before attempting payment and skips if already `paid`, `void`, `uncollectible`, or subscription is `canceled`/`expired` *(Stripe Docs; OWASP ASVS V11)*.
- [ ] **R-07:** Dunning/failed-payment emails stop immediately once the invoice is paid *(Stripe Docs)*.

## 5. Step 4 — Customer Experience & Compliance
- [ ] **X-01:** Receipts/invoices delivered for purchases and renewals; TRA EFD/VFD fiscal receipt number, Receipt Verification Code, and `https://verify.tra.go.tz/...` QR URL issued/stored (plus fiscal credit note on refund) where TRA compliance applies *(Stripe Docs; TRA EFD/VFD Guidance)*.
- [ ] **X-02:** Failed-payment / update-card email (with working portal/update link) and cancellation confirmation email (with exact end date) verified *(Stripe, Paddle, Lemon Squeezy Docs)*.
- [ ] **X-03:** Working self-serve cancellation and billing management exists (Stripe Customer Portal / MoR portal / in-app flow)—no manual email-developer cancellation *(Stripe, Paddle, Lemon Squeezy Docs)*.
- [ ] **X-04:** Full refund, partial refund (`amount_refunded < amount`), and dispute/chargeback (`charge.dispute.created`) handlers exist and follow written policy *(Stripe, Paddle, Lemon Squeezy Docs)*.
- [ ] **X-05:** Distinct, truthful UI states rendered for `pending`, `failed`, `past_due` (non-blocking warning banner), and `expired`/`canceled` *(Stripe Docs; Mobile Money Docs)*.

## 6. Step 5 — Pricing & Security
- [ ] **P-01:** Plan prices, currencies, intervals, and provider price IDs live server-side; backend maps approved plan keys to trusted price IDs and rejects/ignores client-supplied amounts or arbitrary price IDs *(OWASP ASVS V11.1; Stripe Docs)*.
- [ ] **P-02:** Zero secret keys (`sk_`, `whsec_`, API secrets, passkeys) in source code, browser bundles (`NEXT_PUBLIC_`/`VITE_`), HTTP responses, or logs *(Twelve-Factor III; OWASP ASVS V7.1 & V14; OWASP Logging & Secrets Cheat Sheets)*.
- [ ] **P-03:** Coupons validated server-side; upgrades/downgrades handle proration and sync entitlements on verified confirmation *(Stripe Docs; OWASP ASVS V11.1)*.
- [ ] **P-04:** Cross-user IDOR test passes: User A cannot read User B's payments, invoices, receipts, portal, or cancel User B's subscription (`403`/`404`) *(OWASP ASVS V4.2; OWASP Authorization Cheat Sheet)*.

## 7. Step 6 — Verification & Guardrails
- [ ] All 11 test-matrix scenarios run in test mode / sandbox on disposable accounts (or explicitly listed as unverified in Part e) *(Stripe Test Clocks & Cards; Mobile Money Sandbox Docs)*.
- [ ] Triple-check completed after each run: Provider record == Database status == Real access check.
- [ ] Zero real charges, zero real refunds, zero production subscriptions touched; all code changes reviewed via `git diff`.
