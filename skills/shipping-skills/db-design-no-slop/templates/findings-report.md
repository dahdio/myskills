# Database Design & Performance Audit Report (`db-design-no-slop`)

> **Audit Metadata (Intake Summary — Read-Only)**
> - **Repository / Path:** `<repo path>`
> - **Audit Date:** `<YYYY-MM-DD>`
> - **Database Engine & Version:** `<e.g., PostgreSQL 16.4 / SQLite 3.45.2 / MySQL 8.4.2 (InnoDB, utf8mb4, sql_mode=...) / MariaDB 11.4 / UNKNOWN — see Part d>`
> - **Schema & Migration Sources Inspected:** `<exact paths>`
> - **Query / ORM Call Sites Inspected:** `<exact paths>`
> - **Row Counts / Volume Evidence:** `<non-prod counts, pg_class.reltuples, information_schema.TABLES.TABLE_ROWS, or UNKNOWN — see Part d>`
> - **Execution Mode:** Read-only audit (zero DDL, DML, or migrations executed against any real database; zero `EXPLAIN ANALYZE` / MariaDB `ANALYZE <query>` run against production).

---

## a. Findings Table

| # | Severity | Area | Finding | Principle and Reference | Evidence (`file:line` or Plan Excerpt) | Fix | Migration Risk |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `critical` | Design | `<Specific defect observed>` | `<Rule ID — Approved Reference, Chapter/Section>` | `<path/to/file.sql:42>` | `<Concrete schema/query fix>` | `high` (`<lock/data impact>`) |
| 2 | `high` | Performance | `<Specific query/index defect>` | `<Rule ID — Approved Reference, Chapter/Section>` | `<path/to/repo.ts:88` + `EXPLAIN excerpt>` | `<Concrete index/query fix + before/after or unverified note>` | `low` (`CREATE INDEX CONCURRENTLY`) |

*Allowed Severities: `critical`, `high`, `medium`, `low`.*
*Allowed Areas: `Design`, `Antipattern`, `Performance`, `Transactions`, `Portability`, `Migration`.*

---

## b. Prioritized Action Plan

Group fixes by priority and safety, clearly separating zero-downtime steps from changes needing business-rule approval or expand-migrate-contract staging:

1. **P0 — Critical (Integrity, Financial Precision, Security, or Data-Loss Risk)**
   - [ ] Finding `#<n>`: `<Action summary, prerequisite bad-data check, and approval gate>`
2. **P1 — High (Query Performance, Concurrency/Locks, Portability Traps)**
   - [ ] Finding `#<n>`: `<Action summary + required non-prod EXPLAIN verification>`
3. **P2 — Medium (Normalization, Antipattern Remediation, Missing Constraints)**
   - [ ] Finding `#<n>`: `<Action summary via expand-migrate-contract>`
4. **P3 — Low (Audit Columns, Naming/Consistency, Views, Cleanup)**
   - [ ] Finding `#<n>`: `<Action summary>`

---

## c. Proposed Migrations as Diffs

> **Guardrail:** None of the SQL or code changes below have been executed against any real database. Review pre-flight bad-data queries and approve before applying.

### Pre-Flight Read-Only Data Integrity Checks (Run Before Any Constraint Migration)
```sql
-- Finding #<n>: detect existing rows violating proposed <CONSTRAINT>
SELECT id, <columns>
FROM <table_name>
WHERE <violation_predicate>
LIMIT 100;
```

### Phase 1: Expand (Safe, Additive, Reversible)
```diff
--- a/<path/to/schema_or_migration>
+++ b/<path/to/schema_or_migration>
@@ -1,5 +1,12 @@
-- Include exact SQL / ORM schema diff here
-- For live PostgreSQL indexes, use CREATE INDEX CONCURRENTLY outside a transaction block
-- For PostgreSQL CHECK / FK constraints on existing tables, add NOT VALID then VALIDATE CONSTRAINT
```

**Rollback (`DOWN`):**
```sql
-- Exact reversible rollback statement(s)
```

### Phase 2: Migrate (Dual-Write & Batched Backfill)
```sql
-- Batched keyset backfill template (repeat by PK cursor until 0 rows updated)
-- Ref: Ambler & Sadalage Ch. 4; PostgreSQL Docs Ch. 13.3 & Ch. 25
UPDATE <table_name>
SET <new_col> = <expression>
WHERE id > $last_id
  AND id <= $last_id + 1000
  AND <new_col> IS NULL;
```

### Phase 3: Contract (Only After Old Code Is Retired & Backup Verified)
```sql
-- Drop legacy column/index only after transition period and verified backup
```

### Before / After Measurement Evidence (Performance Findings)
- **Dataset:** `<non-production snapshot description / row counts, or "No non-production DB with representative data available — marked as unverified plan hypothesis">`
- **Before (`EXPLAIN (ANALYZE, BUFFERS)` / `EXPLAIN QUERY PLAN` / `EXPLAIN ANALYZE` / `ANALYZE FORMAT=JSON`):**
  ```text
  <verbatim plan excerpt>
  ```
- **After (same non-production dataset):**
  ```text
  <verbatim plan excerpt>
  ```

---

## d. Open Questions and Missing Information

List every missing fact that prevented an assumption-free ruling (engine version, row counts, hot query traffic, business rules):

1. **Engine, Version & Runtime Config:** `<Confirmed or missing? For MySQL/MariaDB include storage engine, sql_mode, charset/collation.>`
2. **Data Volume & Growth:** `<Confirmed table row counts or missing?>`
3. **Business Rules Needed Before Migration:**
   - `<e.g., Should deleting a customer be RESTRICTed or anonymized when orders exist?>`
   - `<e.g., Are email addresses globally unique or scoped per tenant/active non-deleted rows?>`
   - `<e.g., What currency precision / minor unit applies (2 decimals vs 0-decimal currencies like TZS/JPY)?>`
4. **Unverified Runtime Checks:**
   - `<e.g., No non-production DB copy was available to execute EXPLAIN (ANALYZE, BUFFERS); performance findings require benchmarking on staging data before shipping.>`
