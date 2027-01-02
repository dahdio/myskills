# Database Performance Review Checklist (`db-design-no-slop`)

Use this checklist alongside [SKILL.md](../SKILL.md) (Sections 4, 5, 8, 10) for **PostgreSQL, SQLite, MySQL (8.0/8.4), and MariaDB (10.6+/11.x)**. Never run `EXPLAIN ANALYZE` (Postgres/MySQL) or `ANALYZE <query>` (MariaDB) on production, and never claim a speedup without before-and-after measurements on the same non-production dataset.

---

## 1. Query Inventory & Execution Plans (Winand, Official Engine Docs)
- [ ] **P-01 (Hot Query Inventory):** Identified top slow/high-frequency queries from `pg_stat_statements` (Postgres), `performance_schema` / `sys.statement_analysis` (MySQL/MariaDB), ORM logs, critical API routes, and background jobs *(PostgreSQL Appendix F; MySQL Ch. 29–30; Winand, Ch. 3)*.
- [ ] **P-01 (PostgreSQL Plans):** Collected `EXPLAIN (ANALYZE, BUFFERS)` strictly on a **non-production copy** (plain `EXPLAIN` only on production). Verified `actual rows` vs `estimated rows` and inspected `shared hit` / `shared read` buffers *(PostgreSQL Ch. 14.1; Winand, Appendix)*.
- [ ] **P-01 (SQLite Plans):** Collected `EXPLAIN QUERY PLAN`; flagged full-table `SCAN` and `USE TEMP B-TREE` nodes *(SQLite `EXPLAIN QUERY PLAN`; Winand, Ch. 1)*.
- [ ] **P-01 (MySQL / MariaDB Plans):** Collected `EXPLAIN ANALYZE` (MySQL 8.0.18+) / `EXPLAIN FORMAT=TREE` or `ANALYZE FORMAT=JSON` (MariaDB) strictly on a **non-production copy** (plain `EXPLAIN` / `EXPLAIN FORMAT=JSON` only on production). Flagged `type=ALL`, `Using filesort`, `Using temporary`, and stale stats (`ANALYZE TABLE`) *(MySQL Ch. 10.8.2; MariaDB `ANALYZE Statement`; Winand, Appendix)*.
- [ ] **Guardrail Check:** Confirmed zero executing `EXPLAIN ANALYZE` / MariaDB `ANALYZE <query>` runs against production; flagged any query lacking a representative non-production dataset as an *unverified plan hypothesis* in Part d *(Winand, Ch. 3; Official Engine Docs)*.

## 2. Index Architecture & Selectivity (Winand, Karwin, Official Engine Docs)
- [ ] **P-02 (Composite Index Order):** Multi-column B-tree indexes place equality (`=`) columns first, followed by range (`<`, `>`, `BETWEEN`) or `ORDER BY` columns matching the leftmost prefix; no large post-index filtering (`Filter:` / `Using where`) or temp sorts (`USE TEMP B-TREE` / `Using filesort`) *(Winand, Ch. 2; PostgreSQL Ch. 11.3; SQLite; MySQL Ch. 10.3.6; MariaDB)*.
- [ ] **P-03 (Covering Indexes):** Hot lookup queries achieve index-only scans (`INCLUDE (...)` on Postgres 11+; trailing columns on SQLite/MySQL/MariaDB, noting InnoDB secondary indexes implicitly include PK columns -> `Using index`) *(Winand, Ch. 5; PostgreSQL Ch. 11.9; SQLite; MySQL Ch. 10.3.1 & 17.6.2.1; MariaDB)*.
- [ ] **P-03 (Partial / Filtered Indexes):** Filtered active subsets use partial indexes `WHERE ...` on Postgres/SQLite, or nullable generated columns / selective leading equality columns on MySQL/MariaDB (which lack `WHERE` partial indexes) *(Winand, Ch. 2; PostgreSQL Ch. 11.8; SQLite; MySQL & MariaDB Docs)*.
- [ ] **P-04 (Expression / Functional Indexes & Sargability):** No indexed columns wrapped in `LOWER()`, `DATE()`, `YEAR()`, `DATE_TRUNC()`, `EXTRACT()`, `COALESCE()`, or implicit type/collation casts without a matching expression/functional index (Postgres, SQLite, MySQL 8.0.13+), indexed `VIRTUAL` generated column (MariaDB), or half-open range rewrite *(Winand, Ch. 2; PostgreSQL Ch. 11.7; SQLite; MySQL Ch. 15.1.15; MariaDB Generated Columns)*.
- [ ] **D-04 (InnoDB Clustered PK Check):** On MySQL/MariaDB InnoDB, confirmed hot tables with multiple secondary indexes do not use wide random `CHAR(36)` UUIDv4 PKs *(Winand, Ch. 5; MySQL Ch. 17.6.2.1)*.
- [ ] **P-09 (Foreign Key Indexes):** Every `FOREIGN KEY` column used in joins or parent `DELETE` cascades has a leading-column index on PostgreSQL and SQLite (InnoDB auto-indexes FKs) *(Winand, Ch. 4; PostgreSQL Ch. 5.4.5; SQLite; MySQL Ch. 15.1.20.5)*.
- [ ] **P-09 & A-12 (Unused, Invalid, Duplicate Indexes):** Checked leftmost-prefix duplicates (including InnoDB redundant `(a, pk)` alongside `(a)`), Postgres `pg_index WHERE NOT indisvalid` and `pg_stat_user_indexes`, MySQL `sys.schema_unused_indexes` / `sys.schema_redundant_indexes`, and MariaDB `INDEX_STATISTICS` *(Winand, Ch. 8; Karwin, Ch. 13; PostgreSQL Ch. 28.2 & 53; MySQL Ch. 30; MariaDB)*.

## 3. Query & Application Access Patterns (Winand, Karwin, Fontaine)
- [ ] **P-05 (N+1 Queries):** Inspected loops, `.map()`, `Promise.all()`, ORM lazy relations, and resolvers—zero per-row child queries; replaced with `JOIN`, batched `IN (...)`/`ANY($1)`, or verified ORM eager loading *(Winand, Ch. 4; Fontaine, "SQL First")*.
- [ ] **P-06 & A-18 (`SELECT *`):** Hot and wide-table queries enumerate only needed columns (avoiding TOAST/off-page `BLOB`/`TEXT`/`JSON` reads and unlocking covering index scans) *(Winand, Ch. 5; Karwin, Ch. 19)*.
- [ ] **P-07 (Pagination):** Growing list endpoints use keyset (seek) pagination (`WHERE (sort_col, id) < (?, ?) ORDER BY sort_col DESC, id DESC LIMIT ?`) backed by a matching index instead of deep `OFFSET` / `LIMIT offset, count` *(Winand, Ch. 6; `use-the-index-luke.com` "No Offset")*.
- [ ] **P-08 (Unbounded Scans):** Every list, search, and batch query has a server-enforced `LIMIT` and indexed filter/order *(Winand, Ch. 3 & 6)*.
- [ ] **A-15 (Random Selection):** No `ORDER BY RANDOM() LIMIT N` / `ORDER BY RAND() LIMIT N` on large tables *(Karwin, Ch. 16)*.
- [ ] **A-16 (Text Search):** No leading-wildcard `LIKE '%term%'` on large tables without PostgreSQL `tsvector`/`pg_trgm` GIN, SQLite `FTS5`, or MySQL/MariaDB `FULLTEXT` index *(Karwin, Ch. 17; Official Engine Docs)*.
- [ ] **A-17 (Spaghetti / Cartesian Joins):** No multi-branch 1:N joins relying on `SELECT DISTINCT` to hide multiplied rows *(Karwin, Ch. 18)*.

## 4. Verification & Measurement (Winand, Ambler & Sadalage, Official Docs)
- [ ] **Before/After Proof:** Every proposed index or query rewrite has before-and-after execution plans and timings on the identical non-production dataset (or is explicitly marked unverified in Part d) *(Winand, Ch. 3)*.
- [ ] **Safe Index Rollout:** Live index builds use `CREATE/DROP INDEX CONCURRENTLY` outside a transaction (Postgres) or `ALGORITHM=INPLACE, LOCK=NONE` with `lock_wait_timeout` (MySQL/MariaDB) *(PostgreSQL `CREATE INDEX`; MySQL Ch. 17.12.1; MariaDB Online DDL)*.
- [ ] **Write Overhead Considered:** Confirmed each proposed index's read benefit outweighs its `INSERT`/`UPDATE`/`DELETE` maintenance cost on write-heavy tables *(Winand, Ch. 8)*.
