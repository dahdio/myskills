# Approved References & Rule Traceability Matrix (`idempotency-no-slop`)

This skill is grounded **exclusively** in the eight approved references below. No other blogs, tutorials, forum answers, videos, or secondary summaries are cited. Every rule in [SKILL.md](./SKILL.md), [checklists/idempotency.md](./checklists/idempotency.md), and [examples/01-check-then-insert-webhook-race.md](./examples/01-check-then-insert-webhook-race.md) traces directly to one or more entries below.

---

## 1. Approved Reference Catalog

| Ref ID | Author / Organization | Work | Approved Scope | Rules Backed |
| :--- | :--- | :--- | :--- | :--- |
| **REF-1** | Stripe | **Stripe Official Documentation** (`https://docs.stripe.com`) — *Idempotent Requests* (`Idempotency-Key`) & *Webhooks Best Practices* (duplicate events, event ordering) | `Idempotency-Key` header, key reuse on retry, request parameter comparison, duplicate webhook delivery, out-of-order event handling (timestamps & object re-fetch) | I-01, I-03, I-04, I-05, I-08, Step 10 (Parallel Scenarios) |
| **REF-2** | Brandur Leach (Stripe Engineering) | *"Designing robust and predictable APIs with idempotency"* (`https://stripe.com/blog/idempotency`) | Atomic phase transitions, recovery points, storing idempotency keys & request fingerprints with cached responses, distinguishing concurrent in-flight conflicts (`409`) and transient vs. permanent errors | Intake (Sec. 2), I-04, I-05 |
| **REF-3** | IETF HTTPAPI Working Group | **IETF Draft: "The Idempotency-Key HTTP Header Field"** (`draft-ietf-httpapi-idempotency-key-header`) | `Idempotency-Key` HTTP header specification, request fingerprinting, `400 Bad Request` (missing/malformed key), `409 Conflict` (concurrent in-flight request with same key), `422 Unprocessable Content` (key reused with different payload) | I-04, I-05 |
| **REF-4** | PostgreSQL Global Development Group | **Official PostgreSQL Documentation** (`https://www.postgresql.org/docs/current/`) | Unique constraints & partial unique indexes (`CREATE UNIQUE INDEX ... WHERE`), `INSERT ... ON CONFLICT DO NOTHING / DO UPDATE`, `SELECT ... FOR UPDATE` & `FOR UPDATE SKIP LOCKED`, advisory locks (`pg_advisory_xact_lock`, `pg_try_advisory_xact_lock`), transaction isolation (`READ COMMITTED`, `REPEATABLE READ`, `SERIALIZABLE`, `SQLSTATE 23505`, `40001`) | Non-Negotiable Principle 2, I-01, I-02, I-03, I-05, I-06, I-07, I-08 |
| **REF-5** | SQLite Consortium | **Official SQLite Documentation** (`https://www.sqlite.org/docs.html`) | `UNIQUE` constraints & partial unique indexes, `INSERT OR IGNORE` and `UPSERT` (`INSERT ... ON CONFLICT DO NOTHING / DO UPDATE`, 3.24.0+), transactions & locking (`BEGIN IMMEDIATE`, `PRAGMA busy_timeout`, `WAL`, `SQLITE_CONSTRAINT_UNIQUE`, `changes()`) | Non-Negotiable Principle 2, I-01, I-02, I-03, I-05, I-06, I-07, I-08 |
| **REF-6** | Martin Kleppmann | ***Designing Data-Intensive Applications*** | Idempotence & end-to-end exactly-once effects (Ch. 11), race conditions, read-modify-write & write skew anomalies (Ch. 7), event ordering & causal/timestamp monotonicity (Ch. 5, Ch. 9, Ch. 11) | Non-Negotiable Principles 1 & 2, Intake (Sec. 2), I-02, I-03, I-06, I-08, Step 10 |
| **REF-7** | Gregor Hohpe & Bobby Woolf | ***Enterprise Integration Patterns*** | Idempotent Receiver (tracking processed message IDs), Guaranteed Delivery (persistent messaging across crashes), Dead Letter Channel (quarantining poison/permanently failing messages) | Intake (Sec. 2), I-01, I-02, I-07 |
| **REF-8** | Chris Richardson | ***Microservices Patterns*** | Transactional Outbox pattern (writing outbox rows in the same local ACID transaction as business state changes + Message Relay delivering outbox rows reliably) | I-07 |

---

## 2. Rule-to-Reference Mapping Summary

- **Non-Negotiable Principle 1 (No sequential replay as concurrency proof):** REF-6 (Kleppmann Ch. 7)
- **Non-Negotiable Principle 2 (No app-level `SELECT`-then-`INSERT`):** REF-4 (PostgreSQL Docs), REF-5 (SQLite Docs), REF-6 (Kleppmann Ch. 7 & Ch. 11)
- **Section 2 (Intake):** REF-2 (Brandur Leach), REF-6 (Kleppmann Ch. 11), REF-7 (Hohpe & Woolf)
- **Section 3 (Incoming Events — `I-01`, `I-02`):** REF-1 (Stripe Webhooks), REF-4 (PostgreSQL `UNIQUE` & `ON CONFLICT`), REF-5 (SQLite `UNIQUE`, `INSERT OR IGNORE`, `UPSERT`), REF-6 (Kleppmann Ch. 7 & 11), REF-7 (Hohpe & Woolf *Idempotent Receiver* & *Dead Letter Channel*)
- **Section 4 (Fulfillment — `I-03`):** REF-1 (Stripe Webhooks), REF-4 (PostgreSQL Docs), REF-5 (SQLite Docs), REF-6 (Kleppmann Ch. 11 *End-to-End Idempotence*)
- **Section 5 (Outbound Calls — `I-04`):** REF-1 (Stripe *Idempotent Requests*), REF-2 (Brandur Leach *Recovery Points*), REF-3 (IETF `Idempotency-Key` Draft)
- **Section 6 (User-Triggered Duplicates — `I-05`):** REF-1 (Stripe Docs), REF-2 (Brandur Leach), REF-3 (IETF Draft `400`/`409`/`422`), REF-4 (PostgreSQL Partial Unique Indexes), REF-5 (SQLite Partial Unique Indexes)
- **Section 7 (Background Jobs — `I-06`):** REF-4 (PostgreSQL `FOR UPDATE SKIP LOCKED`, `pg_try_advisory_xact_lock`), REF-5 (SQLite `BEGIN IMMEDIATE`, `busy_timeout`), REF-6 (Kleppmann Ch. 7)
- **Section 8 (Side Effects / Outbox — `I-07`):** REF-4 (PostgreSQL Docs), REF-5 (SQLite Docs), REF-7 (Hohpe & Woolf *Guaranteed Delivery* & *Dead Letter Channel*), REF-8 (Chris Richardson *Transactional Outbox*)
- **Section 9 (Ordering — `I-08`):** REF-1 (Stripe Webhooks *Order of Events*), REF-4 (PostgreSQL Docs), REF-5 (SQLite Docs), REF-6 (Kleppmann Ch. 5, 9, 11)
- **Section 10 (Parallel Proof — 50–100 rounds):** REF-1 (Stripe Docs), REF-6 (Kleppmann Ch. 7)
