# Database Design Review Checklist (`db-design-no-slop`)

Use this checklist alongside [SKILL.md](../SKILL.md) (Sections 2, 3, 4, 6, 7, 8) for **PostgreSQL, SQLite, MySQL (8.0/8.4), and MariaDB (10.6+/11.x)**. Tick each box only after inspecting actual schema/migration/code files and recording `file:line` evidence. If required information (engine version, storage engine, `sql_mode`, row counts, or a business rule) is missing, mark it `[ ]` and log it in **Part d (Open Questions)**—never guess.

---

## 1. Intake (Read-Only)
- [ ] All SQL migrations, ORM models, raw SQL files, and DB connection factories located *(Hernandez, Ch. 4; Ambler & Sadalage, Ch. 1)*.
- [ ] Target database engine(s), exact version(s), and runtime settings recorded — including MySQL/MariaDB storage engine (`InnoDB` vs `MyISAM`), `sql_mode`, and default charset/collation (or flagged in Part d) *(PostgreSQL Ch. 9; SQLite `sqlite_version()`; MySQL Ch. 7.1.11 & 17; MariaDB `SQL_MODE` & Storage Engines)*.
- [ ] Rough row counts / growth expectations captured from non-production stats (`pg_class.reltuples`, `sqlite_stat1`, `information_schema.TABLES.TABLE_ROWS`) or flagged in Part d *(PostgreSQL Ch. 28 & 53; SQLite `sqlite_stat1`; MySQL Ch. 28.3.38; MariaDB `INFORMATION_SCHEMA.TABLES`)*.
- [ ] Scope verified: payment lifecycle delegated to `ship-product-no-slop`; webhook deduplication/race conditions delegated to `idempotency-no-slop`.

## 2. Subject Purity, Keys, and Relationships (Hernandez, Codd, Fontaine, Official Docs)
- [ ] **D-01:** Every base table models exactly one subject or one explicit M:N associative relationship *(Hernandez, Ch. 4–5; Codd, 1970)*.
- [ ] **D-02:** Repeated derived or role-scoped read projections use views instead of duplicated summary columns *(Hernandez, Ch. 12; Official Engine Docs `CREATE VIEW`)*.
- [ ] **D-03:** Every base table (including M:N join tables) declares an explicit `PRIMARY KEY` (avoiding hidden InnoDB `GEN_CLUST_INDEX`) *(Hernandez, Ch. 8; Codd, 1970 Entity Integrity; MySQL Ch. 17.6.2.1)*.
- [ ] **D-04:** Mutable business fields (`email`, `slug`, `phone`) are not used as `PRIMARY KEY`s; surrogate-keyed tables still enforce `UNIQUE` on natural business identifiers; InnoDB tables use narrow monotonic PKs (`BIGINT` or time-ordered `BINARY(16)` rather than random `CHAR(36)` UUIDv4) *(Hernandez, Ch. 8; Fontaine; Winand, Ch. 5; MySQL Ch. 17.6.2.1)*.
- [ ] **D-05:** Every `*_id` reference has a DB-enforced `FOREIGN KEY` with an explicit `ON DELETE` rule matching business rules; MySQL/MariaDB tables use `ENGINE=InnoDB` (zero `MyISAM`); financial/audit records do not use `ON DELETE CASCADE` *(Hernandez, Ch. 10; PostgreSQL Ch. 5.4.5; SQLite Foreign Keys; MySQL Ch. 15.1.20.5; MariaDB Foreign Keys)*.

## 3. Domain Integrity, Normal Forms, Data Types, and Charset
- [ ] **D-06:** Mandatory columns are `NOT NULL`; ranges/states have `CHECK` constraints (verified enforced: MySQL >= 8.0.16, MariaDB >= 10.2.1); business uniqueness invariants have `UNIQUE` constraints/indexes *(Hernandez, Ch. 7 & 11; Fontaine; PostgreSQL, SQLite, MySQL Ch. 15.1.20.6 & MariaDB Docs)*.
- [ ] **D-07 (1NF–BCNF):** No delimited lists, MySQL `SET(...)` entity lists, or repeating column groups (1NF), no partial key dependencies on composite PKs (2NF), no transitive non-key dependencies (3NF), and every determinant is a candidate key (BCNF) *(Codd, 1970/1972; Boyce & Codd, 1974; Hernandez, Ch. 6–7 & 13)*.
- [ ] **D-08:** Every deliberate denormalization (snapshot or cache column) is documented with source-of-truth and consistency mechanism *(Hernandez, Ch. 13; Ambler & Sadalage, Ch. 6)*.
- [ ] **D-09:** Monetary amounts use `BIGINT`/`INTEGER` minor units (with explicit currency column) or exact `NUMERIC(p, s)` / `DECIMAL(p, s)`—zero `FLOAT`, `REAL`, `DOUBLE`, or Postgres `money` columns *(Karwin, Ch. 10; Fontaine; PostgreSQL Ch. 8.1; SQLite Datatypes; MySQL Ch. 13.1.3; MariaDB `DECIMAL`)*.
- [ ] **D-10:** Instants use `TIMESTAMPTZ` (Postgres), canonical UTC ISO-8601/epoch (SQLite), or UTC `DATETIME(6)` (avoiding 32-bit Year-2038 `TIMESTAMP` limits on future dates in MySQL/MariaDB) *(Fontaine; PostgreSQL Ch. 8.5; SQLite Date/Time; MySQL Ch. 13.2.2; MariaDB `DATETIME`/`TIMESTAMP`)*.
- [ ] **D-11:** Volatile or metadata-rich vocabularies use lookup tables with FKs (`ENUM` / `CHECK IN (...)` restricted to small static sets); MySQL/MariaDB schemas and connections enforce **`utf8mb4`** (zero legacy 3-byte `utf8` / `utf8mb3`) *(Karwin, Ch. 11; Fontaine; PostgreSQL Ch. 8.7; MySQL Ch. 12.9 & 13.3.5; MariaDB Character Sets)*.
- [ ] **D-12:** Core mutable tables include non-null UTC `created_at` and consistently maintained `updated_at`; soft-deleted tables enforce active-row uniqueness safely (`WHERE deleted_at IS NULL` on Postgres/SQLite; generated nullable key + `UNIQUE` on MySQL/MariaDB) *(Hernandez, Ch. 7 & 13; Ambler & Sadalage, Ch. 7; MySQL/MariaDB Generated Columns)*.

## 4. SQL Antipattern Scan (Karwin, *SQL Antipatterns*)
- [ ] **A-01 Jaywalking (Ch. 2):** No comma/pipe-delimited IDs/tags or relational `SET(...)` columns.
- [ ] **A-02 Naive Trees (Ch. 3):** Hierarchies avoid recursive app-side N+1 loops (use `WITH RECURSIVE` or Closure Table).
- [ ] **A-03 ID Required (Ch. 4):** M:N join tables enforce `(a_id, b_id)` uniqueness (composite PK or `UNIQUE`).
- [ ] **A-04 Keyless Entry (Ch. 5):** Zero unreferenced `*_id` columns; SQLite enables `PRAGMA foreign_keys = ON`; MySQL/MariaDB use `InnoDB`.
- [ ] **A-05 EAV (Ch. 6):** Core structured attributes are typed columns, not `(entity_id, attr_name, attr_value)`.
- [ ] **A-06 Polymorphic Associations (Ch. 7):** No `(parent_type, parent_id)` pairs bypassing FK enforcement.
- [ ] **A-07 Multicolumn Attributes (Ch. 8):** No numbered columns (`tag1, tag2, tag3`).
- [ ] **A-08 Metadata Tribbles (Ch. 9):** No per-year/per-tenant duplicate tables (`orders_2025`, `orders_2026`).
- [ ] **A-09 Rounding Errors (Ch. 10):** Zero floating-point currency or exact-decimal columns.
- [ ] **A-10 31 Flavors (Ch. 11):** Volatile domains use lookup tables, not `ENUM`.
- [ ] **A-11 Phantom Files (Ch. 12):** External file references have explicit cleanup/lifecycle; hot rows avoid huge blobs.
- [ ] **A-13 Fear of the Unknown (Ch. 14):** Uses `NULL` + `IS NULL`/`NOT EXISTS`, not sentinel values (`'N/A'`, `''`, `'0000-00-00'`) or nullable `NOT IN`.
- [ ] **A-14 Ambiguous Groups (Ch. 15):** Every non-aggregated `SELECT` column is in `GROUP BY` (and MySQL/MariaDB enforce `ONLY_FULL_GROUP_BY`).
- [ ] **A-17 Spaghetti Query (Ch. 18):** No multi-1:N joins causing Cartesian inflation masked by `SELECT DISTINCT`.
- [ ] **A-18 Implicit Columns (Ch. 19):** Explicit column lists on `SELECT` and `INSERT`.
- [ ] **A-19 SQL Injection (Ch. 21):** All SQL values are bound parameters; dynamic identifiers use strict allowlists.
- [ ] **A-20–A-22 (Ch. 22–24):** No PK gap reuse; DB errors never swallowed (MySQL/MariaDB run strict `sql_mode`); all schema changes live in versioned migrations.

## 5. Transactions & Isolation (Kleppmann Ch. 7, Official Docs)
- [ ] **T-01:** Multi-step read-modify-write and cross-row invariants use atomic `UPDATE ... WHERE`, `FOR UPDATE`, `EXCLUDE`, or proper isolation + retry (`40001` / `ERROR 1213`) accounting for Postgres default `READ COMMITTED` vs. InnoDB default `REPEATABLE READ` (snapshot reads + next-key/gap locks) *(Kleppmann, Ch. 7; PostgreSQL Ch. 13.2; MySQL Ch. 17.7.2.1; MariaDB `SET TRANSACTION`)*.
- [ ] **T-02:** No external HTTP/SMTP/queue I/O inside DB transactions; multi-row locks acquired in consistent PK order; bounded lock timeouts (`lock_timeout`, `busy_timeout`, `innodb_lock_wait_timeout`); SQLite writers use `BEGIN IMMEDIATE`; callers handle deadlocks (`40P01` / `ERROR 1213`) *(Kleppmann, Ch. 7; PostgreSQL Ch. 13.3 & 20.11; SQLite; MySQL Ch. 17.7.5; MariaDB)*.
- [ ] **T-03:** PostgreSQL code never continues after an error inside a tx (`SQLSTATE 25P02`); MySQL/MariaDB migrations never assume DDL rolls back inside a transaction (implicit commit) *(PostgreSQL Ch. 3.4 & Appendix A; MySQL Ch. 15.3.3; MariaDB Transactions)*.
- [ ] **T-04:** `SAVEPOINT`s are bounded and explicitly released *(PostgreSQL, SQLite, MySQL Ch. 15.3.4 & MariaDB Docs)*.

## 6. Cross-Engine Portability (Official Docs)
- [ ] SQLite connections run `PRAGMA foreign_keys = ON`, `PRAGMA journal_mode = WAL`, `PRAGMA busy_timeout`; tables use `STRICT` (when >= 3.37.0) *(SQLite Docs)*.
- [ ] MySQL/MariaDB enforce `STRICT_TRANS_TABLES`, `ONLY_FULL_GROUP_BY`, `utf8mb4`, `ENGINE=InnoDB`, and session UTC timezone *(MySQL & MariaDB Docs)*.
- [ ] Upserts avoid `INSERT OR REPLACE` / `REPLACE INTO` (which delete+reinsert and fire cascades); use `ON CONFLICT` (Postgres/SQLite) or `ON DUPLICATE KEY UPDATE` (MySQL/MariaDB) *(Official Engine Docs)*.
- [ ] `RETURNING` matches engine support (Postgres all DML; SQLite >= 3.35.0 all DML; MariaDB `DELETE` >= 10.0.5 & `INSERT`/`REPLACE` >= 10.5.0 only; **not supported in MySQL**) *(Official Engine Docs)*.
- [ ] JSON storage & indexing match engine (`JSONB` + GIN on Postgres; `jsonb` 3.45.0+ / expression index on SQLite; native `JSON` + generated/functional index on MySQL; `LONGTEXT`+`JSON_VALID` + virtual generated column index on MariaDB) *(Official Engine Docs)*.

## 7. Migration Safety (Ambler & Sadalage, Official Docs)
- [ ] **M-01:** Breaking schema changes follow Expand -> Migrate (dual-write/backfill) -> Contract *(Ambler & Sadalage, Ch. 1–2)*.
- [ ] **M-02:** Every migration is reversible (`down`) or documents pre-drop backup; MySQL/MariaDB migrations keep DDL single-purpose due to implicit commits *(Ambler & Sadalage, Ch. 2–3; MySQL Ch. 15.3.3; MariaDB)*.
- [ ] **M-03:** Backfills are chunked by PK ranges, never one unbounded `UPDATE` *(Ambler & Sadalage, Ch. 4; PostgreSQL Ch. 13.3 & 25; MySQL Ch. 17.7)*.
- [ ] **M-04:** Live index/DDL changes are non-blocking: `CREATE INDEX CONCURRENTLY` outside tx + `pg_index.indisvalid` check (Postgres); `ALGORITHM=INSTANT|INPLACE, LOCK=NONE` + `lock_wait_timeout` (MySQL/MariaDB) *(PostgreSQL `CREATE INDEX`; MySQL Ch. 17.12.1; MariaDB Online DDL)*.
- [ ] **M-05:** Pre-flight read-only queries check existing bad data before adding constraints; Postgres uses `NOT VALID` + `VALIDATE CONSTRAINT`; MySQL 8.0.16+ considers `NOT ENFORCED` staging *(Ambler & Sadalage, Ch. 7; PostgreSQL `ALTER TABLE`; MySQL Ch. 15.1.20.6)*.
