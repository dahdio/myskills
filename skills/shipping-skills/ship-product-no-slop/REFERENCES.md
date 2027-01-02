# Approved References & Rule Traceability Matrix (`ship-product-no-slop`)

This skill is grounded **exclusively** in the six approved official reference groups below. No blogs, tutorials, forum answers, videos, or secondary summaries are cited. Every rule in [SKILL.md](./SKILL.md), [checklists/payment-lifecycle.md](./checklists/payment-lifecycle.md), and [scenarios/test-matrix.md](./scenarios/test-matrix.md) traces directly to one or more entries below.

---

## 1. Approved Reference Catalog

| Ref ID | Source | Official Scope Used | Rules Backed |
| :--- | :--- | :--- | :--- |
| **REF-1** | **Stripe Official Documentation** (`https://docs.stripe.com`) | Checkout fulfillment (`checkout.session.completed`, `checkout.session.async_payment_succeeded`, `checkout.session.async_payment_failed`, `payment_status`), webhooks & `Stripe-Signature` raw-body verification, subscription lifecycle & statuses (`incomplete`, `incomplete_expired`, `trialing`, `active`, `past_due`, `unpaid`, `canceled`, `paused`), invoices (`invoice.paid`, `invoice.payment_failed`, `invoice.payment_action_required`, invoice statuses `open`/`paid`/`void`/`uncollectible`), Smart Retries & revenue recovery/dunning, Customer Portal (`billingPortal.sessions`), refunds (`charge.refunded`), disputes (`charge.dispute.created`, `charge.dispute.closed`), discounts & prorations, Test Clocks (`test_helpers.test_clocks`), and test cards/payment methods (`pm_card_visa`, `pm_card_chargeDeclined`, `pm_card_authenticationRequired`) | Intake (Sec. 2), L-01, L-02, C-01, C-02, C-03, S-01, S-02, S-03, R-01, R-02, R-03, R-04, R-05, R-06, R-07, X-01, X-02, X-03, X-04, X-05, P-01, P-03, Step 6 (Test Matrix) |
| **REF-2** | **Paddle Billing Official Docs** (`https://developer.paddle.com`) & **Lemon Squeezy Official Docs** (`https://docs.lemonsqueezy.com`) | **Paddle Billing:** `Paddle-Signature` verification, events (`transaction.completed`, `transaction.payment_failed`, `transaction.past_due`, `subscription.activated`, `subscription.updated`, `subscription.past_due`, `subscription.paused`, `subscription.canceled`, `adjustment.created`), statuses (`trialing`, `active`, `past_due`, `paused`, `canceled`), Tactical Retries & customer portal. **Lemon Squeezy:** `X-Signature` HMAC-SHA256 verification, events (`order_created`, `order_refunded`, `subscription_created`, `subscription_updated`, `subscription_cancelled`, `subscription_expired`, `subscription_payment_success`, `subscription_payment_failed`, `subscription_payment_recovered`), statuses (`on_trial`, `active`, `paused`, `past_due`, `unpaid`, `cancelled`, `expired`), dunning & `update_payment_method` URLs | Intake (Sec. 2), C-01, C-02, S-01, S-03, R-01, R-02, R-03, R-04, X-02, X-03, X-04 |
| **REF-3** | **Safaricom M-Pesa Daraja API Docs** (`https://developer.safaricom.co.ke`) & Official API Docs of **Selcom** (`https://developers.selcommobile.com`), **AzamPay** (`https://developers.azampay.co.tz`), and **ClickPesa** (`https://docs.clickpesa.com`) | **M-Pesa Daraja:** STK Push initiation (`CheckoutRequestID` pending state), async `stkCallback` (`ResultCode: 0` + `MpesaReceiptNumber` vs non-zero codes like `1032`), fallback status query `/mpesa/stkpushquery/v1/query`. **Selcom:** `Digest`/`Signed-Fields`/`Timestamp` verification, callback & `order-status` query (`order_id`, `payment_status`: `PENDING`/`COMPLETED`/`FAILED`, `transid`, `reference`). **AzamPay:** callback `signature`, `transactionstatus` (`success`/`failed`/`pending`), `externalreference`, `utilityref`, `transid`, `mnoreference`, status lookup. **ClickPesa:** webhook `PAYMENT RECEIVED` (`status`: `SUCCESS`/`SETTLED`/`PENDING`/`PROCESSING`/`FAILED`/`REFUNDED`, `orderReference`), fallback `GET /third-parties/payments/{orderReference}` | Intake (Sec. 2), C-01, C-02, C-03, S-01, X-05, Step 6 (Test Matrix) |
| **REF-4** | **Tanzania Revenue Authority (TRA) Official Guidance on EFD & VFD Receipts** (`https://www.tra.go.tz` & `https://verify.tra.go.tz`) | Electronic Fiscal Device (EFD) & Virtual Fiscal Device (VFD) / EFDMS requirements: mandatory fiscal receipt number, Receipt Verification Code, QR code pointing to `https://verify.tra.go.tz/...`, seller TIN/totals parity, and fiscal credit notes for refunds where applicable | Intake (Sec. 2), X-01 |
| **REF-5** | **OWASP ASVS (v4.0.3)** & **OWASP Cheat Sheet Series** (`https://owasp.org` & `https://cheatsheetseries.owasp.org`) | **ASVS V4 (Access Control — V4.1, V4.2 IDOR prevention)**, **ASVS V7 (Error Handling & Logging — V7.1 no secrets/PII in logs)**, **ASVS V11 (Business Logic — V11.1 step-skipping, pricing/amount tampering, state transitions)**, **ASVS V14 (Configuration)**; **Authorization Cheat Sheet**, **Logging Cheat Sheet**, **Secrets Management Cheat Sheet** | Intake (Sec. 2), L-01, L-02, L-03, C-01, R-06, P-01, P-02, P-03, P-04 |
| **REF-6** | **The Twelve-Factor App** (`https://12factor.net/config`) | **Factor III — Config:** Strict separation of config and secret credentials from application code; store provider API keys and webhook signing secrets in environment variables / secret managers, never committed to source control | P-02 |

---

## 2. Rule-to-Reference Mapping Summary

- **Section 2 (Intake):** REF-1, REF-2, REF-3, REF-4, REF-5
- **Section 3 (Step 1 — Flow Trace):**
  - `L-01` Verification vs. access-grant boundaries -> REF-1, REF-5 (ASVS V11)
  - `L-02` Success page load/refresh never grants access -> REF-1, REF-5 (ASVS V11.1)
  - `L-03` Payment bound to authenticated user/tenant -> REF-5 (ASVS V4.1–V4.2, Authorization Cheat Sheet)
- **Section 4 (Step 2 — Payment Confirmation):**
  - `C-01` Signature / callback verification -> REF-1, REF-2, REF-3, REF-5 (ASVS V11, V14)
  - `C-02` Authoritative settled event per provider & pending/failure paths -> REF-1, REF-2, REF-3
  - `C-03` Tab-closed fulfillment & status-query reconciliation -> REF-1, REF-3
- **Section 5 (Step 3 — Subscription Lifecycle):**
  - `S-01` Complete provider status mapping -> REF-1, REF-2, REF-3
  - `S-02` Renewal success & `invoice.payment_action_required` -> REF-1
  - `S-03` Cancel at period end keeps access until true expiry -> REF-1, REF-2
- **Section 6 (Step 3b — Failed Renewal Is NOT Cancellation):**
  - `R-01` First decline -> `past_due` + keep access during grace -> REF-1, REF-2
  - `R-02` Grace period & retry schedule match written policy (or flagged) -> REF-1, REF-2
  - `R-03` Successful retry restores `active` cleanly -> REF-1, REF-2
  - `R-04` Access removed only after retries fail & grace ends -> REF-1, REF-2
  - `R-05` Card update during scheduled retry -> one paid invoice -> REF-1
  - `R-06` Queued retry re-checks live invoice status before charging -> REF-1, REF-5 (ASVS V11)
  - `R-07` Dunning emails stop once paid -> REF-1
- **Section 7 (Step 4 — Customer Experience):**
  - `X-01` Receipts, invoices & TRA EFD/VFD fiscal receipts -> REF-1, REF-4
  - `X-02` Failed payment, update-card & cancellation emails -> REF-1, REF-2
  - `X-03` Self-serve cancel & billing portal -> REF-1, REF-2
  - `X-04` Full/partial refunds & disputes/chargebacks -> REF-1, REF-2
  - `X-05` Distinct UI states (`failed`, `pending`, `past_due`, `expired`) -> REF-1, REF-3
- **Section 8 (Step 5 — Pricing & Security):**
  - `P-01` Server-owned plan catalog & trusted price IDs -> REF-1, REF-5 (ASVS V11.1)
  - `P-02` Secrets out of code, browser bundles, responses & logs -> REF-5 (ASVS V7.1, V14; Logging & Secrets Cheat Sheets), REF-6 (Twelve-Factor III)
  - `P-03` Coupons, upgrades, downgrades & proration -> REF-1, REF-5 (ASVS V11.1)
  - `P-04` Cross-user authorization (IDOR prevention) -> REF-5 (ASVS V4.2, Authorization Cheat Sheet)
- **Section 9 (Step 6 — Prove It):** REF-1 (Test Clocks & test payment methods), REF-3 (Mobile-money sandboxes)
