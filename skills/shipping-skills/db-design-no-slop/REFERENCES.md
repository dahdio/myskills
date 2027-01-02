# Approved References & Rule Traceability Matrix (`db-design-no-slop`)

This skill is grounded **exclusively** in the eleven approved references below (the original nine PostgreSQL/SQLite/relational-theory sources plus the Official MySQL Reference Manual and Official MariaDB Documentation added for MySQL/MariaDB support). No other books, blogs, videos, Q&A sites, or secondary summaries are cited. Every rule in [SKILL.md](./SKILL.md), [checklists/design-review.md](./checklists/design-review.md), and [checklists/performance-review.md](./checklists/performance-review.md) traces directly to one or more entries in this table.

---

## 1. Approved Reference Catalog

| Ref ID | Author / Organization | Work | Approved Scope | Rules Backed |
| :--- | :--- | :--- | :--- | :--- |
| **REF-1** | Michael J. Hernandez | *Database Design for Mere Mortals: A Hands-On Guide to Relational Database Design* | Mission statement and objectives, subjects to tables, fields, keys, field specifications, relationships, business rules, views, final integrity review | Intake (Step 2), D-01, D-02, D-03, D-04, D-05, D-06, D-07, D-08, D-12 |
| **REF-2** | E. F. Codd | *A Relational Model of Data for Large Shared Data Banks* (1970); *Further Normalization of the Data Base Relational Model* (1972); Boyce–Codd Normal Form (1974) | Relational model, entity integrity, normal forms 1NF, 2NF, 3NF, BCNF | D-01, D-03, D-07 |
| **REF-3** | Bill Karwin | *SQL Antipatterns: Avoiding the Pitfalls of Database Programming* | Logical design, physical design, query, and application development SQL antipatterns | D-09, D-11, A-01 through A-22, P-06 |
| **REF-4** | Markus Winand | *SQL Performance Explained* & `use-the-index-luke.com` | B-tree index anatomy, `WHERE` clause & composite column order, function-based predicates, joins & N+1, clustering & index-organized (clustered) tables, covering/index-only scans, sorting/grouping, partial results & keyset (seek) pagination, index write overhead | Intake (Step 2), D-04, P-01, P-02, P-03, P-04, P-05, P-06, P-07, P-08, P-09, Guardrail 4 |
| **REF-5** | Martin Kleppmann | *Designing Data-Intensive Applications* — **Chapter 7: Transactions and Isolation ONLY** | Weak isolation levels (Read Committed, Snapshot Isolation / Repeatable Read), lost updates, write skew and phantoms, serializability (2PL, SSI) | T-01, T-02 |
| **REF-6** | Scott W. Ambler & Pramod J. Sadalage | *Refactoring Databases: Evolutionary Database Design* | Evolutionary database development, transition period (expand-migrate-contract), structural/data-quality/referential-integrity refactorings, reversible rollbacks, batched data migrations | Intake (Step 2), D-08, D-12, M-01, M-02, M-03, M-05, Guardrail 2 |
| **REF-7** | Dimitri Fontaine | *The Art of PostgreSQL* | PostgreSQL data types (`BIGINT` / `NUMERIC`, `TIMESTAMPTZ`, `TEXT`, `ENUM` vs lookup tables, `JSONB`), primary keys, constraints, SQL-first query design (avoiding N+1), PostgreSQL indexing & plans | Intake (Step 2), D-04, D-06, D-09, D-10, D-11, P-05 |
| **REF-8** | PostgreSQL Global Development Group | Official PostgreSQL Documentation (`https://www.postgresql.org/docs/current/`) | Ch. 3.4 Transactions, Ch. 5.4 Constraints & Foreign Keys, Ch. 8 Data Types (`numeric`, `timestamptz`, `enum`, `jsonb`), Ch. 9 System Info, Ch. 11 Indexes (`INCLUDE`, partial, expression, `CONCURRENTLY`), Ch. 13 Concurrency Control / Isolation / Locks, Ch. 14.1 `EXPLAIN (ANALYZE, BUFFERS)`, Ch. 20.11 `lock_timeout`/`statement_timeout`, Ch. 25 Vacuuming, Ch. 28 Monitoring (`pg_stat_user_indexes`), Ch. 53 System Catalogs (`pg_class`, `pg_index.indisvalid`), SQL Commands (`ALTER TABLE ... NOT VALID / VALIDATE CONSTRAINT`, `CREATE VIEW`, `INSERT ... ON CONFLICT`, `RETURNING`, `SAVEPOINT`), Appendix A (`25P02`, `40001`, `40P01`), Appendix F (`pg_stat_statements`) | Intake (Step 2), D-02, D-05, D-06, D-09, D-10, D-11, P-01, P-02, P-03, P-04, P-09, T-01, T-02, T-03, T-04, Section 7 (Portability), M-03, M-04, M-05, Guardrails 3 & 5 |
| **REF-9** | SQLite Consortium | Official SQLite Documentation (`https://www.sqlite.org/docs.html`) | Datatypes in SQLite & Type Affinity, `STRICT` Tables (3.37.0+), Foreign Key Support (`PRAGMA foreign_keys = ON`), Write-Ahead Logging (`PRAGMA journal_mode = WAL`), `PRAGMA busy_timeout`, Transaction & `BEGIN IMMEDIATE`, `SAVEPOINT`, `EXPLAIN QUERY PLAN`, Query Planning (partial, covering, expression indexes), `UPSERT` (`ON CONFLICT`, 3.24.0+), `RETURNING` (3.35.0+), JSON Functions & `jsonb` (3.45.0+), Date And Time Functions, `CREATE VIEW`, `sqlite_version()`, `sqlite_stat1` | Intake (Step 2), D-02, D-05, D-06, D-09, D-10, P-01, P-02, P-03, P-04, T-01, T-02, T-04, Section 7 (Portability), Guardrail 5 |
| **REF-10** | Oracle Corporation | Official MySQL 8.0 / 8.4 Reference Manual (`https://dev.mysql.com/doc/refman/8.4/en/`) | Ch. 7.1.11 Server SQL Modes (`STRICT_TRANS_TABLES`, `ONLY_FULL_GROUP_BY`), Ch. 10.3 Indexes & Ch. 10.8.2 `EXPLAIN` / `EXPLAIN ANALYZE` (8.0.18+) / `FORMAT=TREE`, Ch. 12.9 Unicode (`utf8mb4` vs `utf8mb3`), Ch. 13.1.3 `DECIMAL`, Ch. 13.2.2 `DATETIME` vs `TIMESTAMP` (2038 limit), Ch. 13.3.5 `ENUM`, Ch. 13.5 `JSON`, Ch. 15.1.15 Functional Key Parts (8.0.13+), Ch. 15.1.20.5–6 `FOREIGN KEY` & `CHECK` (enforced 8.0.16+, `NOT ENFORCED`), Ch. 15.2.7.2 `ON DUPLICATE KEY UPDATE`, Ch. 15.3.3 Implicit Commit on DDL, Ch. 15.3.4 `SAVEPOINT`, Ch. 17 InnoDB (Clustered PK 17.6.2.1, Isolation & Next-Key/Gap Locks 17.7, Deadlocks `ERROR 1213` 17.7.5, Online DDL `ALGORITHM=INSTANT/INPLACE, LOCK=NONE` 17.12.1), Ch. 28.3.38 `INFORMATION_SCHEMA.TABLES`, Ch. 29 Performance Schema, Ch. 30 `sys.schema_unused_indexes` / `schema_redundant_indexes` | Intake (Step 2), D-02, D-03, D-04, D-05, D-06, D-09, D-10, D-11, D-12, P-01, P-02, P-03, P-04, P-09, T-01, T-02, T-03, T-04, Section 7 (Portability), M-02, M-03, M-04, M-05, Guardrails 3 & 5 |
| **REF-11** | MariaDB Foundation / MariaDB plc | Official MariaDB Server Documentation (`https://mariadb.com/kb/en/documentation/`) | `SQL_MODE`, Storage Engines (`InnoDB` vs `MyISAM`), Character Sets (`utf8mb4`), Data Types (`DECIMAL`, `DATETIME`, `TIMESTAMP`, `JSON` alias for `LONGTEXT` + `JSON_VALID`, `UUID` 10.7+), `CONSTRAINT` / `CHECK` (enforced 10.2.1+), Foreign Keys, Generated Columns (`VIRTUAL`/`PERSISTENT`) & Indexes, `ANALYZE` / `ANALYZE FORMAT=JSON`, `INSERT`/`DELETE` `RETURNING` (10.0.5+ / 10.5.0+), `INSERT ... ON DUPLICATE KEY UPDATE`, Transactions & Implicit Commit on DDL, `SAVEPOINT`, InnoDB Lock Modes & Online DDL (`ALGORITHM=INSTANT/NOCOPY/INPLACE, LOCK=NONE`), `INFORMATION_SCHEMA.TABLES` & `INDEX_STATISTICS` | Intake (Step 2), D-02, D-03, D-04, D-05, D-06, D-09, D-10, D-11, D-12, P-01, P-02, P-03, P-04, P-09, T-01, T-02, T-03, T-04, Section 7 (Portability), M-02, M-04, M-05, Guardrails 3 & 5 |

---

## 2. Detailed Chapter / Concept Mapping by Rule

### Intake (Section 2)
- Schema/migration inventory & current-state analysis -> **Hernandez** Ch. 4; **Ambler & Sadalage** Ch. 1.
- Engine/version, `sql_mode`, storage engine, & stats inspection -> **PostgreSQL Docs** Ch. 9, 28, 53, Appendix F; **SQLite Docs** (`sqlite_version()`, `sqlite_stat1`); **MySQL Docs** Ch. 7.1.11, 17, 28.3.38, 29, 30; **MariaDB Docs** (`SQL_MODE`, Storage Engines, `INFORMATION_SCHEMA.TABLES`).
- Query call-site & hot-path discovery -> **Winand** Ch. 1 & 3; **Fontaine** (*SQL Toolbox*).
- Missing business rule / volume escalation -> **Hernandez** Ch. 5 & 11.

### Design Review (Section 3)
- **D-01 (One subject per table):** **Hernandez** Ch. 4–5; **Codd** (1970).
- **D-02 (Views):** **Hernandez** Ch. 12; **PostgreSQL**, **SQLite**, **MySQL**, **MariaDB Docs** (`CREATE VIEW`).
- **D-03 (Primary keys):** **Hernandez** Ch. 8; **Codd** (1970 Entity Integrity); **MySQL Docs** Ch. 17.6.2.1 (InnoDB Clustered Index).
- **D-04 (Natural vs. surrogate keys & InnoDB clustered PK):** **Hernandez** Ch. 8; **Fontaine** (*Primary Keys*); **Winand** Ch. 5 (*Index-Organized Tables*); **MySQL Docs** Ch. 17.6.2.1.
- **D-05 (Foreign keys + explicit `ON DELETE`):** **Hernandez** Ch. 10; **PostgreSQL Docs** Ch. 5.4.5; **SQLite Docs** (*Foreign Key Support*); **MySQL Docs** Ch. 15.1.20.5; **MariaDB Docs** (*Foreign Keys*).
- **D-06 (`NOT NULL`, `CHECK`, `UNIQUE`):** **Hernandez** Ch. 7 & 11; **Fontaine** (*Constraints*); **PostgreSQL Docs** Ch. 5.4; **SQLite Docs**; **MySQL Docs** Ch. 15.1.20.6 (`CHECK` 8.0.16+); **MariaDB Docs** (*CONSTRAINT*, 10.2.1+).
- **D-07 (1NF, 2NF, 3NF, BCNF):** **Codd** (1970, 1972); Boyce & Codd (1974); **Hernandez** Ch. 6–7 & 13.
- **D-08 (Documented deliberate denormalization):** **Hernandez** Ch. 13; **Ambler & Sadalage** Ch. 6.
- **D-09 (Money precision):** **Karwin** Ch. 10; **Fontaine** (*Numbers*); **PostgreSQL Docs** Ch. 8.1; **SQLite Docs**; **MySQL Docs** Ch. 13.1.3; **MariaDB Docs** (*DECIMAL*).
- **D-10 (Timestamps, UTC, 2038 safety):** **Fontaine** (*Date/Time*); **PostgreSQL Docs** Ch. 8.5; **SQLite Docs**; **MySQL Docs** Ch. 13.2.2; **MariaDB Docs** (*DATETIME*, *TIMESTAMP*).
- **D-11 (Lookup tables vs. enums & `utf8mb4`):** **Karwin** Ch. 11; **Fontaine** (*Enums*); **PostgreSQL Docs** Ch. 8.7; **MySQL Docs** Ch. 12.9 & 13.3.5; **MariaDB Docs** (*Character Sets*).
- **D-12 (Audit columns & active-row uniqueness):** **Hernandez** Ch. 7 & 13; **Ambler & Sadalage** Ch. 7; **MySQL/MariaDB Docs** (generated columns + `UNIQUE`).

### Antipattern Scan (Section 4)
- **A-01 through A-22:** **Karwin**, *SQL Antipatterns* (Ch. 2–19, 21–24), with engine-specific enforcement notes from **PostgreSQL**, **SQLite**, **MySQL**, and **MariaDB Docs**.

### Performance Review (Section 5)
- **P-01 (`EXPLAIN` plans):** **Winand** Ch. 1 & Appendix; **PostgreSQL Docs** Ch. 14.1; **SQLite Docs** (`EXPLAIN QUERY PLAN`); **MySQL Docs** Ch. 10.8.2 (`EXPLAIN ANALYZE` 8.0.18+, `FORMAT=TREE`); **MariaDB Docs** (`ANALYZE FORMAT=JSON`).
- **P-02 (Composite index order):** **Winand** Ch. 2; **PostgreSQL Docs** Ch. 11.3; **SQLite Docs**; **MySQL Docs** Ch. 10.3.6; **MariaDB Docs**.
- **P-03 (Covering & partial indexes):** **Winand** Ch. 2 & 5; **PostgreSQL Docs** Ch. 11.8–11.9; **SQLite Docs**; **MySQL Docs** Ch. 10.3.1; **MariaDB Docs**.
- **P-04 (Expression/functional indexes & sargable predicates):** **Winand** Ch. 2; **PostgreSQL Docs** Ch. 11.7; **SQLite Docs**; **MySQL Docs** Ch. 15.1.15 (8.0.13+); **MariaDB Docs** (*Generated Columns*).
- **P-05 (N+1 queries):** **Winand** Ch. 4; **Fontaine** (*SQL First*).
- **P-06 (`SELECT *`):** **Winand** Ch. 5; **Karwin** Ch. 19.
- **P-07 (`OFFSET` vs. keyset pagination):** **Winand** Ch. 6 & `use-the-index-luke.com` (*No Offset*).
- **P-08 (Unbounded scans):** **Winand** Ch. 3 & 6.
- **P-09 (Unused, invalid, duplicate indexes & FK indexes):** **Winand** Ch. 8; **PostgreSQL Docs** Ch. 28.2 & 53; **MySQL Docs** Ch. 30.4.3.29 & 15.1.20.5; **MariaDB Docs** (*User Statistics*, *Foreign Keys*).

### Transactions (Section 6)
- **T-01 (Isolation levels, snapshot reads, InnoDB gap locks):** **Kleppmann** Ch. 7 (*Weak Isolation Levels*, *Lost Updates*, *Write Skew and Phantoms*, *Serializability*); **PostgreSQL Docs** Ch. 13.2; **MySQL Docs** Ch. 17.7.2.1; **MariaDB Docs** (*SET TRANSACTION*).
- **T-02 (Lock scope, timeouts & deadlock retries):** **Kleppmann** Ch. 7; **PostgreSQL Docs** Ch. 13.3 & 20.11; **SQLite Docs** (*Transaction*, `busy_timeout`); **MySQL Docs** Ch. 17.7.5 (`ERROR 1213`, `innodb_lock_wait_timeout`); **MariaDB Docs** (*InnoDB Lock Modes*).
- **T-03 (Aborted `25P02` & MySQL/MariaDB implicit DDL commit):** **PostgreSQL Docs** Ch. 3.4 & Appendix A (`25P02`); **MySQL Docs** Ch. 15.3.3; **MariaDB Docs** (*Transactions: Implicit Commit*).
- **T-04 (`SAVEPOINT`):** **PostgreSQL**, **SQLite**, **MySQL** (Ch. 15.3.4), & **MariaDB Docs**.

### Cross-Engine Portability (Section 7)
- Types/`STRICT`/`sql_mode`/`utf8mb4`, `FK`/`CHECK` enforcement versions, Upserts (`ON CONFLICT` vs `ON DUPLICATE KEY UPDATE`), `RETURNING` (Postgres, SQLite 3.35.0+, MariaDB `INSERT`/`DELETE` 10.5.0+/10.0.5+, absent in MySQL), Concurrency/WAL/Gap Locks/Implicit DDL Commit, `JSON`/`JSONB` -> **Official PostgreSQL, SQLite, MySQL & MariaDB Docs**.

### Migration Playbook (Section 8)
- **M-01 (Expand, migrate, contract):** **Ambler & Sadalage** Ch. 1–2.
- **M-02 (Reversible migrations & non-transactional DDL):** **Ambler & Sadalage** Ch. 2–3; **MySQL Docs** Ch. 15.3.3; **MariaDB Docs**.
- **M-03 (Batched backfills):** **Ambler & Sadalage** Ch. 4; **PostgreSQL Docs** Ch. 13.3 & 25; **MySQL Docs** Ch. 17.7.
- **M-04 (`CREATE INDEX CONCURRENTLY` & InnoDB Online DDL):** **PostgreSQL Docs** (`CREATE INDEX CONCURRENTLY`, `pg_index`); **MySQL Docs** Ch. 17.12.1 (`ALGORITHM=INSTANT/INPLACE, LOCK=NONE`); **MariaDB Docs** (*InnoDB Online DDL*).
- **M-05 (Bad-data pre-flight & staged constraint validation):** **Ambler & Sadalage** Ch. 7; **PostgreSQL Docs** (`NOT VALID` / `VALIDATE CONSTRAINT`); **MySQL Docs** Ch. 15.1.20.6 (`NOT ENFORCED`).
