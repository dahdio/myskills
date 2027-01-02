---
name: offline-sync-no-slop
description: >-
  Audit and harden offline-first PWAs, POS terminals, and mobile clients for durable
  local queues, deterministic FIFO replay order, optimistic concurrency (409/412 conflict
  resolution), safe Service Worker caching and version upgrades, shared-device logout
  PII cleanup, and offline-to-reconnect storm resilience.
---

# Offline-First Queue, Sync & Service Worker Skill (`offline-sync-no-slop`)

Verify that client applications running on flaky Wi-Fi or mobile data never silently drop user writes, never corrupt server state with blind Last-Write-Wins overwrites, never crash on stale Service Worker bundles, and never leak previous-user data on shared tablets or POS devices.

**Scope boundary:** This skill owns **client-side durable offline queues, replay ordering, optimistic concurrency/conflict UX, Service Worker caching & updates, and shared-device client storage hygiene**. Server-side deduplication and `Idempotency-Key` enforcement belong to `idempotency-no-slop`; payment lifecycle belongs to `ship-product-no-slop`; server auth/RBAC belongs to `auth-multitenant-no-slop`.

**Supporting files:**
- Tick-box audit checklist: [checklists/offline-sync.md](./checklists/offline-sync.md)
- Standardized 5-part audit report template: [templates/offline-audit-report.md](./templates/offline-audit-report.md)
- Worked example (volatile `localStorage` queue + stale SW caching authenticated API + silent 409 overwrite -> fix -> offline-reconnect proof): [examples/01-offline-queue-conflict-and-sw-safety.md](./examples/01-offline-queue-conflict-and-sw-safety.md)
- Approved references & rule-to-source matrix: [REFERENCES.md](./REFERENCES.md)

---

## 1. When to Use

Load this skill whenever building or auditing:
- Offline-capable PWAs, POS screens, field-service apps, or mobile apps with local queues (`offlineQueue`, `IndexedDB`, `localStorage`, SQLite local cache)
- Service Workers (`sw.js`, Workbox, Vite PWA)
- Multi-device optimistic concurrency (`version`, `ETag` / `If-Match`, `409 Conflict` / `412 Precondition Failed`)
- Shared tablets/terminals where multiple staff roles sign in and out on the same device

---

## 2. Intake (Read-Only)

Locate and record exact file paths for:
1. **Local queue & persistence layer:** `offlineQueue.*`, `IndexedDB` / Dexie / `localStorage` wrappers, sync managers, retry/backoff loops. *(Ref: W3C IndexedDB 3.0 Spec.)*
2. **Service Worker & caching rules:** `public/sw.js`, Workbox config, `Cache-Control` headers, manifest & registration code. *(Ref: W3C Service Workers Spec & MDN Web Docs.)*
3. **Conflict & version handling:** `version` / `expectedVersion` / `ETag` / `If-Match` fields on mutations and `409`/`412`/`401` replay handlers. *(Ref: RFC 9110; Kleppmann DDIA Ch. 5 & Ch. 7.)*
4. **Logout, tenant/branch switch, and shared-device cleanup:** What local caches, queues, and Service Worker caches are cleared on sign-out or user switch. *(Ref: OWASP ASVS V3.3 & V8.2.)*

---

## 3. Durable Offline Queue & Replay Ordering

- **Rule OF-01 — Durable transactional queue with persistent client operation IDs** *(W3C IndexedDB 3.0 Spec; Kleppmann DDIA Ch. 5)*:
  - **What to check:** Queued offline writes are persisted atomically (IndexedDB or local SQLite—never in-memory arrays only, and flag `localStorage` if payloads can exceed 5 MB quota or suffer cross-tab race corruption), stamped with a **permanent client-generated `clientKey` / `Idempotency-Key` at enqueue time** (never regenerated on retry; server enforcement verified via `idempotency-no-slop`), and survive browser refresh/crash.
  - **How to detect:** Queue 3 mutations while offline, hard-reload the tab, and inspect persisted queue state and `Idempotency-Key` values before and after reconnect.
  - **Expected result:** All 3 mutations survive reload with identical keys; quota errors surface a visible alert instead of silent loss.
- **Rule OF-02 — Deterministic per-entity FIFO replay with single-flight sync lock** *(Kleppmann DDIA Ch. 5 "Detecting Concurrent Writes"; W3C IndexedDB / Web Locks API)*:
  - **What to check:** Sync drains dependent actions for the same entity (e.g., `open_visit` -> `place_order` -> `add_payment`) strictly in causal FIFO order—never firing the entire queue concurrently with `Promise.all()`, which causes child requests to arrive before parents! Across multiple open tabs, a sync lock (e.g., `navigator.locks` or leader lease) prevents two tabs from flushing the same queue simultaneously.
  - **How to detect:** Inspect sync flush code for `Promise.all(queue.map(...))` or missing cross-tab lock; trigger `online` event in 2 open tabs simultaneously.
  - **Expected result:** Strict FIFO per-entity order; single-flight flush across tabs; retryable network/`5xx`/`429` errors stop dependent mutations and back off exponentially with jitter (honoring `Retry-After` per RFC 9110).
- **Rule OF-03 — Separate permanent `4xx` / `401` errors from transient offline errors** *(RFC 9110 "Status Codes")*:
  - **What to check:** A permanent business rejection (`400`, `403`, `422`) never infinite-loops and never silently discards the user's queued item—it quarantines the item into a visible "Needs Review / Failed Sync" state so the user can inspect, retry, or discard it. On `401 Unauthorized` (expired session), sync pauses cleanly and prompts re-authentication **without deleting unsynced queued work**.
  - **How to detect:** Enqueue a mutation while offline, invalidate the session (or reject with `400`/`422`), reconnect, and inspect queue UI and network traffic.
  - **Expected result:** Zero infinite retry loops; zero silent deletion of unsynced orders/payments; clear operator recovery UI.

---

## 4. Optimistic Concurrency & Conflict Resolution

- **Rule OF-04 — Explicit version/ETag checks (`409` / `412`), never silent Last-Write-Wins on money/stock** *(RFC 9110 "Conditional Requests: If-Match", `409 Conflict`, `412 Precondition Failed`; Kleppmann DDIA Ch. 5 "Last Write Wins" & Ch. 7 "Optimistic Concurrency Control")*:
  - **What to check:** Offline mutations targeting shared mutable records (open bills, inventory counts, shift closes, table states) carry the base `expectedVersion` (or `If-Match: "<etag>"`). When Device B modifies the record first, Device A's replayed write receives `409 Conflict` / `412 Precondition Failed` and presents a clear conflict-resolution flow (reload latest server state + explicit merge/retry decision)—never silently overwriting Device B's update.
  - **How to detect:** Edit the same bill/stock count on Device A (offline) and Device B (online), then reconnect Device A.
  - **Expected result:** Server returns `409`/`412`; Device A preserves Device B's data and prompts explicit resolution.

---

## 5. Service Worker Caching & Version Upgrade Safety

- **Rule OF-05 — NEVER cache authenticated API/JSON responses or mutating requests in public SW caches** *(W3C Service Workers Spec; OWASP ASVS V8.2 "Client-Side Data Protection")*:
  - **What to check:** Service Worker `fetch` handler only caches static versioned assets (JS/CSS/fonts/icons/app shell), NEVER `POST`/`PUT`/`DELETE` responses and NEVER authenticated `/api/*` responses unless explicitly isolated, encrypted/scoped per user, and purged on logout.
  - **How to detect:** Inspect `sw.js` `fetch` event listener and `caches.open(...)` keys in DevTools / source code.
  - **Expected result:** Zero authenticated `/api/*` responses leaked across users via shared Cache Storage; mutating requests always pass through network/offline queue.
- **Rule OF-06 — Safe Service Worker version upgrades & old-cache eviction** *(W3C Service Workers Spec "Lifecycle" — `install`, `activate`, `skipWaiting`)*:
  - **What to check:** Cache names include an explicit build hash/version; the `activate` handler deletes obsolete cache buckets; `index.html` / navigation uses network-first (or controlled update prompt) so clients never run a week-old JS bundle against a changed API schema, and `skipWaiting()` does not tear down lazy-loaded chunks mid-session without prompting reload.
  - **How to detect:** Inspect `sw.js` `CACHE_NAME`, `activate` cleanup loop, and navigation fetch strategy (`cache-first` on `index.html` with no revalidation = **BUG**).
  - **Expected result:** Deploying a new build cleanly retires old caches and prompts/transitions clients without chunk `404` crashes.

---

## 6. Shared-Device Logout & Client Storage Hygiene

- **Rule OF-07 — Complete local cache & PII wipe on logout / user switch (with unsynced-queue guard)** *(OWASP ASVS V3.3 & V8.2; MDN `Clear-Site-Data`)*:
  - **What to check:** On shared POS tablets/browsers, logging out or switching tenant/user:
    1. Warns clearly if unsynced offline mutations remain in the queue (so Cashier A does not accidentally flush Cashier A's actions under Cashier B's session!).
    2. Scopes queued items by `(userId, tenantId, branchId)` so User B's session NEVER replays User A's queued writes.
    3. Clears user-specific `localStorage`, `sessionStorage`, `IndexedDB` read caches, and Cache API entries on logout (and optionally sends `Clear-Site-Data: "cache", "storage"` when queue is empty).
  - **How to detect:** Log in as Cashier A, cache data + enqueue an offline item, log out, log in as Cashier B on the same browser, and inspect storage + replay behavior.
  - **Expected result:** Zero data from Cashier A visible to Cashier B; Cashier A's queued items cannot execute under Cashier B's credentials.

---

## 7. Prove It — Mandatory Offline-to-Reconnect Tests (Local Env Only)

1. **Offline Reload Persistence:** Go offline -> enqueue 3 dependent mutations -> hard reload -> verify all 3 persist with unchanged `Idempotency-Key`s.
2. **Reconnect Storm (2 Tabs):** Open 2 tabs -> go online -> verify FIFO order and `1` server execution per queued item (zero double-flush).
3. **Two-Device Conflict (`409`):** Mutate same record online on Device B and offline on Device A -> reconnect Device A -> verify `409` caught and surfaced cleanly (no silent overwrite).
4. **Expired Session (`401`) Offline Replay:** Expire session while offline -> reconnect -> verify queue pauses intact and does not drop items.
5. **Shared-Device Logout Isolation:** Switch from User A to User B -> verify zero User A cached PII and zero cross-user queue replay.

---

## 8. Output Format (Always Five Parts)

Use [templates/offline-audit-report.md](./templates/offline-audit-report.md):
- **a. Offline & Sync Surface Matrix:** Component/File, Storage, Replay Order, Conflict Handling, Logout Cleanup, Status.
- **b. Confirmed Issues:** Severity, Failure Mode, Rule & Reference, Files and lines, Fix diff.
- **c. Offline-to-Reconnect Test Results:** Scenario, Expected, Actual, Status.
- **d. Remaining Risks & Missing Offline UX Decisions (conflict policy, max offline age, shared-device logout policy).**
- **e. Exact Commands Run & Anything Not Verified.**

---

## 9. Guardrails (Non-Negotiable)

1. **Never test offline replay storms or cache wipes against production.**
2. **Never silently drop unsynced customer/POS mutations** on `401`, `409`, or `4xx` errors.
3. **Never allow User B's session to replay User A's offline queue** on a shared device.
4. **Show every client/SW/server change as a reviewable diff.**
