# `ship-product-no-slop`

Reusable pre-launch payment and subscription lifecycle audit skill for card/MoR providers (**Stripe**, **Paddle Billing**, **Lemon Squeezy**) and asynchronous mobile-money gateways (**Safaricom M-Pesa Daraja**, **Selcom**, **AzamPay**, **ClickPesa**), including **TRA EFD/VFD** fiscal receipt verification.

## Scope Boundary
- **Owns:** End-to-end payment and subscription lifecycle correctness, failed-renewal grace period & dunning rules (Step 3b), customer experience (receipts, emails, self-serve portal, refunds, disputes), pricing integrity, and secrets/authorization security.
- **Delegates (zero duplication):** Deduplication, idempotency keys, and concurrency race conditions -> `idempotency-no-slop`; database schema, constraints, and index design -> `db-design-no-slop`.

## Directory Layout
- [`SKILL.md`](./SKILL.md) — Core 11-section audit, remediation, verification, 5-part output, and guardrails runbook.
- [`REFERENCES.md`](./REFERENCES.md) — Exclusively the 6 approved official reference groups mapped to every rule.
- [`checklists/payment-lifecycle.md`](./checklists/payment-lifecycle.md) — Tick-box verification checklist covering every step including Step 3b.
- [`templates/audit-report.md`](./templates/audit-report.md) — Standardized 5-part output template.
- [`scenarios/test-matrix.md`](./scenarios/test-matrix.md) — 11-scenario test matrix for Stripe Test Mode (with Test Clocks) and Mobile Money Sandboxes.
- [`examples/01-buggy-success-page-activation.md`](./examples/01-buggy-success-page-activation.md) — Worked example: success-page activation vulnerability -> fix -> proof.
- [`examples/02-retry-job-charging-paid-invoice.md`](./examples/02-retry-job-charging-paid-invoice.md) — Worked example: retry job charging an already-paid invoice -> fix -> proof.
