# Worked Example: Cross-Tenant IDOR & Bypassed PostgreSQL RLS

## 1. Flawed Code (Before)
The app connects to PostgreSQL as `postgres` (which has `BYPASSRLS = true`), assuming `ALTER TABLE invoices ENABLE ROW LEVEL SECURITY` isolates tenants, while its route omits `AND tenant_id = $2`:

```ts
// src/routes/invoices.ts (BUGGY — Cross-Tenant IDOR!)
18: app.get("/api/invoices/:id", requireAuth, async (req, res) => {
19:   // BUG: trusts :id alone without scoping by req.session.tenantId!
20:   const { rows } = await db.query(
21:     `SELECT id, tenant_id, amount_cents, pdf_url FROM invoices WHERE id = $1`,
22:     [req.params.id]
23:   );
24:   if (!rows[0]) return res.status(404).json({ error: "Not found" });
25:   return res.json({ invoice: rows[0] });
26: });
```

## 2. Finding
- **Severity:** `critical`
- **Rule & Reference:** **MT-03 & MT-05** — *OWASP ASVS v4.0.3 V4.2.1*; *OWASP Multitenant Security Cheat Sheet*; *Official PostgreSQL Docs Ch. 5.8 (Row Security Policies — `BYPASSRLS`)*.
- **Root cause:** `GET /api/invoices/:id` queries `WHERE id = $1` without `AND tenant_id = $2`, and the app connects as `postgres` (`BYPASSRLS`), completely bypassing RLS. Any user in Tenant A can read any invoice from Tenant B by supplying Tenant B's `invoice.id`.
- **Files & lines:** `src/routes/invoices.ts:18-26`, `src/db/pool.ts:9` (`DATABASE_URL` uses `postgres` role).

## 3. Fix Diff
1. Enforce `AND tenant_id = $2` in every query using the server-verified session `tenantId`.
2. Connect the runtime pool as a dedicated non-`BYPASSRLS` role (`app_runtime`) with `SET LOCAL app.tenant_id` inside transactions plus `FORCE ROW LEVEL SECURITY` policies for defense in depth.

```diff
--- a/src/routes/invoices.ts
+++ b/src/routes/invoices.ts
@@ -18,9 +18,9 @@
 app.get("/api/invoices/:id", requireAuth, async (req, res) => {
   const { rows } = await db.query(
-    `SELECT id, tenant_id, amount_cents, pdf_url FROM invoices WHERE id = $1`,
-    [req.params.id]
+    `SELECT id, tenant_id, amount_cents, pdf_url FROM invoices WHERE id = $1 AND tenant_id = $2`,
+    [req.params.id, req.session.tenantId]
   );
   if (!rows[0]) return res.status(404).json({ error: "Not found" });
   return res.json({ invoice: rows[0] });
 });
```

## 4. Negative Cross-Tenant Proof
```bash
npm test -- tests/security/cross-tenant-idor.test.ts
# Before: Tenant A GET /api/invoices/<tenant_b_inv> -> 200 OK (LEAKED Tenant B amount_cents & pdf_url)
# After:  Tenant A GET /api/invoices/<tenant_b_inv> -> 404 Not Found (0 fields leaked)
#         Tenant B GET /api/invoices/<tenant_b_inv> -> 200 OK
```
