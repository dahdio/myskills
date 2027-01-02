# Approved References & Rule Traceability Matrix (`offline-sync-no-slop`)

This skill is grounded **exclusively** in the five official specifications and books below.

| Ref ID | Author / Organization | Work | Approved Scope | Rules Backed |
| :--- | :--- | :--- | :--- | :--- |
| **REF-1** | **W3C & MDN** | **W3C Service Workers Specification** (`https://w3c.github.io/ServiceWorker/`) & **MDN Service Worker / `Clear-Site-Data` Docs** | Service Worker lifecycle (`install`, `waiting`, `activate`, `skipWaiting`, `clients.claim`), Cache API versioning & eviction, `Clear-Site-Data` header | Intake, OF-05, OF-06, OF-07 |
| **REF-2** | **W3C** | **IndexedDB 3.0 Specification** (`https://w3c.github.io/IndexedDB/`) & **Web Locks API** | Transactional durable client-side storage vs. volatile/quota-limited `localStorage`, cross-tab lock coordination (`navigator.locks`) | Intake, OF-01, OF-02 |
| **REF-3** | **IETF** | **RFC 9110** (*HTTP Semantics*) | Conditional Requests (`ETag`, `If-Match`), `409 Conflict`, `412 Precondition Failed`, `401 Unauthorized`, `429`/`503` + `Retry-After` | Intake, OF-02, OF-03, OF-04 |
| **REF-4** | Martin Kleppmann | ***Designing Data-Intensive Applications*** | Ch. 5 Replication (Detecting Concurrent Writes, Last-Write-Wins data-loss hazards, causal order); Ch. 7 Transactions (Optimistic Concurrency Control) | Intake, OF-01, OF-02, OF-04 |
| **REF-5** | **OWASP** | **Application Security Verification Standard (ASVS v4.0.3)** | V3.3 Session Termination (client cleanup on logout), V8.2 Client-Side Data Protection (preventing sensitive data leakage in browser storage/caches) | Intake, OF-05, OF-07 |
