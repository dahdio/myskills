# Worked Example 1: Buggy Success-Page Activation

This worked example shows how `ship-product-no-slop` detects, fixes, and proves a classic billing bug where loading or refreshing `/checkout/success` activates Pro access without verified server-side payment confirmation.

---

## 1. Finding (From Audit Output Part b)

### Issue #1 — Paid Access Activated on `/checkout/success` Page Load Without Payment Verification
- **Severity:** `critical`
- **Rule & Reference:** **L-01, L-02, L-03, C-02** — *Stripe Official Docs: Checkout Fulfillment ("Fulfill your orders")*; *OWASP ASVS v4.0.3 V11.1 (Business Logic)* & *V4.2 (Operation Level Access Control)*
- **Root cause:** `app/checkout/success/page.tsx:18-34` calls `POST /api/billing/activate` inside a `useEffect` whenever `?session_id=` is present in the URL, and `app/api/billing/activate/route.ts:14-24` immediately sets `users.plan = 'pro'` and increments `credits += 100` without verifying `session.payment_status === 'paid'`, without checking that the session belongs to the authenticated user, and without guarding against page refreshes. Any user can visit `/checkout/success?session_id=anything` to get Pro for free, and a paying customer refreshing the page 3 times receives 300 credits instead of 100.
- **Files and lines:**
  - `app/checkout/success/page.tsx:18-34`
  - `app/api/billing/activate/route.ts:14-24`
  - `app/api/webhooks/stripe/route.ts:1-40` *(missing `checkout.session.completed` fulfillment)*

### Buggy Code (Before)
```ts
// app/api/billing/activate/route.ts (BUGGY)
14: export async function POST(req: Request) {
15:   const user = await requireSession(req);
16:   const { sessionId } = await req.json();
17:   if (!sessionId) return NextResponse.json({ error: "Missing sessionId" }, { status: 400 });
18:   // BUG: trusts URL param without verifying Stripe payment_status or session ownership!
19:   await db.query(
20:     `UPDATE users SET plan = 'pro', credits = credits + 100 WHERE id = $1`,
21:     [user.id]
22:   );
23:   return NextResponse.json({ ok: true });
24: }
```

---

## 2. Reviewable Fix Diff

1. Remove fulfillment from `/api/billing/activate` (turn `/checkout/success` into a read-only status poller displaying verified DB state).
2. Fulfill strictly inside the signed Stripe webhook handler on `checkout.session.completed` (only when `payment_status === 'paid'`) and `checkout.session.async_payment_succeeded`, binding strictly to the server-recorded `client_reference_id` / `metadata.userId`. *(Webhook event deduplication table is governed by `idempotency-no-slop`.)*

```diff
--- a/app/api/billing/activate/route.ts
+++ b/app/api/billing/activate/route.ts
@@ -14,11 +14,14 @@
-export async function POST(req: Request) {
+// Read-only checkout status check for the authenticated user (never grants access).
+export async function GET(req: Request) {
   const user = await requireSession(req);
-  const { sessionId } = await req.json();
-  if (!sessionId) return NextResponse.json({ error: "Missing sessionId" }, { status: 400 });
-  await db.query(
-    `UPDATE users SET plan = 'pro', credits = credits + 100 WHERE id = $1`,
-    [user.id]
+  const { rows } = await db.query(
+    `SELECT plan, subscription_status, credits FROM users WHERE id = $1`,
+    [user.id]
   );
-  return NextResponse.json({ ok: true });
+  return NextResponse.json({
+    plan: rows[0]?.plan ?? "free",
+    status: rows[0]?.subscription_status ?? "none",
+    credits: rows[0]?.credits ?? 0,
+  });
 }
```

```diff
--- a/app/api/webhooks/stripe/route.ts
+++ b/app/api/webhooks/stripe/route.ts
@@ -12,9 +12,35 @@
 export async function POST(req: Request) {
   const rawBody = await req.text();
   const sig = req.headers.get("stripe-signature");
   if (!sig) return NextResponse.json({ error: "Missing signature" }, { status: 400 });
-  const event = stripe.webhooks.constructEvent(rawBody, sig, process.env.STRIPE_WEBHOOK_SECRET!);
-  // TODO: handle checkout.session.completed
+  let event: Stripe.Event;
+  try {
+    event = stripe.webhooks.constructEvent(rawBody, sig, process.env.STRIPE_WEBHOOK_SECRET!);
+  } catch {
+    return NextResponse.json({ error: "Invalid signature" }, { status: 400 });
+  }
+
+  if (
+    event.type === "checkout.session.completed" ||
+    event.type === "checkout.session.async_payment_succeeded"
+  ) {
+    const session = event.data.object as Stripe.Checkout.Session;
+    // Stripe Docs: fulfill only when payment_status is 'paid' (delayed methods start 'unpaid')
+    if (session.payment_status !== "paid") {
+      return NextResponse.json({ received: true, pending: true });
+    }
+    const userId = session.client_reference_id || session.metadata?.userId;
+    if (!userId) {
+      return NextResponse.json({ error: "Unbound checkout session" }, { status: 400 });
+    }
+    // Fulfill once (deduplication guarded by idempotency-no-slop processed_events table)
+    await fulfillVerifiedCheckoutSession(event.id, session.id, userId, session.subscription as string | null);
+  }
   return NextResponse.json({ received: true });
 }
```

---

## 3. Proof (Before vs. After Verification)

| Scenario | Before (Provider / DB / Real Access) | After (Provider / DB / Real Access) |
| :--- | :--- | :--- |
| **Forged `/checkout/success?session_id=fake`** | Provider: none \| DB: `plan='pro', credits=100` (**EXPLOITED**) \| Access: `200 OK` | Provider: none \| DB: `plan='free', credits=0` \| Access: `403 Forbidden` |
| **Refresh `/checkout/success` 3x after real test purchase** | Provider: 1 paid session \| DB: `credits=300` (**TRIPLE-GRANTED**) \| Access: `200 OK` | Provider: 1 paid session \| DB: `plan='pro', credits=100` \| Access: `200 OK` |
| **Customer closes tab before redirect to `/checkout/success`** | Provider: 1 paid session \| DB: `plan='free'` (**LOCKED OUT**) \| Access: `403 Forbidden` | Provider: 1 paid session \| DB: `plan='pro', credits=100` (via `checkout.session.completed`) \| Access: `200 OK` |

**Commands Run (Stripe Test Mode):**
```bash
stripe listen --forward-to http://localhost:3000/api/webhooks/stripe
npm test -- tests/billing/checkout-fulfillment.test.ts
# PASS tests/billing/checkout-fulfillment.test.ts (4 passed, 0 failed)
```
