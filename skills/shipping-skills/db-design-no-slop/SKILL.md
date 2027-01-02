---
name: db-design-no-slop
description: >-
  Review, design, and optimize relational databases (PostgreSQL, SQLite, MySQL, and
  MariaDB) with principle-backed evidence, antipattern detection, EXPLAIN plan analysis,
  transaction isolation verification, cross-engine portability checks, and
  expand-migrate-contract migration diffs. Use during schema reviews, slow query
  investigations, new feature modeling, migration planning, or when tests fail on DB errors.
---

# Relational Database Design & Performance Skill (`db-design-no-slop`)

Audit, design, and optimize **PostgreSQL, SQLite, MySQL (8.0/8.4), and MariaDB (10.6+/11.x)** databases using verifiable evidence from schema files, ORM models, raw SQL, and query plans. Every rule below cites an approved reference and states **what to check**, **how to detect it**, and **what a correct result looks like**.

**Scope boundary:** This skill covers schema design, integrity, indexing, query performance, transactions, and migrations only. Payment and subscription lifecycles belong to `ship-product-no-slop`, and webhook deduplication or distributed race conditions belong to `idempotency-no-slop` (invoke those skills instead of duplicating their rules here).

**Supporting files:**
- Design review tick-box checklist: [checklists/design-review.md](./checklists/design-review.md)
- Performance review tick-box checklist: [checklists/performance-review.md](./checklists/performance-review.md)
- Standardized 4-part report template: [templates/findings-report.md](./templates/findings-report.md)
- Worked example (flawed schema -> findings -> corrected schema & migration): [examples/01-flawed-schema-to-migration.md](./examples/01-flawed-schema-to-migration.md)
- Approved references & rule-to-source matrix: [REFERENCES.md](./REFERENCES.md)

---

## 1. When to Use

Load this skill whenever any of the following triggers occur:
- **Schema review:** Auditing an existing database before launch, major release, or team handoff.
- **Slow query:** Diagnosing high latency, timeouts, sequential/full-table scans, or lock contention.
- **New feature modeling:** Designing new tables, relationships, constraints, or views from domain requirements.
- **Migration planning:** Reviewing DDL changes, backfills, constraint additions, or index builds for safety and reversibility.
- **Tests failing on DB errors:** Investigating constraint violations, foreign-key failures, aborted PostgreSQL transactions (`SQLSTATE 25P02`), InnoDB deadlocks (`ERROR 1213` / `SQLSTATE 40001`), SQLite `SQLITE_BUSY` locking errors, or cross-engine portability mismatches.

---

## 2. Intake (Read-Only)

Perform intake strictly read-only before proposing any design or migration change. Collect and record concrete file paths and versions:

1. **Locate schema & migration sources:** Find SQL migrations (`migrations/`, `prisma/migrations/`, `alembic/`, `drizzle/`, `supabase/migrations/`, `db/migrate/`, `schema.sql`), ORM/model definitions, seed scripts, and database connection/pool initialization files. *(Ref: Hernandez, Ch. 4 "Analyzing the Current Database"; Ambler & Sadalage, Ch. 1 "Evolutionary Database Development".)*
2. **Locate query call sites:** Search application code for raw SQL, query builders, ORM finders, repositories, loops invoking queries, and explicit transaction blocks (`BEGIN`, `START TRANSACTION`, `COMMIT`, `ROLLBACK`, `SAVEPOINT`, `$transaction`). *(Ref: Winand, Ch. 1 "Anatomy of an Index" & Ch. 4 "The Join Operation"; Fontaine, "SQL Toolbox".)*
3. **Identify engine, exact version, and runtime mode:** Read `docker-compose.yml`, IaC, lockfiles, runtime config, or run read-only version checks only if a non-production database is already accessible:
   - **PostgreSQL:** `SELECT version();` *(Ref: Official PostgreSQL Docs, Ch. 9 "System Information Functions".)*
   - **SQLite:** `SELECT sqlite_version();` *(Ref: Official SQLite Docs, "Core Functions: sqlite_version()".)*
   - **MySQL / MariaDB:** `SELECT VERSION();`, `SELECT @@sql_mode;`, `SELECT @@character_set_database, @@collation_database;`, and check table storage engines (`information_schema.TABLES.ENGINE` — flag any non-`InnoDB` table such as `MyISAM`, which lacks transactions and ignores `FOREIGN KEY` constraints). *(Ref: Official MySQL Docs, Ch. 7.1.11 "Server SQL Modes" & Ch. 17 "The InnoDB Storage Engine"; Official MariaDB Docs, "SQL_MODE" & "Storage Engines".)*
4. **Capture rough row counts and table sizes (non-production or catalog estimates only):**
   - **PostgreSQL:** `pg_class.reltuples` / `pg_stat_user_tables.n_live_tup` (avoid `SELECT COUNT(*)` on huge production tables). *(Ref: Official PostgreSQL Docs, Ch. 28 & Ch. 53.)*
   - **SQLite:** inspect table counts only on a local/staging copy or `sqlite_stat1`. *(Ref: Official SQLite Docs, "The sqlite_stat1 Table".)*
   - **MySQL / MariaDB:** `information_schema.TABLES` (`TABLE_ROWS`, `DATA_LENGTH`, `INDEX_LENGTH` — approximate estimates for InnoDB without full scans). *(Ref: Official MySQL Docs, Ch. 28.3.38 "The INFORMATION_SCHEMA TABLES Table"; Official MariaDB Docs, "Information Schema TABLES Table".)*
5. **Identify the hottest queries:** Inspect `pg_stat_statements` (PostgreSQL), `performance_schema.events_statements_summary_by_digest` or `sys.statement_analysis` (MySQL/MariaDB), ORM query logs, critical API endpoints, list/search endpoints, and scheduled jobs. *(Ref: Official PostgreSQL Docs, Appendix F; Official MySQL Docs, Ch. 29 "Performance Schema" & Ch. 30 "MySQL sys Schema"; Winand, Ch. 3.)*
6. **Missing-information rule (mandatory):** If engine version, storage engine / `sql_mode`, rough row counts/growth rate, or a domain business rule (e.g., cascade vs. restrict delete policy, uniqueness scope, currency precision, retention window) cannot be determined from the repo, **flag it explicitly in Part d (Open Questions and Missing Information) and ask—never assume.** *(Ref: Hernandez, Ch. 5 "Establishing Table Structures" & Ch. 11 "Business Rules".)*

---

## 3. Design Review (Hernandez, Codd, Fontaine, Official Docs)

Run [checklists/design-review.md](./checklists/design-review.md) against every table and view in scope.

### 3.1 Mission, Subject Purity, and Views
- **Rule D-01 — One subject per table** *(Hernandez, Ch. 4–5 "Mission Statement & Objectives" / "Preliminary Table List"; Codd, 1970 "A Relational Model of Data")*:
  - **What to check:** Every base table represents exactly one entity/subject or one explicit associative (join) relationship, with a clear, non-redundant purpose.
  - **How to detect:** Inspect columns per table for unrelated entity groups (e.g., `orders` storing full customer profile, shipping carrier catalog, and invoice PDF metadata in one table) or nullable column clusters populated only for certain `type` values.
  - **Correct result:** Each table models one distinct subject (or M:N bridge) with a concise table purpose comment or schema doc; unrelated subjects live in separate tables linked by foreign keys.
- **Rule D-02 — Views for derived or role-scoped projections** *(Hernandez, Ch. 12 "Views"; Official PostgreSQL, SQLite, MySQL & MariaDB Docs, "CREATE VIEW")*:
  - **What to check:** Repeated multi-table read projections or access-scoped subsets are represented as views rather than duplicating derived columns across base tables.
  - **How to detect:** Search for duplicated computed/summary columns updated by ad-hoc app code or copy-pasted multi-table `JOIN` queries across multiple services.
  - **Correct result:** Derived read shapes use views (or documented materialized views on PostgreSQL with explicit refresh cadence), leaving base tables normalized.

### 3.2 Keys and Relationships
- **Rule D-03 — Every base table has an explicit primary key** *(Hernandez, Ch. 8 "Keys"; Codd, 1970 Entity Integrity; Official MySQL Docs, Ch. 17.6.2.1 "Clustered and Secondary Indexes")*:
  - **What to check:** Every table (including M:N join tables) declares a `PRIMARY KEY` that is unique, non-null, and stable. On MySQL/MariaDB InnoDB, omitting a PK forces a hidden 6-byte `GEN_CLUST_INDEX` and breaks replication/online tools.
  - **How to detect:** Scan `CREATE TABLE` statements and ORM schemas for missing `PRIMARY KEY` clauses or join tables relying solely on non-unique indexes.
  - **Correct result:** Every table has an explicit `PRIMARY KEY`; join tables use either a composite PK `(left_id, right_id)` or a surrogate PK paired with `UNIQUE (left_id, right_id)`.
- **Rule D-04 — Deliberate natural vs. surrogate key choice (and InnoDB clustered PK physics)** *(Hernandez, Ch. 8 "Keys: Artificial Primary Keys"; Fontaine, "Data Types: Primary Keys"; Winand, Ch. 5 "Clustering Data: Index-Organized Tables"; Official MySQL Docs, Ch. 17.6.2.1)*:
  - **What to check:** Natural keys are used only when truly immutable, compact, and universally present (e.g., ISO 4217 currency code); otherwise use a surrogate key (`BIGINT GENERATED ALWAYS AS IDENTITY` / `UUID` on PostgreSQL; `INTEGER PRIMARY KEY` on SQLite; monotonic `BIGINT UNSIGNED AUTO_INCREMENT` or binary time-ordered `BINARY(16)` on MySQL/MariaDB InnoDB) AND still enforce a `UNIQUE` constraint on the business natural key. On InnoDB, **every secondary index embeds the full PK**, so wide random `CHAR(36)` UUIDv4 PKs cause random page splits and bloat every secondary index.
  - **How to detect:** Look for mutable columns (`email`, `slug`, `phone`, `name`) used as `PRIMARY KEY` referenced by FKs; look for `CHAR(36)` / `VARCHAR(36)` random UUID PKs on InnoDB tables with multiple secondary indexes; look for surrogate-keyed tables lacking `UNIQUE` on their real business identifier.
  - **Correct result:** Foreign keys never reference mutable natural keys; surrogate-keyed tables enforce uniqueness of natural business identifiers via `UNIQUE` constraints; InnoDB tables use narrow monotonic PKs (`BIGINT` or ordered `BINARY(16)`).
- **Rule D-05 — Foreign keys with explicit `ON DELETE` rules** *(Hernandez, Ch. 10 "Table Relationships: Deletion Rule"; Official PostgreSQL Docs Ch. 5.4.5; Official SQLite Docs "Foreign Key Support"; Official MySQL Docs Ch. 15.1.20.5 "FOREIGN KEY Constraints"; Official MariaDB Docs "Foreign Keys")*:
  - **What to check:** Every cross-table reference declares a DB-enforced `FOREIGN KEY` constraint with an explicit `ON DELETE` action (`RESTRICT`, `NO ACTION`, `CASCADE`, or `SET NULL`) matching the domain business rule. On MySQL/MariaDB, confirm both parent and child tables use `ENGINE=InnoDB` (MyISAM silently parses and ignores `FOREIGN KEY`!).
  - **How to detect:** Grep for `*_id` columns lacking `REFERENCES ...`, `REFERENCES` clauses omitting `ON DELETE`, `ON DELETE CASCADE` applied to financial/audit records, or MySQL/MariaDB tables using `ENGINE=MyISAM`.
  - **Correct result:** Every relationship uses a DB-enforced `FOREIGN KEY` (on `InnoDB` for MySQL/MariaDB; with `PRAGMA foreign_keys = ON` for SQLite) and an explicit `ON DELETE` policy aligned with business rules.

### 3.3 Domain Integrity, Constraints, and Normalization
- **Rule D-06 — `NOT NULL`, `CHECK`, and `UNIQUE` constraints enforce business rules** *(Hernandez, Ch. 7 "Field Specifications" & Ch. 11 "Business Rules"; Fontaine, "Constraints"; Official PostgreSQL, SQLite, MySQL [Ch. 15.1.20.6] & MariaDB ["CONSTRAINT"] Docs)*:
  - **What to check:** Required fields are `NOT NULL`; bounded numbers, states, and ranges have `CHECK` constraints (e.g., `quantity > 0`, `ends_at > starts_at`); unique business invariants have `UNIQUE` constraints. Verify engine enforcement version: **MySQL only enforces `CHECK` constraints from 8.0.16+** (earlier versions parsed and silently ignored them); **MariaDB enforces `CHECK` from 10.2.1+**.
  - **How to detect:** Inspect `CREATE TABLE` definitions where non-PK columns default to nullable, validation lives only in frontend/ORM code, or MySQL < 8.0.16 relies on unenforced `CHECK` clauses.
  - **Correct result:** All mandatory attributes are `NOT NULL`, domain ranges and state invariants are enforced by `CHECK` on supporting engine versions, and uniqueness invariants are enforced by `UNIQUE` constraints/indexes.
- **Rule D-07 — Normal forms 1NF, 2NF, 3NF, BCNF** *(Codd, 1970 & 1972 "Further Normalization"; Boyce & Codd, 1974; Hernandez, Ch. 6–7 & Ch. 13 "Final Integrity Review")*:
  - **What to check:**
    - **1NF:** Atomic values per column, no repeating column groups (`tag1, tag2, tag3`) or delimited lists (`'a,b,c'`).
    - **2NF:** No non-key attribute depends on only part of a composite primary key.
    - **3NF:** No non-key attribute depends transitively on another non-key attribute without documented snapshotting semantics.
    - **BCNF:** Every determinant in a table is a candidate key.
  - **How to detect:** Check composite-key tables for partial key dependencies; check tables for repeated group columns, CSV strings, MySQL `SET(...)` columns used as joinable lists, or duplicated reference attributes updated in multiple places.
  - **Correct result:** All base tables satisfy at least 3NF/BCNF unless explicitly exempted under Rule D-08.
- **Rule D-08 — Deliberate denormalization must be documented** *(Hernandez, Ch. 13 "Reviewing Data Integrity"; Ambler & Sadalage, Ch. 6 "Structural Refactorings")*:
  - **What to check:** Any intentional violation of 3NF (e.g., immutable invoice line price snapshots, pre-aggregated counters) has a written rationale, source-of-truth declaration, and consistency mechanism (trigger, generated column, transactional update, or scheduled reconciliation).
  - **How to detect:** Identify duplicated/derived columns (`order_total_cents`, `comment_count`, `customer_name_snapshot`) with no schema comment, ADR, or consistency guarantee.
  - **Correct result:** Every denormalized column has an inline schema comment or migration note stating why it exists, whether it is an immutable point-in-time snapshot or maintained cache, and how consistency is enforced.

### 3.4 Types, Money, Time, Charset, Lookups, and Auditability
- **Rule D-09 — Money stored as integer minor units or exact `NUMERIC`/`DECIMAL`, never `FLOAT`/`REAL`/`DOUBLE`** *(Karwin, Ch. 10 "Rounding Errors"; Fontaine, "Data Types: Numbers"; Official PostgreSQL Docs Ch. 8.1; Official SQLite Docs "Datatypes"; Official MySQL Docs Ch. 13.1.3 "Fixed-Point Types"; Official MariaDB Docs "DECIMAL")*:
  - **What to check:** Monetary amounts, tax rates, discounts, and financial balances use `BIGINT`/`INTEGER` minor units (with an explicit ISO 4217 currency column) or exact fixed-precision `NUMERIC(p, s)` / `DECIMAL(p, s)` (PostgreSQL, MySQL, MariaDB)—never `REAL`, `FLOAT`, or `DOUBLE` (and never PostgreSQL's locale-dependent `money`). On SQLite, prefer integer minor units (`INTEGER` in a `STRICT` table) because SQLite's `NUMERIC` affinity falls back to binary `REAL` for non-integers.
  - **How to detect:** Grep schema/ORM files for `FLOAT`, `REAL`, `DOUBLE`, `MONEY` on columns named `price`, `amount`, `total`, `cost`, `fee`, `tax`, `balance`, `rate`.
  - **Correct result:** PostgreSQL/MySQL/MariaDB use `BIGINT` minor units or `NUMERIC(p, s)`/`DECIMAL(p, s)` paired with a currency column; SQLite uses `INTEGER` minor units with `CHECK` constraints.
- **Rule D-10 — Timestamps, time zones, and Year-2038 safety** *(Fontaine, "Data Types: Date/Time"; Official PostgreSQL Docs Ch. 8.5; Official SQLite Docs "Date And Time Functions"; Official MySQL Docs Ch. 13.2.2 "The DATE, DATETIME, and TIMESTAMP Types"; Official MariaDB Docs "DATETIME" & "TIMESTAMP")*:
  - **What to check:**
    - **PostgreSQL:** Use `TIMESTAMPTZ` (`TIMESTAMP WITH TIME ZONE`) for instants—never `TIMESTAMP WITHOUT TIME ZONE`.
    - **SQLite:** Enforce one canonical UTC ISO-8601 text (`YYYY-MM-DDTHH:MM:SS.SSSZ`) or Unix epoch integer across all writers.
    - **MySQL / MariaDB:** Beware that `TIMESTAMP` is limited to **2038-01-19 03:14:07 UTC** on 32-bit storage (including MySQL 8.x and MariaDB on 32-bit/standard `TIMESTAMP` — MariaDB extended 64-bit timestamps only on 64-bit platforms from 11.5+). For future dates (expiries, contracts, schedules, birthdays), use `DATETIME(6)` stored strictly in **UTC** (enforce session `time_zone = '+00:00'`), never mixing local server timezones.
  - **How to detect:** Scan Postgres DDL for bare `TIMESTAMP`; scan SQLite DDL for mixed `CURRENT_TIMESTAMP` and `.toISOString()`; scan MySQL/MariaDB DDL for `TIMESTAMP` on far-future columns (`expires_at`, `ends_at`, `birth_date`, `paid_until`) or missing UTC session timezone discipline.
  - **Correct result:** Unambiguous UTC instants with zero 2038 overflow risk and consistent format across all writers.
- **Rule D-11 — Lookup tables vs. enums & character set discipline (`utf8mb4`)** *(Karwin, Ch. 11 "31 Flavors"; Fontaine, "Data Types: Enums"; Official PostgreSQL Docs Ch. 8.7; Official MySQL Docs Ch. 12.9 "Unicode Support" & Ch. 13.3.5 "The ENUM Type"; Official MariaDB Docs "Supported Character Sets and Collations")*:
  - **What to check:**
    - Volatile or metadata-bearing sets (statuses with descriptions/sort order, plans, roles, categories) use reference/lookup tables with FKs. Reserve `ENUM` / `CHECK IN (...)` only for small, truly static sets (in MySQL/MariaDB, altering non-trailing `ENUM` members rebuilds the table, and non-strict `sql_mode` maps invalid `ENUM` values to `''` index 0!).
    - On **MySQL / MariaDB**, every database, table, and text column MUST use **`utf8mb4`** (never legacy 3-byte `utf8` / `utf8mb3`, which silently truncates or rejects emojis and 4-byte UTF-8 characters).
  - **How to detect:** Find `CREATE TYPE ... AS ENUM`, MySQL/MariaDB `ENUM(...)` on volatile business domains, or `CHARSET=utf8` / `utf8mb3` / `latin1` in DDL or connection configs.
  - **Correct result:** Volatile domains use lookup tables with FKs; MySQL/MariaDB schemas and connections enforce `utf8mb4` + consistent collation (e.g., `utf8mb4_0900_ai_ci` on MySQL 8.0+ / `utf8mb4_unicode_ci` or `utf8mb4_uca1400_ai_ci` on MariaDB).
- **Rule D-12 — Audit columns and final integrity review** *(Hernandez, Ch. 7 "Field Specifications" & Ch. 13 "Final Integrity Review"; Ambler & Sadalage, Ch. 7 "Data Quality Refactorings")*:
  - **What to check:** Mutable core tables include `created_at` (non-null, server default) and `updated_at` (maintained consistently via trigger, MySQL/MariaDB `ON UPDATE CURRENT_TIMESTAMP`, or guaranteed write path). Confirm soft-delete columns (`deleted_at`) do not break `UNIQUE` constraints (use partial unique index `WHERE deleted_at IS NULL` on PostgreSQL/SQLite; on MySQL/MariaDB—which lack filtered partial indexes—use a generated column `active_key GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN email END) VIRTUAL` with `UNIQUE (active_key)`, since SQL `UNIQUE` permits multiple `NULL`s).
  - **How to detect:** Check core entity tables for missing `created_at`/`updated_at`, or `UNIQUE(email)` blocking re-registration after soft delete.
  - **Correct result:** Core tables have non-null UTC `created_at` and consistently updated `updated_at`; soft-delete tables enforce active-row uniqueness safely for the target engine.

---

## 4. Antipattern Scan (Bill Karwin, *SQL Antipatterns*)

Inspect schema files, migrations, ORM models, and SQL queries for each Karwin antipattern below. Report only confirmed matches with exact `file:line` evidence.

| ID | Antipattern (Karwin Chapter) | How to Detect in Schema / Code | Correct Result / Fix |
| :--- | :--- | :--- | :--- |
| **A-01** | **Jaywalking** (Ch. 2) | Comma/pipe-separated IDs or tags in `TEXT`/`VARCHAR` (`tags = '1,4,9'`), MySQL `SET(...)` used for relational entities, or queries using `LIKE '%,4,%'` / `FIND_IN_SET` / `string_to_array`. | Normalize into an intersection (join) table `(entity_id, tag_id)` with composite PK and FKs. |
| **A-02** | **Naive Trees** (Ch. 3) | Only `parent_id` used to query arbitrarily deep hierarchies via recursive app loops (N+1) without `WITH RECURSIVE` (Postgres, SQLite 3.8.3+, MySQL 8.0+, MariaDB 10.2.2+) or a Closure Table. | Use bounded `WITH RECURSIVE` CTE for modest trees, or add a Closure Table for frequent subtree/ancestor queries. |
| **A-03** | **ID Required** (Ch. 4) | Blindly adding a meaningless `id` column to every M:N join table without `UNIQUE (a_id, b_id)` (allowing duplicate pairs) or to small immutable natural-key lookup tables. | Use composite PK `(a_id, b_id)` on pure join tables (or add `UNIQUE (a_id, b_id)` if an ORM mandates a single-column PK). |
| **A-04** | **Keyless Entry** (Ch. 5) | `*_id` columns with no `FOREIGN KEY`; SQLite connections without `PRAGMA foreign_keys = ON`; MySQL/MariaDB tables using `ENGINE=MyISAM`. | Declare `FOREIGN KEY` constraints with explicit `ON DELETE` rules, enable `PRAGMA foreign_keys = ON` (SQLite), and require `ENGINE=InnoDB` (MySQL/MariaDB). |
| **A-05** | **Entity-Attribute-Value (EAV)** (Ch. 6) | Generic `(entity_id, attr_name, attr_value)` table used for core structured attributes, forcing untyped text storage and multi-self-join reconstruction queries. | Model fixed core attributes as typed columns; use `JSONB` (Postgres) / `JSON` (MySQL/MariaDB/SQLite) only for truly variable semi-structured metadata. |
| **A-06** | **Polymorphic Associations** (Ch. 7) | Pair of `(commentable_type, commentable_id)` columns that cannot declare a real `FOREIGN KEY` constraint. | Replace with reverse intersection tables or a shared supertype parent table referenced by FK. |
| **A-07** | **Multicolumn Attributes** (Ch. 8) | Numbered repeating columns (`phone1, phone2, phone3`, `image_url_1..5`) requiring `OR` chains across columns. | Move repeating attributes into a dependent child table with a FK to the parent. |
| **A-08** | **Metadata Tribbles** (Ch. 9) | Splitting identical entities into separate tables per year/tenant/month (`orders_2025`, `orders_2026`, `tenant_42_items`). | Store in one unified table with a discriminator column (`fiscal_year`, `tenant_id`), using native declarative partitioning only when volume justifies it. |
| **A-09** | **Rounding Errors** (Ch. 10) | `FLOAT`/`REAL`/`DOUBLE` columns used for currency, exact decimal quantities, or equality comparisons (`WHERE amount = 19.99`). | Use exact `NUMERIC(p, s)` / `DECIMAL(p, s)` or `BIGINT`/`INTEGER` minor units. |
| **A-10** | **31 Flavors** (Ch. 11) | Hard-coded `ENUM` or giant `CHECK (... IN (...))` for volatile business vocabularies requiring DDL migrations on every change. | Use a lookup table referenced by `FOREIGN KEY`. |
| **A-11** | **Phantom Files** (Ch. 12) | File paths in DB without transactional deletion/reconciliation lifecycle, or huge multi-MB blobs directly in hot OLTP rows. | Store object-storage keys + hash/size metadata with explicit cleanup lifecycle (or isolate blobs in a dedicated child table). |
| **A-12** | **Index Shotgun** (Ch. 13) | Zero indexes on FKs/filters OR blindly indexing every column individually without matching query predicates, harming writes and bloat. | Design targeted composite, partial (where supported), and covering indexes backed by `EXPLAIN` plans (Section 5). |
| **A-13** | **Fear of the Unknown** (Ch. 14) | Sentinel values (`'N/A'`, `''`, `0`, `'0000-00-00'`, `'9999-12-31'`) used instead of `NULL`, OR `col = NULL` / `NOT IN (nullable subquery)`. | Use SQL `NULL` with `IS NULL` / `IS NOT NULL` / `IS DISTINCT FROM` (Postgres) / `IS` (SQLite) / `<=>` (MySQL/MariaDB), and `NOT EXISTS` instead of nullable `NOT IN`. |
| **A-14** | **Ambiguous Groups** (Ch. 15) | Selecting non-aggregated columns not in `GROUP BY` (SQLite and MySQL/MariaDB without `ONLY_FULL_GROUP_BY` silently return an arbitrary row!). | Include every non-aggregated select column in `GROUP BY`, enable `ONLY_FULL_GROUP_BY` in MySQL/MariaDB, or use window functions (`ROW_NUMBER() OVER (...)`) / `DISTINCT ON` (Postgres). |
| **A-15** | **Random Selection** (Ch. 16) | `ORDER BY RANDOM() LIMIT N` (Postgres/SQLite) or `ORDER BY RAND() LIMIT N` (MySQL/MariaDB) on large tables. | Use key/offset sampling, `TABLESAMPLE` (Postgres), or precomputed indexed random keys. |
| **A-16** | **Poor Man's Search Engine** (Ch. 17) | Leading-wildcard `LIKE '%term%'` / `ILIKE '%term%'` on large tables without full-text or trigram indexing. | Use PostgreSQL `tsvector` / `pg_trgm` GIN, SQLite `FTS5`, or MySQL/MariaDB `FULLTEXT` index with `MATCH (...) AGAINST (...)`. |
| **A-17** | **Spaghetti Query** (Ch. 18) | Monolithic query joining unrelated 1:N branches causing Cartesian inflation patched with `SELECT DISTINCT`. | Pre-aggregate unrelated 1:N branches in CTEs/derived tables to the join grain before joining, or split into focused queries. |
| **A-18** | **Implicit Columns** (Ch. 19) | `SELECT *` in application queries or `INSERT INTO t VALUES (...)` without an explicit column list. | Enumerate explicit columns in every `SELECT` and `INSERT`. |
| **A-19** | **SQL Injection** (Ch. 21) | String interpolation/concatenation inside SQL statements, `ORDER BY`, or dynamic table/column clauses. | Use bound parameters (`$1` / `?`) for all values, and strict server-side allowlists for dynamic identifiers. |
| **A-20** | **Pseudokey Neat-Freak** (Ch. 22) | Reusing deleted PK IDs or renumbering surrogate keys to fill gaps. | Treat surrogate keys as opaque, monotonic, never-reused identifiers; gaps are normal. |
| **A-21** | **See No Evil** (Ch. 23) | Swallowing DB errors in `catch` blocks, ignoring affected row counts, or running MySQL/MariaDB without strict `sql_mode` (silently truncating invalid data into warnings). | Inspect and propagate DB error codes explicitly; enable `STRICT_TRANS_TABLES` / `STRICT_ALL_TABLES` in MySQL/MariaDB. |
| **A-22** | **Diplomatic Immunity** (Ch. 24) | Ad-hoc manual schema edits directly in staging/prod with no versioned migration, tests, or review. | Keep every schema change in version-controlled, reviewable migrations applied identically across all environments. |

---

## 5. Performance Review (Winand, Official Engine Docs, Fontaine)

Run [checklists/performance-review.md](./checklists/performance-review.md) on the hottest queries identified in Intake. Never claim a performance improvement without before-and-after plan and timing evidence on the same dataset.

- **Rule P-01 — Collect real execution plans** *(Winand, Ch. 1 & Appendix; Official PostgreSQL Docs Ch. 14.1; Official SQLite Docs "EXPLAIN QUERY PLAN"; Official MySQL Docs Ch. 10.8.2 "EXPLAIN Output Format"; Official MariaDB Docs "ANALYZE Statement")*:
  - **What to check:** Every critical or slow query has an inspected execution plan.
  - **How to detect:**
    - **PostgreSQL:** `EXPLAIN (ANALYZE, BUFFERS) <query>;` on a **non-production copy** (plain `EXPLAIN` only on production). Check `Seq Scan`, `actual rows` vs `estimated rows`, and `shared hit/read` buffers.
    - **SQLite:** `EXPLAIN QUERY PLAN <query>;` (non-executing). Flag `SCAN` and `USE TEMP B-TREE`.
    - **MySQL:** `EXPLAIN ANALYZE <query>;` (MySQL 8.0.18+) or `EXPLAIN FORMAT=TREE <query>;` on a **non-production copy** (plain `EXPLAIN` / `EXPLAIN FORMAT=JSON` only on production). Flag `type=ALL` (full table scan), `Using filesort`, `Using temporary`, and large `rows` / `filtered` mismatch.
    - **MariaDB:** `ANALYZE FORMAT=JSON <query>;` on a **non-production copy** (plain `EXPLAIN` / `EXPLAIN FORMAT=JSON` only on production — MariaDB `ANALYZE <query>` executes the query!).
  - **Correct result:** Hot queries use selective index scans (`Index Scan` / `Index Only Scan` on Postgres; `SEARCH ... USING INDEX` on SQLite; `ref`/`eq_ref`/`range` + `Using index` on MySQL/MariaDB) with accurate planner row estimates (run `ANALYZE` / `ANALYZE TABLE` if statistics are stale).
- **Rule P-02 — Composite index column order (equality before range, leftmost prefix)** *(Winand, Ch. 2 "Concatenated Indexes"; Official PostgreSQL Ch. 11.3, SQLite "Query Planning", MySQL Ch. 10.3.6 "Multiple-Column Indexes", MariaDB "Index Optimization" Docs)*:
  - **What to check:** Multi-column B-tree indexes place equality (`=`) predicates first, followed by the range (`<`, `<=`, `>`, `>=`, `BETWEEN`) or `ORDER BY` column, matching the leftmost prefix. Note: descending index key order is honored in Postgres, SQLite, MySQL 8.0+, and MariaDB 10.8+ (ignored in older MySQL/MariaDB versions).
  - **How to detect:** Compare `WHERE` + `ORDER BY` clauses against `CREATE INDEX` column lists; check for `Filter:` (Postgres), `USE TEMP B-TREE` (SQLite), or `Using where; Using filesort` (MySQL/MariaDB).
  - **Correct result:** Index key order matches `(equality_cols..., range_or_sort_col)`, eliminating post-index filtering and external sorts.
- **Rule P-03 — Covering and partial indexes** *(Winand, Ch. 2 & Ch. 5; Official PostgreSQL Ch. 11.8–11.9, SQLite, MySQL Ch. 10.3.1, MariaDB Docs)*:
  - **What to check:**
    - **Covering indexes:** Hot lookups achieve index-only scans (`INCLUDE (payload_cols)` on PostgreSQL 11+; trailing index columns on SQLite, MySQL, and MariaDB — remembering InnoDB secondary indexes automatically include PK columns).
    - **Partial indexes:** Queries targeting a small active slice (`WHERE status = 'open'` / `WHERE deleted_at IS NULL`) use `CREATE INDEX ... WHERE ...` on PostgreSQL and SQLite. Because **MySQL and MariaDB do not support partial (`WHERE`) indexes**, model selective subsets via a nullable generated column indexed only for active rows or leading equality column `(status, created_at)` when selectivity warrants it.
  - **How to detect:** High `Heap Fetches` (Postgres), missing `USING COVERING INDEX` (SQLite), or missing `Using index` in `Extra` (MySQL/MariaDB) on hot read paths.
  - **Correct result:** Hot read queries avoid unnecessary table lookups; filtered sets use partial indexes (Postgres/SQLite) or selective generated/composite indexes (MySQL/MariaDB).
- **Rule P-04 — Function-based / expression indexes & sargable predicates** *(Winand, Ch. 2 "Functions" & "Date Types"; Official PostgreSQL Ch. 11.7, SQLite "Indexes On Expressions", MySQL Ch. 15.1.15 "Functional Key Parts" [8.0.13+], MariaDB "Generated Columns" Docs)*:
  - **What to check:** Predicates never wrap indexed columns in functions or arithmetic (`LOWER(email)`, `DATE(created_at)`, `YEAR(created_at)`) unless backed by a matching expression index or rewritten into a half-open sargable range (`created_at >= $start AND created_at < $end`).
  - **How to detect:** Search SQL/ORM code for `LOWER(`, `UPPER(`, `DATE(`, `YEAR(`, `DATE_TRUNC(`, `EXTRACT(`, `COALESCE(`, or casts on filtered columns; check `EXPLAIN` for full-table scans. Also watch MySQL/MariaDB implicit charset/type conversion (e.g., comparing a `VARCHAR` column to an integer literal or mixing `utf8mb4` collations silently disables index usage!).
  - **Correct result:** Date filters use half-open ranges; case-insensitive lookups use an expression index (`(LOWER(email))` in Postgres/SQLite; `INDEX ((LOWER(email)))` in MySQL 8.0.13+; indexed `VIRTUAL` generated column in MariaDB) or matching case-insensitive collation; predicate types/collations match column definitions.
- **Rule P-05 — Eliminate N+1 queries** *(Winand, Ch. 4 "The Join Operation"; Fontaine, "SQL First")*:
  - **What to check:** Fetching a parent list of N rows never fires N per-row child queries in a loop or ORM lazy-loader.
  - **How to detect:** Search for DB calls or lazy ORM relation reads inside `for`, `.map()`, `Promise.all()`, or resolvers.
  - **Correct result:** Parent + child records load in O(1) queries via `JOIN`, batched `IN (...)` / `ANY($1)`, or verified ORM eager loading.
- **Rule P-06 — Eliminate `SELECT *` on hot/wide tables** *(Winand, Ch. 5 "Index-Only Scan"; Karwin, Ch. 19 "Implicit Columns")*:
  - **What to check:** Application queries select only consumed columns, avoiding TOASTed/off-page `TEXT`/`BLOB`/`JSON` reads and enabling covering index scans.
  - **How to detect:** Grep for `SELECT *` or ORM full-row hydration on list endpoints and wide tables.
  - **Correct result:** Explicit minimal column lists on every application query.
- **Rule P-07 — Replace deep `OFFSET` pagination with keyset (seek) pagination** *(Winand, Ch. 6 "Partial Results"; `use-the-index-luke.com` "No Offset")*:
  - **What to check:** Paginated lists beyond trivial size use keyset pagination instead of `OFFSET N` (or MySQL `LIMIT offset, count`).
  - **How to detect:** Grep for `OFFSET`, `.skip(`, `LIMIT ?, ?` on growing tables.
  - **Correct result:** Deterministic keyset predicate (`WHERE (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC LIMIT ?`) backed by a matching index `(created_at DESC, id DESC)`.
- **Rule P-08 — Prevent unbounded scans and missing `LIMIT`s** *(Winand, Ch. 3 & Ch. 6)*:
  - **What to check:** Every list, search, export, and background scan query has an explicit server-enforced `LIMIT` (or bounded cursor) and indexed filter.
  - **How to detect:** Inspect `SELECT` queries on growing tables lacking both a unique-key predicate and a `LIMIT`.
  - **Correct result:** Server-capped `LIMIT` on all list endpoints; streaming keyset batches for exports.
- **Rule P-09 — Remove unused, invalid, or duplicate indexes (and verify FK indexes)** *(Winand, Ch. 8; Official PostgreSQL Ch. 28.2 & 53; Official MySQL Ch. 30.4.3.29 "schema_unused_indexes" & Ch. 15.1.20.5; Official MariaDB "User Statistics" / "Foreign Keys")*:
  - **What to check:**
    - Remove redundant leftmost-prefix duplicate indexes (remembering InnoDB implicitly suffixes PK columns onto secondary indexes, so `(a, id)` is redundant with `(a)` on InnoDB!).
    - On PostgreSQL, check `pg_index WHERE NOT indisvalid` and `pg_stat_user_indexes` (`idx_scan = 0` over a full business cycle).
    - On MySQL/MariaDB, inspect `sys.schema_unused_indexes` / `sys.schema_redundant_indexes` (MySQL) or `information_schema.INDEX_STATISTICS` (MariaDB with `userstat=ON`).
    - Verify FK columns used in joins/cascades are indexed on **PostgreSQL and SQLite** (neither auto-indexes FKs; InnoDB auto-creates an index on FK columns unless a matching leading-column index already exists).
  - **How to detect:** Diff all index column prefixes per table (and against `UNIQUE` constraints); inspect catalog stats over a representative traffic window.
  - **Correct result:** Every index serves a verified query or constraint, zero invalid/duplicate indexes exist, and FK columns are indexed.

---

## 6. Transactions (Kleppmann Ch. 7, Official Engine Docs)

*(Strict scope: Kleppmann citations are limited exclusively to Chapter 7 "Transactions" — isolation levels and concurrency anomalies.)*

- **Rule T-01 — Deliberate isolation level choice matched to anomaly risk** *(Kleppmann, Ch. 7 "Weak Isolation Levels" & "Serializability"; Official PostgreSQL Docs Ch. 13.2; Official MySQL Docs Ch. 17.7.2.1 "Transaction Isolation Levels"; Official MariaDB Docs "SET TRANSACTION")*:
  - **What to check:** Multi-statement read-modify-write workflows and cross-row invariants match the actual guarantees of the engine's isolation level:
    - **PostgreSQL:** default `READ COMMITTED` allows non-repeatable reads, read skew, lost updates, and write skew; `REPEATABLE READ` (Snapshot Isolation) prevents lost updates (aborts with `SQLSTATE 40001`) but still allows write skew; `SERIALIZABLE` (SSI) prevents write skew/phantoms and **requires retry on `40001`**.
    - **SQLite:** single writer at a time (serializes writes); WAL readers see a consistent snapshot.
    - **MySQL / MariaDB (InnoDB):** default **`REPEATABLE READ`** gives consistent MVCC snapshot reads for plain `SELECT`, and uses **next-key locks (record + gap locks)** on locking reads (`SELECT ... FOR UPDATE` / `FOR SHARE`) and `UPDATE`/`DELETE` to prevent phantoms—**however**, plain `SELECT` followed by `UPDATE` still suffers **lost updates and write skew** unless you use atomic `UPDATE ... WHERE`, `SELECT ... FOR UPDATE`, or `SERIALIZABLE`! Conversely, gap locks at `REPEATABLE READ` frequently cause unexpected deadlocks on concurrent inserts into adjacent key ranges (many high-concurrency InnoDB workloads explicitly choose `READ COMMITTED` to disable gap locks where range phantom locking is unnecessary).
  - **How to detect:** Find read-then-write (`SELECT balance` -> compute -> `UPDATE balance`) or check-then-insert invariants running without atomic `UPDATE ... WHERE`, `FOR UPDATE`, `EXCLUDE` constraint (Postgres), or `SERIALIZABLE` + retry loop.
  - **Correct result:** Counters/balances use atomic SQL (`UPDATE ... SET qty = qty - ? WHERE id = ? AND qty >= ?`) or `FOR UPDATE`; cross-row invariants use appropriate locking/isolation with bounded retry on `SQLSTATE 40001` / MySQL `ERROR 1213` (deadlock) / Postgres `40P01`.
- **Rule T-02 — Tight lock scope, deadlock retries, and lock timeouts** *(Kleppmann, Ch. 7 "Preventing Lost Updates" & "Two-Phase Locking"; Official PostgreSQL Ch. 13.3 & 20.11; Official SQLite "Transaction" & `busy_timeout`; Official MySQL Ch. 17.7.5 "Deadlocks in InnoDB" & `innodb_lock_wait_timeout`; Official MariaDB "InnoDB Lock Modes")*:
  - **What to check:** Transactions never wrap external HTTP/SMTP/queue I/O; multi-row locks are acquired in deterministic PK order (`ORDER BY id`); timeouts are bounded (`lock_timeout`/`statement_timeout` on Postgres; `PRAGMA busy_timeout` + `BEGIN IMMEDIATE` on SQLite; `innodb_lock_wait_timeout` / `lock_wait_timeout` on MySQL/MariaDB); callers handle InnoDB deadlocks (`ERROR 1213` / `SQLSTATE 40001`) and Postgres deadlocks (`40P01`) cleanly.
  - **How to detect:** Inspect transaction blocks for network calls, unordered multi-row updates, missing timeout guards in migrations, or SQLite deferred `BEGIN` before read-then-write.
  - **Correct result:** Minimal DB-only transactions in deterministic lock order, bounded lock timeouts, and explicit deadlock/serialization retry where required.
- **Rule T-03 — Engine error & DDL transaction semantics (`SQLSTATE 25P02` & MySQL/MariaDB implicit commit)** *(Official PostgreSQL Ch. 3.4 & Appendix A `25P02`; Official MySQL Ch. 15.3.3 "Statements That Cause an Implicit Commit"; Official MariaDB "Transactions: Implicit Commit")*:
  - **What to check:**
    - **PostgreSQL:** Never catch a statement error inside a transaction and run another statement without `ROLLBACK` or `SAVEPOINT`—PostgreSQL enters aborted state (`SQLSTATE 25P02`) and rejects every subsequent command.
    - **MySQL / MariaDB:** Never assume DDL (`CREATE`, `ALTER`, `DROP`, `TRUNCATE`) inside `START TRANSACTION ... ROLLBACK` is atomic or rollbackable—**every DDL statement causes an implicit `COMMIT`** in MySQL and MariaDB! Also note that a failed DML statement in MySQL/MariaDB rolls back only that statement (not the whole transaction, unless `ERROR 1213` deadlock rolls back the entire transaction), so app code must explicitly `ROLLBACK` on error rather than continuing blindly.
  - **How to detect:** Inspect `try/catch` blocks inside transactions swallowing errors (`_, _ = tx.Exec(...)`), or MySQL/MariaDB migration scripts wrapping multiple `ALTER TABLE` statements in `BEGIN...COMMIT` expecting atomic rollback on failure.
  - **Correct result:** Every transaction error triggers explicit `ROLLBACK` (or bounded `SAVEPOINT`); MySQL/MariaDB migrations assume non-transactional DDL and keep each migration file single-purpose and idempotent/forward-recoverable.
- **Rule T-04 — Proper `SAVEPOINT` usage** *(Official PostgreSQL, SQLite, MySQL [Ch. 15.3.4] & MariaDB ["SAVEPOINT"] Docs)*:
  - **What to check:** Partial rollback uses explicit `SAVEPOINT sp` -> `ROLLBACK TO SAVEPOINT sp` -> `RELEASE SAVEPOINT sp`, and never spawns unbounded savepoints inside tight loops on high-concurrency PostgreSQL workloads (subtransaction overflow / `SubtransControlLock` contention).
  - **How to detect:** Search for `SAVEPOINT` or nested ORM transactions inside `for` loops over large batches.
  - **Correct result:** Bounded, explicitly released savepoints; bulk conflict handling uses `ON CONFLICT` (Postgres/SQLite) or `ON DUPLICATE KEY UPDATE` / `INSERT IGNORE` with caution (MySQL/MariaDB) instead of per-row savepoints.

---

## 7. Cross-Engine Portability Matrix (PostgreSQL, SQLite, MySQL, MariaDB)

Audit this section whenever a repo targets multiple engines or migrates between them. *(Refs: Official PostgreSQL, SQLite, MySQL, and MariaDB Docs.)*

| Area | PostgreSQL | SQLite | MySQL (8.0 / 8.4) | MariaDB (10.6+ / 11.x) | What to Check & Correct Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Types, Strictness & Charset** | Strict static typing; native `BOOLEAN`, `UUID`, `TIMESTAMPTZ`, `NUMERIC`. *(PG Ch. 8)* | Dynamic affinity by default unless `STRICT` table (3.37.0+) + `CHECK`. *(SQLite "STRICT Tables")* | Strict only with `STRICT_TRANS_TABLES` / `STRICT_ALL_TABLES`; `BOOLEAN` is `TINYINT(1)`; **must use `utf8mb4`**. *(MySQL Ch. 7.1.11, 12.9)* | Same `sql_mode` & `utf8mb4` rules; native `UUID` data type added in **10.7+**. *(MariaDB "SQL_MODE", "UUID")* | **Check:** Missing `STRICT` (SQLite), loose `sql_mode` or `utf8`/`utf8mb3` (MySQL/MariaDB). **Correct:** Enforce strict typing/`sql_mode` and `utf8mb4`; test in CI against the real production engine. |
| **Constraints (`FK`, `CHECK`)** | Always enforced. *(PG Ch. 5.4)* | FKs **off by default** — require `PRAGMA foreign_keys = ON` per connection! *(SQLite "Foreign Keys")* | FKs require `ENGINE=InnoDB` (ignored on `MyISAM`); `CHECK` enforced from **8.0.16+** only. *(MySQL Ch. 15.1.20.5–6)* | FKs require `InnoDB`; `CHECK` enforced from **10.2.1+**. *(MariaDB "CONSTRAINT")* | **Check:** SQLite connection factory, MySQL/MariaDB `ENGINE`, and MySQL version >= 8.0.16. **Correct:** Verify FK & `CHECK` enforcement with an automated negative test. |
| **Upserts** | `INSERT ... ON CONFLICT (cols) DO UPDATE / DO NOTHING` (`EXCLUDED.col`). *(PG "INSERT")* | `INSERT ... ON CONFLICT (...)` (3.24.0+). Never use `INSERT OR REPLACE` (fires `ON DELETE CASCADE`!). *(SQLite "UPSERT")* | `INSERT ... ON DUPLICATE KEY UPDATE col = VALUES(col)` (or row alias `AS new` in 8.0.19+; `VALUES()` deprecated in 8.0.20). Avoid `REPLACE INTO` (deletes + reinserts!). *(MySQL Ch. 15.2.7.2)* | `INSERT ... ON DUPLICATE KEY UPDATE col = VALUES(col)`. Avoid `REPLACE INTO`. *(MariaDB "INSERT ON DUPLICATE KEY UPDATE")* | **Check:** Grep for `INSERT OR REPLACE` / `REPLACE INTO` or multi-unique-key `ON DUPLICATE KEY UPDATE` ambiguity. **Correct:** Use conflict-targeted upsert syntax and avoid silent delete+reinsert. |
| **`RETURNING`** | Native on `INSERT`, `UPDATE`, `DELETE`. *(PG "Returning")* | Supported on `INSERT`, `UPDATE`, `DELETE` from **3.35.0+**. *(SQLite "RETURNING")* | **Not supported** on `INSERT`/`UPDATE`/`DELETE` (use `LAST_INSERT_ID()` or explicit `SELECT` inside tx). *(MySQL Ch. 15.2)* | Supported on `DELETE` (**10.0.5+**) and `INSERT`/`REPLACE` (**10.5.0+**); **not** on `UPDATE`. *(MariaDB "INSERT RETURNING")* | **Check:** Verify target engine & version before relying on `RETURNING`. |
| **Concurrency, Locking & DDL** | MVCC concurrent readers & writers; default `READ COMMITTED`; **transactional DDL**. *(PG Ch. 13)* | WAL (`PRAGMA journal_mode = WAL`) + single writer + `busy_timeout` + `BEGIN IMMEDIATE`; transactional DDL. *(SQLite "WAL")* | InnoDB MVCC; default `REPEATABLE READ` with next-key/gap locks (`ERROR 1213` deadlocks); **DDL implicitly commits**. *(MySQL Ch. 17.7, 15.3.3)* | Same InnoDB MVCC & implicit DDL commit semantics. *(MariaDB "InnoDB", "Transactions")* | **Check:** SQLite WAL/busy_timeout; InnoDB gap-lock deadlock handling; never expect atomic multi-DDL rollback on MySQL/MariaDB. |
| **JSON & Indexing** | `JSONB` + GIN (`@>`, `->>`). *(PG Ch. 8.14)* | JSON1 (3.38.0+), binary `jsonb` (3.45.0+); index via expression/generated col. *(SQLite "JSON")* | Native binary `JSON` type; index via generated column or functional key parts (8.0.13+) / multi-valued indexes (8.0.17+). *(MySQL Ch. 13.5, 15.1.15)* | `JSON` is an alias for `LONGTEXT CHECK (JSON_VALID(...))`; index via `VIRTUAL`/`PERSISTENT` generated columns. *(MariaDB "JSON Data Type")* | **Check:** Unindexed JSON filters or incompatible JSON operators across engines. |

---

## 8. Migration Playbook (Ambler & Sadalage, Official Engine Docs)

Every proposed migration in Part c must follow these rules:

- **Rule M-01 — Expand, Migrate (Dual-Write / Backfill), Contract** *(Ambler & Sadalage, Ch. 1 "Evolutionary Database Development" & Ch. 2 "Database Refactoring: Transition Period")*:
  - **What to check:** Destructive or breaking changes (renaming/dropping columns, splitting tables, changing column types, tightening constraints) are never done in one lock-heavy breaking step on a live system.
  - **How to detect:** Inspect migration diffs for `DROP COLUMN`, `RENAME COLUMN`, `ALTER COLUMN ... TYPE` / `MODIFY COLUMN` rewriting a populated table, or adding `NOT NULL` without a transition phase while old app code runs.
  - **Correct result:** Split into 3 reviewable phases: **Expand** (additive column/table/index) -> **Migrate** (dual-write + batched backfill + parity check + switch reads) -> **Contract** (remove legacy writes, verify backup, drop old structure).
- **Rule M-02 — Reversible migrations (accounting for non-transactional DDL)** *(Ambler & Sadalage, Ch. 2–3 "Rollback & Deployment"; Official MySQL Ch. 15.3.3; Official MariaDB "Transactions")*:
  - **What to check:** Every migration includes an explicit rollback (`down`) script or documents pre-drop backup + forward-recovery when destructive. On **MySQL / MariaDB**, keep each migration file atomic in intent (one logical DDL unit or idempotent guards), because DDL causes an implicit commit and a failed step 2 will **not** roll back step 1.
  - **How to detect:** Missing down migrations, destructive drops without backup gates, or multi-DDL MySQL/MariaDB scripts assuming rollback on error.
  - **Correct result:** Tested rollback statements for expand/index/constraint migrations; single-purpose idempotent DDL on MySQL/MariaDB; documented backup gate before destructive contract drops.
- **Rule M-03 — Batched backfills** *(Ambler & Sadalage, Ch. 4 "Data Migration"; Official PostgreSQL Ch. 13.3 & 25; Official MySQL Ch. 17.7 "InnoDB Locking")*:
  - **What to check:** Backfilling existing rows never runs one unbounded `UPDATE large_table SET ...` (causes massive row locks + MVCC dead-tuple bloat in Postgres, huge undo log/replication lag/gap locks in MySQL/MariaDB, or total writer lockouts in SQLite).
  - **How to detect:** Data migrations containing full-table `UPDATE`/`DELETE` without PK range batching (`WHERE id > $cursor AND id <= $cursor + $batch_size`).
  - **Correct result:** Chunked PK-keyset batches (1,000–10,000 rows per transaction) with pacing and progress checkpoints.
- **Rule M-04 — Non-blocking indexes and online DDL** *(Official PostgreSQL Docs "CREATE INDEX CONCURRENTLY" & Ch. 53; Official MySQL Docs Ch. 17.12.1 "Online DDL Operations"; Official MariaDB Docs "InnoDB Online DDL Overview")*:
  - **What to check:**
    - **PostgreSQL:** Use `CREATE INDEX CONCURRENTLY` / `DROP INDEX CONCURRENTLY` **outside** an explicit transaction block (`-- migrate:no-transaction`), then verify `SELECT indexrelid::regclass, indisvalid FROM pg_index WHERE NOT indisvalid;`.
    - **MySQL / MariaDB (InnoDB):** Specify explicit `ALGORITHM=INSTANT` (for supported metadata-only ops like adding trailing nullable/default columns in MySQL 8.0.12+ / MariaDB 10.3.7+) or `ALGORITHM=INPLACE, LOCK=NONE` for secondary index builds and compatible `ALTER TABLE` ops so the engine **fails fast** instead of silently falling back to a write-blocking `COPY` table rebuild! If a table-copying `ALTER` is unavoidable on a large live table, flag it for Expand–Migrate–Contract or an online schema-change workflow rather than running a blocking `ALTER TABLE`.
  - **How to detect:** Plain `CREATE INDEX` on live PostgreSQL tables, `CONCURRENTLY` inside a transaction block, or MySQL/MariaDB `ALTER TABLE` on large populated tables omitting `ALGORITHM=... , LOCK=NONE`.
  - **Correct result:** Non-blocking index/DDL syntax matching the target engine version, with lock-timeout protection (`lock_timeout` in Postgres; `lock_wait_timeout` in MySQL/MariaDB).
- **Rule M-05 — Audit existing bad data before adding constraints** *(Ambler & Sadalage, Ch. 7 "Data Quality Refactorings"; Official PostgreSQL Docs "ALTER TABLE: NOT VALID / VALIDATE CONSTRAINT"; Official MySQL Docs Ch. 15.1.20.6 "NOT ENFORCED")*:
  - **What to check:** Before adding `NOT NULL`, `CHECK`, `UNIQUE`, or `FOREIGN KEY` to an existing table, run a read-only diagnostic query reporting all violating rows.
    - **PostgreSQL:** Add `CHECK` / `FOREIGN KEY` with `NOT VALID` followed by `ALTER TABLE ... VALIDATE CONSTRAINT ...` (non-blocking concurrent reads/writes).
    - **MySQL (8.0.16+):** `CHECK` constraints can be staged with `NOT ENFORCED` and then `ALTER CHECK ... ENFORCED` (note: validating a `CHECK` or adding a `FOREIGN KEY` scans existing rows—verify `ALGORITHM=INPLACE, LOCK=NONE` eligibility and lock impact on large tables first).
    - **SQLite / MariaDB:** Run pre-flight violation queries before `ALTER TABLE` / table rebuild.
  - **How to detect:** Migration adding `NOT NULL`, `CHECK`, `UNIQUE`, or `FOREIGN KEY` to an existing table with no pre-flight violation query or lock-safety plan.
  - **Correct result:** Exact read-only pre-flight diagnostic SQL, remediation plan for bad rows, and engine-safe staged validation.

---

## 9. Output Format (Mandatory — Always All Four Parts)

Use [templates/findings-report.md](./templates/findings-report.md) verbatim. Every audit must output **all four parts** with concrete evidence, never vague advice:

- **Part a. Findings Table:** Columns: `Severity` (`critical`, `high`, `medium`, `low`), `Area` (`Design`, `Antipattern`, `Performance`, `Transactions`, `Portability`, `Migration`), `Finding`, `Principle and Reference` (exact approved source + chapter/section), `Evidence` (`file:line` or `EXPLAIN` plan excerpt), `Fix`, `Migration Risk` (`low`, `medium`, `high` + lock/data impact).
- **Part b. Prioritized Action Plan:** Ordered sequence (P0 critical integrity/corruption -> P1 high performance/lock/portability -> P2 medium schema/antipattern cleanup -> P3 low polish), separating safe zero-downtime steps from steps requiring human approval or business-rule decisions.
- **Part c. Proposed Migrations as Diffs:** Unified `diff` (or clearly labeled `UP` / `DOWN` + pre-flight bad-data check SQL) showing exact schema/code changes without applying them to any real database.
- **Part d. Open Questions and Missing Information:** Explicit list of missing engine versions, storage engines / `sql_mode`, unknown row counts/table sizes, unconfirmed business rules (`ON DELETE`, uniqueness scope, retention, currency precision), and unverified live-plan items requiring human input.

---

## 10. Guardrails (Non-Negotiable)

1. **Read-only by default:** Inspect schemas, migrations, code, and non-production plans without mutating files or databases unless the user explicitly asks to apply a reviewed change locally.
2. **Never run DDL, `DELETE`, `UPDATE`, or migrations on any real database without explicit human approval.** *(Ref: Ambler & Sadalage, Ch. 3 "Deployment".)*
3. **Never run `EXPLAIN ANALYZE` (PostgreSQL / MySQL) or `ANALYZE <query>` (MariaDB) on production.** All three actually execute the query (and mutate data for write statements while consuming production CPU/I/O/locks). Use plain `EXPLAIN` / `EXPLAIN FORMAT=JSON` on production, and reserve executing plan commands strictly for a non-production copy. *(Ref: Official PostgreSQL Ch. 14.1, MySQL Ch. 10.8.2, MariaDB "ANALYZE Statement" Docs.)*
4. **Every performance claim requires before-and-after measurement on the same data.** Never claim an index or rewrite "makes the query 10x faster" without attaching identical-dataset before/after execution plans and timings on a non-production copy. If no non-production database with representative data is available, label the fix as **"unverified plan hypothesis — requires benchmark on representative non-production copy"** in Parts a and d. *(Ref: Winand, Ch. 3 "Performance and Scalability".)*
5. **Never invent SQL syntax, engine features, config flags, or performance numbers.** Match the exact PostgreSQL, SQLite, MySQL, or MariaDB version in use; if the version is unknown, flag it in Part d. *(Ref: Official PostgreSQL, SQLite, MySQL & MariaDB Docs.)*
6. **Never cite unapproved sources.** Every rule and finding must trace solely to the approved references listed in [REFERENCES.md](./REFERENCES.md).
