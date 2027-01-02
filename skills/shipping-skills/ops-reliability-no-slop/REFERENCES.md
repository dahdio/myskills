# Approved References & Rule Traceability Matrix (`ops-reliability-no-slop`)

This skill is grounded **exclusively** in the six official sources below.

| Ref ID | Author / Organization | Work | Approved Scope | Rules Backed |
| :--- | :--- | :--- | :--- | :--- |
| **REF-1** | Beyer, Jones, Petoff, Murphy (Google) | ***Site Reliability Engineering*** (`https://sre.google/sre-book/table-of-contents/`) | Ch. 6 Monitoring Distributed Systems, Ch. 8 Release Engineering, Ch. 15 Postmortem Culture, Ch. 17 Testing for Reliability (Disaster Testing), Ch. 22 Addressing Cascading Failures | Intake, OP-02, OP-03, OP-04, OP-05, OP-06, OP-08 |
| **REF-2** | Heroku / Twelve-Factor Authors | ***The Twelve-Factor App*** (`https://12factor.net/`) | III. Config, VII. Port Binding, VIII. Concurrency, IX. Disposability (fast startup, graceful shutdown on `SIGTERM`), XI. Logs (event streams to `stdout`) | Intake, OP-03, OP-04, OP-07 |
| **REF-3** | PostgreSQL Global Development Group | **Official PostgreSQL Documentation** (`https://www.postgresql.org/docs/current/`) | Ch. 26 Backup and Restore (`pg_dump`, `pg_restore`, `pg_basebackup`, WAL archiving / PITR), Ch. 20.11 `statement_timeout` / `lock_timeout` | Intake, OP-01, OP-02, OP-06 |
| **REF-4** | SQLite Consortium | **Official SQLite Documentation** (`https://www.sqlite.org/backup.html`) | Online Backup API & `VACUUM INTO` (safe consistent live backups vs. unsafe raw file copy under WAL) | Intake, OP-01, OP-02 |
| **REF-5** | Oracle Corporation | **Official MySQL 8.0 / 8.4 Reference Manual** (`https://dev.mysql.com/doc/refman/8.4/en/backup-and-recovery.html`) | Ch. 9 Backup and Recovery (`mysqldump --single-transaction`, binary-log PITR) | Intake, OP-01, OP-02 |
| **REF-6** | **OWASP** | **OWASP Logging Cheat Sheet** (`https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html`) | Structured security/ops logging, forbidding passwords, session tokens, secrets, and unmasked PII in logs | Intake, OP-07 |
