# Worked Example 2: Queued Retry Job Charging an Already-Paid Invoice

This worked example shows how `ship-product-no-slop` (Step 3b, Rules **R-05, R-06, R-07**) detects, fixes, and proves a billing bug where a queued dunning/retry worker blindly attempts payment and sends a dunning email for an invoice the customer already paid manually while the job was waiting in the queue.

---

## 1. Finding (From Audit Output Part b)

### Issue #1 — Queued Retry Worker Charges / Sends Dunning Without Re-Fetching Live Invoice Status
- **Severity:** `critical`
- **Rule & Reference:** **R-06 & R-07 (Step 3b)** — *Stripe Official Docs: Invoices (`status`: `open`, `paid`, `void`, `uncollectible`) & Revenue Recovery / Dunning*; *OWASP ASVS v4.0.3 V11.1 (Business Logic)*
- **Root cause:** When `invoice.payment_failed` fires, `workers/dunningRetry.ts:22-41` enqueues a delayed retry job carrying `{ invoiceId, subscriptionId, attempt }`. When the worker wakes up 48 hours later, it reads only the stale job payload and calls `stripe.invoices.pay(invoiceId)` and `sendFailedPaymentEmail(...)` without first fetching the live invoice and subscription status from Stripe. If the customer updated their card or paid the hosted invoice manually in the meantime, the worker triggers an unnecessary payment attempt (or creates a duplicate mobile-money STK push / sends an embarrassing "payment failed" email after the customer already paid).
- **Files and lines:**
  - `workers/dunningRetry.ts:22-41`

### Buggy Code (Before)
```ts
// workers/dunningRetry.ts (BUGGY)
22: export async function processRetryJob(job: { invoiceId: string; userId: string; attempt: number }) {
23:   try {
24:     // BUG: blindly attempts payment without re-checking live invoice & subscription status!
25:     await stripe.invoices.pay(job.invoiceId);
26:   } catch (err) {
27:     // BUG: sends dunning email even if invoice failed because it is already paid or void!
28:     await sendFailedPaymentEmail(job.userId, job.invoiceId);
29:     throw err;
30:   }
31: }
```

---

## 2. Reviewable Fix Diff

Re-fetch the live invoice (`stripe.invoices.retrieve`) and subscription (`stripe.subscriptions.retrieve`) **immediately before** calling `pay` or sending any dunning email. Skip cleanly if the invoice is not `open` (`paid`, `void`, `uncollectible`) or the subscription is `canceled` / `incomplete_expired`.

```diff
--- a/workers/dunningRetry.ts
+++ b/workers/dunningRetry.ts
@@ -22,10 +22,36 @@
 export async function processRetryJob(job: { invoiceId: string; userId: string; attempt: number }) {
+  // Step 3b Rule R-06: always re-fetch live invoice status immediately before charging
+  const invoice = await stripe.invoices.retrieve(job.invoiceId, {
+    expand: ["subscription"],
+  });
+
+  if (invoice.status !== "open") {
+    // Already 'paid', 'void', 'draft', or 'uncollectible' -> skip cleanly, zero dunning email
+    await markRetryJobSkipped(job.invoiceId, `invoice_status_${invoice.status}`);
+    return { skipped: true, reason: `invoice_${invoice.status}` };
+  }
+
+  const sub =
+    typeof invoice.subscription === "object" && invoice.subscription !== null
+      ? invoice.subscription
+      : null;
+  if (sub && (sub.status === "canceled" || sub.status === "incomplete_expired")) {
+    await markRetryJobSkipped(job.invoiceId, `subscription_${sub.status}`);
+    return { skipped: true, reason: `subscription_${sub.status}` };
+  }
+
   try {
-    await stripe.invoices.pay(job.invoiceId);
+    const paid = await stripe.invoices.pay(job.invoiceId);
+    return { skipped: false, status: paid.status };
   } catch (err) {
-    await sendFailedPaymentEmail(job.userId, job.invoiceId);
+    // Step 3b Rule R-07: re-verify invoice is still open before sending dunning email
+    const latest = await stripe.invoices.retrieve(job.invoiceId);
+    if (latest.status === "open") {
+      await sendFailedPaymentEmail(job.userId, job.invoiceId, latest.hosted_invoice_url ?? "");
+    }
     throw err;
   }
 }
```

*(For mobile-money term-license retry/re-push workers on Daraja/Selcom/AzamPay/ClickPesa, apply the identical pattern: query the gateway status endpoint and local license `paid_until` immediately before initiating a new STK/USSD push, and skip if already settled or cancelled.)*

---

## 3. Proof (Before vs. After Verification)

| Scenario | Before (Provider / DB / Emails & Access) | After (Provider / DB / Emails & Access) |
| :--- | :--- | :--- |
| **Customer pays invoice manually while retry job is queued** | Provider: `stripe.invoices.pay` called on already-paid invoice -> error thrown \| DB: job marked failed & retried \| Emails: **false "Payment failed" email sent** \| Access: `200 OK` | Provider: `invoices.retrieve` saw `status='paid'`; **0 `invoices.pay` calls** \| DB: retry job marked `skipped (invoice_paid)` \| Emails: **0 dunning emails sent** \| Access: `200 OK` |
| **Customer updates card during scheduled retry** | Provider: scheduled job ran against old state \| Emails: spurious failure email \| Access: `200 OK` | Provider: 1 paid invoice charged to new card, scheduled job skipped \| DB: `status='active'` \| Emails: 1 receipt, 0 dunning emails \| Access: `200 OK` |
| **Invoice voided / subscription canceled before retry runs** | Provider: attempted charge on canceled sub \| Emails: false failure email | Provider: saw `void`/`canceled`; **0 charge attempts** \| DB: retry skipped \| Emails: **0 dunning emails** \| Access: `403 Forbidden` |

**Commands Run (Stripe Test Mode with Test Clock):**
```bash
# 1. Create test clock + customer with pm_card_chargeDeclined, advance to renewal -> invoice.payment_failed queues retry job
# 2. Attach pm_card_visa & pay open invoice manually: stripe invoices pay in_test_123
# 3. Execute queued retry worker test:
npm test -- tests/billing/dunning-retry.test.ts
# PASS tests/billing/dunning-retry.test.ts (3 passed, 0 failed)
```
