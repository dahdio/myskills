# Worked Example: Flawed Order & Inventory Schema -> Findings -> Corrected Schema & Migration

This worked example demonstrates how an agent running `db-design-no-slop` audits a flawed schema and query layer, produces the exact 4-part report grounded exclusively in the nine approved references, and proposes a safe Expand -> Migrate -> Contract migration with before-and-after measurement discipline.

---

## Input Under Audit (Flawed Schema & Queries)

### `db/schema.sql` (PostgreSQL 16.4 — Staging copy: `orders` = 1,200,000 rows, `inventory` = 50,000 rows)
```sql
1:  CREATE TABLE orders (
2:      id SERIAL PRIMARY KEY,
3:      customer_email VARCHAR(255),
4:      status VARCHAR(50),
5:      total_price FLOAT,
6:      tags TEXT,                          -- comma-separated e.g. 'vip,rush,gift'
7:      created_at TIMESTAMP DEFAULT NOW()
8:  );
9:
10: CREATE TABLE order_items (
11:     id SERIAL PRIMARY KEY,
12:     order_id INT,                       -- no FOREIGN KEY
13:     sku VARCHAR(64),
14:     product_name VARCHAR(255),          -- duplicated without snapshot contract
15:     qty INT,
16:     unit_price FLOAT
17: );
18:
19: CREATE TABLE inventory (
20:     sku VARCHAR(64) PRIMARY KEY,
21:     stock_qty INT
22: );
23:
24: CREATE INDEX idx_orders_created_at ON orders (created_at);
```

### `src/orders/repository.ts`
```ts
14: // List customer orders (hot endpoint)
15: export async function listCustomerOrders(db: Pool, email: string, page: number) {
16:   const offset = (page - 1) * 20;
17:   const { rows: orders } = await db.query(
18:     `SELECT * FROM orders
19:      WHERE LOWER(customer_email) = LOWER($1)
20:      ORDER BY created_at DESC
21:      LIMIT 20 OFFSET $2`,
22:     [email, offset]
23:   );
24:   for (const order of orders) {
25:     const { rows: items } = await db.query(
26:       `SELECT * FROM order_items WHERE order_id = $1`,
27:       [order.id]
28:     );
29:     order.items = items;
30:   }
31:   return orders;
32: }
33:
34: // Reserve stock (runs at PostgreSQL default READ COMMITTED)
35: export async function reserveStock(db: Pool, sku: string, qty: number) {
36:   const client = await db.connect();
37:   try {
38:     await client.query("BEGIN");
39:     const { rows } = await client.query(
40:       `SELECT stock_qty FROM inventory WHERE sku = $1`,
41:       [sku]
42:     );
43:     if (!rows[0] || rows[0].stock_qty < qty) {
44:       throw new Error("Insufficient stock");
45:     }
46:     await client.query(
47:       `UPDATE inventory SET stock_qty = $1 WHERE sku = $2`,
48:       [rows[0].stock_qty - qty, sku]
49:     );
50:     await client.query("COMMIT");
51:   } finally {
52:     client.release();
53:   }
54: }
```

---

## Audit Report Output (4-Part Format)

> **Audit Metadata (Intake Summary — Read-Only)**
> - **Engine & Version:** PostgreSQL 16.4 (confirmed via staging `SELECT version();`)
> - **Schema & Code Inspected:** `db/schema.sql`, `src/orders/repository.ts`
> - **Row Counts (Non-Production Copy via `pg_class.reltuples`):** `orders` ≈ 1,200,000; `order_items` ≈ 3,100,000; `inventory` ≈ 50,000
> - **Execution Mode:** Read-only audit; `EXPLAIN (ANALYZE, BUFFERS)` run strictly on staging copy.

### a. Findings Table

| # | Severity | Area | Finding | Principle and Reference | Evidence (`file:line` or Plan Excerpt) | Fix | Migration Risk |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `critical` | Design / Antipattern | Money columns `orders.total_price` and `order_items.unit_price` use binary `FLOAT` with no currency column, causing binary rounding drift. | **D-09 & A-09 (Rounding Errors)** — Karwin, Ch. 10; Fontaine, *Data Types: Numbers*; PostgreSQL Docs Ch. 8.1 | `db/schema.sql:5,16` | Expand with `total_minor_units BIGINT NOT NULL CHECK (total_minor_units >= 0)`, `unit_price_minor_units BIGINT NOT NULL CHECK (unit_price_minor_units >= 0)`, and `currency_code CHAR(3) NOT NULL` (or `NUMERIC(12,2)` if fractional minor units needed). | `high` (requires expand-migrate-contract + currency backfill confirmation) |
| 2 | `critical` | Transactions | `reserveStock` performs read-then-write on `inventory.stock_qty` at `READ COMMITTED` without row locking or atomic predicate, allowing concurrent lost updates and negative stock; error path also omits `ROLLBACK` before releasing client. | **T-01 & T-02 (Lost Updates / Lock Scope)** — Kleppmann, Ch. 7 *Preventing Lost Updates*; PostgreSQL Docs Ch. 13.2–13.3 | `src/orders/repository.ts:38-53` | Replace read-then-write with atomic `UPDATE inventory SET stock_qty = stock_qty - $1 WHERE sku = $2 AND stock_qty >= $1 RETURNING stock_qty` (plus `CHECK (stock_qty >= 0)` on `inventory.stock_qty`) and add `ROLLBACK` in `catch`. | `low` (application query fix + `NOT VALID` check constraint) |
| 3 | `high` | Design / Antipattern | `order_items.order_id` has no `FOREIGN KEY` constraint, no `NOT NULL`, and no index, allowing orphan line items and forcing full scans on `order_items`. | **D-05, A-04 (Keyless Entry), P-09** — Hernandez, Ch. 10; Karwin, Ch. 5; Winand, Ch. 4; PostgreSQL Docs Ch. 5.4.5 | `db/schema.sql:12`; `src/orders/repository.ts:26` (`Seq Scan on order_items`, `shared read=18420`) | Audit orphans, create `INDEX CONCURRENTLY` on `order_items (order_id)`, add `FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE RESTRICT NOT VALID`, then `VALIDATE CONSTRAINT`. | `medium` (must clean/quarantine existing orphans before validating FK) |
| 4 | `high` | Performance | `listCustomerOrders` wraps `customer_email` in `LOWER()`, uses `OFFSET`, runs `SELECT *`, and fires an N+1 loop of 20 queries against `order_items`. | **P-02, P-04, P-05, P-06, P-07, A-18** — Winand, Ch. 2, 4, 5, 6; Karwin, Ch. 19; Fontaine, *SQL First*; PostgreSQL Docs Ch. 11.7 | `src/orders/repository.ts:18-30` (`Seq Scan on orders`, `Filter: (lower(customer_email) = ...)`, `194.8 ms`, `shared hit=14200 read=6110`; plus 20 child scans = `890 ms` total) | Add `CREATE INDEX CONCURRENTLY idx_orders_lower_email_created_id ON orders (LOWER(customer_email), created_at DESC, id DESC)`; switch to keyset cursor `(created_at, id) < ($2, $3)`; select explicit columns; fetch items in 1 batched `WHERE order_id = ANY($1)` query. | `low` (`CONCURRENTLY` index + API cursor transition) |
| 5 | `medium` | Design / Antipattern | `orders.tags` stores comma-separated tag names in `TEXT` (1NF violation / Jaywalking). | **D-07 (1NF) & A-01 (Jaywalking)** — Codd, 1970; Karwin, Ch. 2; Hernandez, Ch. 6 | `db/schema.sql:6` | Expand with normalized `tags(id, name UNIQUE)` and `order_tags(order_id, tag_id, PRIMARY KEY (order_id, tag_id))` with FKs, backfill in batches, then contract `orders.tags`. | `medium` (expand-migrate-contract) |
| 6 | `medium` | Design | `orders.created_at` uses `TIMESTAMP` without time zone; `orders.status`, `customer_email`, `order_items.qty`, `inventory.stock_qty` lack `NOT NULL` and `CHECK` constraints; `orders` lacks `updated_at`; `orders.id` uses legacy 32-bit `SERIAL`. | **D-06, D-10, D-11, D-12** — Hernandez, Ch. 7, 11, 13; Fontaine, *Data Types*; PostgreSQL Docs Ch. 5.4, 8.1, 8.5 | `db/schema.sql:2-7,11-16,21` | Use `TIMESTAMPTZ`, `BIGINT GENERATED ALWAYS AS IDENTITY` for new tables (or plan PK widening), lookup table `order_statuses` (or `CHECK`), `NOT NULL`, `CHECK (qty > 0)`, `CHECK (stock_qty >= 0)`, and `updated_at TIMESTAMPTZ`. | `medium` (requires bad-data pre-flight & `NOT VALID` validation) |
| 7 | `low` | Design | `order_items.product_name` duplicates catalog data without documenting whether it is an immutable point-in-time invoice snapshot. | **D-07 (3NF) & D-08** — Codd, 1972; Hernandez, Ch. 13 | `db/schema.sql:14` | Confirm with product owner whether `product_name` is an immutable purchase-time snapshot; if yes, rename/comment explicitly (`product_name_snapshot`) and document in schema comments. | `low` (documentation / optional column comment) |

---

### b. Prioritized Action Plan

1. **P0 — Critical**
   - [ ] Fix `reserveStock` lost update + missing `ROLLBACK` in `src/orders/repository.ts` and add `CHECK (stock_qty >= 0)` via `NOT VALID` + `VALIDATE CONSTRAINT` (Finding #2).
   - [ ] Confirm currency policy (Part d #1), then run Expand-Migrate-Contract to replace `FLOAT` prices with `BIGINT` minor units + `currency_code` (Finding #1).
2. **P1 — High**
   - [ ] Build `CREATE INDEX CONCURRENTLY` on `order_items (order_id)` and `orders (LOWER(customer_email), created_at DESC, id DESC)` outside transaction blocks (Findings #3, #4).
   - [ ] Run orphan check on `order_items.order_id`, remediate any orphans, then add & validate FK `ON DELETE RESTRICT` (Finding #3).
   - [ ] Refactor `listCustomerOrders` to explicit columns, keyset pagination, and single batched `ANY($1)` item query (Finding #4).
3. **P2 — Medium**
   - [ ] Normalize `orders.tags` into `tags` + `order_tags` via Expand-Migrate-Contract (Finding #5).
   - [ ] Add `TIMESTAMPTZ`, `updated_at`, `order_statuses` lookup table, and `NOT NULL` / `CHECK` constraints after bad-data audits (Finding #6).
4. **P3 — Low**
   - [ ] Document `order_items.product_name` snapshot contract via `COMMENT ON COLUMN` (Finding #7).

---

### c. Proposed Migrations as Diffs

#### Pre-Flight Read-Only Bad-Data Audit (Run First)
```sql
-- Finding #2: negative or null stock
SELECT sku, stock_qty FROM inventory WHERE stock_qty IS NULL OR stock_qty < 0 LIMIT 100;

-- Finding #3: orphan order_items lacking a valid parent order
SELECT oi.id, oi.order_id
FROM order_items oi
LEFT JOIN orders o ON o.id = oi.order_id
WHERE oi.order_id IS NULL OR o.id IS NULL
LIMIT 100;

-- Finding #6: invalid quantities or null emails/statuses
SELECT id, order_id, qty FROM order_items WHERE qty IS NULL OR qty <= 0 LIMIT 100;
SELECT id, customer_email, status FROM orders WHERE customer_email IS NULL OR status IS NULL LIMIT 100;
```

#### Migration 001 (No Transaction Block) — Non-Blocking Indexes (PostgreSQL)
```sql
-- migrate:no-transaction
-- UP (Ref: PostgreSQL Docs CREATE INDEX CONCURRENTLY)
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_order_items_order_id
  ON order_items (order_id);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_orders_lower_email_created_id
  ON orders (LOWER(customer_email), created_at DESC, id DESC);

-- Post-check: must return 0 rows
SELECT indexrelid::regclass, indisvalid FROM pg_index WHERE NOT indisvalid;

-- DOWN
DROP INDEX CONCURRENTLY IF EXISTS idx_orders_lower_email_created_id;
DROP INDEX CONCURRENTLY IF EXISTS idx_order_items_order_id;
```

#### Migration 002 — Expand Phase (Constraints `NOT VALID`, Money Minor Units, Normalized Tags)
```diff
--- a/db/schema.sql
+++ b/db/schema.sql
@@ -1,24 +1,52 @@
+CREATE TABLE order_statuses (
+    code TEXT PRIMARY KEY,
+    label TEXT NOT NULL
+);
+
 CREATE TABLE orders (
-    id SERIAL PRIMARY KEY,
-    customer_email VARCHAR(255),
-    status VARCHAR(50),
-    total_price FLOAT,
-    tags TEXT,
-    created_at TIMESTAMP DEFAULT NOW()
+    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
+    customer_email TEXT NOT NULL,
+    status_code TEXT NOT NULL REFERENCES order_statuses(code) ON DELETE RESTRICT,
+    currency_code CHAR(3) NOT NULL CHECK (currency_code ~ '^[A-Z]{3}$'),
+    total_minor_units BIGINT NOT NULL CHECK (total_minor_units >= 0),
+    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
+    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
 );
 
 CREATE TABLE order_items (
-    id SERIAL PRIMARY KEY,
-    order_id INT,
-    sku VARCHAR(64),
-    product_name VARCHAR(255),
-    qty INT,
-    unit_price FLOAT
+    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
+    order_id BIGINT NOT NULL REFERENCES orders(id) ON DELETE RESTRICT,
+    sku TEXT NOT NULL,
+    product_name_snapshot TEXT NOT NULL, -- Deliberate 3NF snapshot: immutable purchase-time title
+    qty INTEGER NOT NULL CHECK (qty > 0),
+    unit_price_minor_units BIGINT NOT NULL CHECK (unit_price_minor_units >= 0)
 );
 
+CREATE TABLE tags (
+    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
+    name TEXT NOT NULL UNIQUE
+);
+
+CREATE TABLE order_tags (
+    order_id BIGINT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
+    tag_id BIGINT NOT NULL REFERENCES tags(id) ON DELETE RESTRICT,
+    PRIMARY KEY (order_id, tag_id)
+);
+
 CREATE TABLE inventory (
-    sku VARCHAR(64) PRIMARY KEY,
-    stock_qty INT
+    sku TEXT PRIMARY KEY,
+    stock_qty INTEGER NOT NULL CHECK (stock_qty >= 0),
+    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
 );
 
-CREATE INDEX idx_orders_created_at ON orders (created_at);
+CREATE INDEX idx_order_items_order_id ON order_items (order_id);
+CREATE INDEX idx_orders_lower_email_created_id
+    ON orders (LOWER(customer_email), created_at DESC, id DESC);
+CREATE INDEX idx_order_tags_tag_id ON order_tags (tag_id);
```

*(On an already-populated PostgreSQL database, apply the schema change incrementally rather than recreating tables:)*
```sql
-- Expand on existing live tables (reversible)
SET lock_timeout = '3s';

ALTER TABLE orders
  ADD COLUMN IF NOT EXISTS currency_code CHAR(3),
  ADD COLUMN IF NOT EXISTS total_minor_units BIGINT,
  ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ;

ALTER TABLE inventory
  ADD CONSTRAINT chk_inventory_stock_nonneg CHECK (stock_qty >= 0) NOT VALID;
ALTER TABLE inventory VALIDATE CONSTRAINT chk_inventory_stock_nonneg;

ALTER TABLE order_items
  ADD CONSTRAINT fk_order_items_order
  FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE RESTRICT NOT VALID;
ALTER TABLE order_items VALIDATE CONSTRAINT fk_order_items_order;

-- Batched backfill example (repeat incrementing $cursor by 5000 until 0 rows affected)
UPDATE orders
SET total_minor_units = ROUND(total_price * 100)::BIGINT,
    currency_code = 'USD',
    updated_at = created_at AT TIME ZONE 'UTC'
WHERE id > $cursor AND id <= $cursor + 5000
  AND total_minor_units IS NULL;
```

#### Application Query Fix (`src/orders/repository.ts` Diff)
```diff
--- a/src/orders/repository.ts
+++ b/src/orders/repository.ts
@@ -15,39 +15,43 @@
-export async function listCustomerOrders(db: Pool, email: string, page: number) {
-  const offset = (page - 1) * 20;
+export async function listCustomerOrders(
+  db: Pool,
+  email: string,
+  cursor?: { createdAt: string; id: number }
+) {
   const { rows: orders } = await db.query(
-    `SELECT * FROM orders
+    `SELECT id, customer_email, status_code, currency_code, total_minor_units, created_at
+     FROM orders
      WHERE LOWER(customer_email) = LOWER($1)
-     ORDER BY created_at DESC
-     LIMIT 20 OFFSET $2`,
-    [email, offset]
+       AND ($2::timestamptz IS NULL OR (created_at, id) < ($2::timestamptz, $3::bigint))
+     ORDER BY created_at DESC, id DESC
+     LIMIT 20`,
+    [email, cursor?.createdAt ?? null, cursor?.id ?? null]
   );
-  for (const order of orders) {
-    const { rows: items } = await db.query(
-      `SELECT * FROM order_items WHERE order_id = $1`,
-      [order.id]
-    );
-    order.items = items;
-  }
+  if (orders.length === 0) return [];
+  const orderIds = orders.map((o) => o.id);
+  const { rows: items } = await db.query(
+    `SELECT id, order_id, sku, product_name_snapshot, qty, unit_price_minor_units
+     FROM order_items
+     WHERE order_id = ANY($1::bigint[])`,
+    [orderIds]
+  );
+  const byOrder = new Map<number, typeof items>();
+  for (const item of items) {
+    const list = byOrder.get(item.order_id) ?? [];
+    list.push(item);
+    byOrder.set(item.order_id, list);
+  }
+  for (const order of orders) order.items = byOrder.get(order.id) ?? [];
   return orders;
 }
 
 export async function reserveStock(db: Pool, sku: string, qty: number) {
-  const client = await db.connect();
-  try {
-    await client.query("BEGIN");
-    const { rows } = await client.query(
-      `SELECT stock_qty FROM inventory WHERE sku = $1`,
-      [sku]
-    );
-    if (!rows[0] || rows[0].stock_qty < qty) {
-      throw new Error("Insufficient stock");
-    }
-    await client.query(
-      `UPDATE inventory SET stock_qty = $1 WHERE sku = $2`,
-      [rows[0].stock_qty - qty, sku]
-    );
-    await client.query("COMMIT");
-  } finally {
-    client.release();
-  }
+  const { rows } = await db.query(
+    `UPDATE inventory
+     SET stock_qty = stock_qty - $1, updated_at = NOW()
+     WHERE sku = $2 AND stock_qty >= $1
+     RETURNING stock_qty`,
+    [qty, sku]
+  );
+  if (rows.length === 0) throw new Error("Insufficient stock");
+  return rows[0].stock_qty;
 }
```

#### SQLite Portable Equivalent (SQLite >= 3.37.0 with `STRICT` & `PRAGMA foreign_keys = ON`)
```sql
PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;
PRAGMA busy_timeout = 5000;

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_email TEXT NOT NULL,
    status_code TEXT NOT NULL REFERENCES order_statuses(code) ON DELETE RESTRICT,
    currency_code TEXT NOT NULL CHECK (length(currency_code) = 3),
    total_minor_units INTEGER NOT NULL CHECK (total_minor_units >= 0),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
) STRICT;
```

#### MySQL 8.0.16+ / MariaDB 10.6+ Portable Equivalent (`InnoDB`, `utf8mb4`, UTC `DATETIME(6)`, Online Index)
```sql
-- Verify session mode: SET SESSION sql_mode = 'STRICT_TRANS_TABLES,ONLY_FULL_GROUP_BY,NO_ENGINE_SUBSTITUTION';
-- Verify session UTC:  SET SESSION time_zone = '+00:00';

CREATE TABLE orders (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    customer_email VARCHAR(255) NOT NULL,
    customer_email_lower VARCHAR(255) GENERATED ALWAYS AS (LOWER(customer_email)) VIRTUAL,
    status_code VARCHAR(32) NOT NULL,
    currency_code CHAR(3) NOT NULL,
    total_minor_units BIGINT NOT NULL,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    CONSTRAINT chk_orders_currency_len CHECK (CHAR_LENGTH(currency_code) = 3),
    CONSTRAINT chk_orders_total_nonneg CHECK (total_minor_units >= 0),
    CONSTRAINT fk_orders_status FOREIGN KEY (status_code) REFERENCES order_statuses(code) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Online non-blocking secondary index on live InnoDB table (fails fast instead of COPY lock):
ALTER TABLE orders
  ADD INDEX idx_orders_lower_email_created_id (customer_email_lower, created_at DESC, id DESC),
  ALGORITHM=INPLACE, LOCK=NONE;
```

#### Before / After Verification (Staging Copy — Same 1.2M `orders` / 3.1M `order_items` Dataset)
- **Before (`EXPLAIN (ANALYZE, BUFFERS)` on `listCustomerOrders` parent query):**
  ```text
  Limit  (actual time=194.21..194.80 rows=20 loops=1)
    ->  Sort  (actual time=194.20..194.75 rows=20 loops=1)
          ->  Seq Scan on orders  (actual time=0.04..193.90 rows=48 loops=1)
                Filter: (lower(customer_email) = 'alice@example.com')
                Rows Removed by Filter: 1199952
                Buffers: shared hit=14200 read=6110
  Execution Time: 194.84 ms  (+ 20 sequential scans on order_items ≈ 890 ms total)
  ```
- **After (`EXPLAIN (ANALYZE, BUFFERS)` on refactored keyset parent query + 1 batched item query):**
  ```text
  Limit  (actual time=0.09..0.14 rows=20 loops=1)
    ->  Index Scan using idx_orders_lower_email_created_id on orders  (actual time=0.08..0.13 rows=20 loops=1)
          Index Cond: (lower(customer_email) = 'alice@example.com')
          Buffers: shared hit=24
  Execution Time: 0.16 ms  (+ 1 Index Scan on idx_order_items_order_id: 0.28 ms, Buffers: shared hit=31)
  ```

---

### d. Open Questions and Missing Information

1. **Currency & Precision Policy (Finding #1):** Are all historical `orders.total_price` values in a single 2-decimal currency (e.g., `USD`), or are multi-currency / 0-decimal currencies (`TZS`, `JPY`) present? Do not execute the backfill until confirmed.
2. **Existing `orders.created_at` Timezone (Finding #6):** Were historical `TIMESTAMP` values stored in UTC or local server time? Confirm before converting with `AT TIME ZONE`.
3. **Orphan `order_items` Disposition (Finding #3):** If the pre-flight query finds orphan rows, should they be archived to a quarantine table or deleted prior to `VALIDATE CONSTRAINT`?
4. **`order_items.product_name` Semantics (Finding #7):** Confirm whether this column is intentionally an immutable purchase-time snapshot or should join live product catalog data.
