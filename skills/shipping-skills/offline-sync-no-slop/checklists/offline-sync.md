# Offline-First Queue, Sync & Service Worker Checklist (`offline-sync-no-slop`)

Tick each item only after inspecting code (`file:line`) or executing offline-to-reconnect tests locally.

## 1. Durable Queue & Replay Order
- [ ] **OF-01:** Offline writes persist durably across page reload/crash (IndexedDB/SQLite preferred; quota errors handled visibly) with a permanent `Idempotency-Key` / `clientKey` generated once at enqueue time *(W3C IndexedDB 3.0; Kleppmann Ch. 5)*.
- [ ] **OF-02:** Dependent mutations replay strictly in FIFO causal order (zero `Promise.all` unordered flush) with cross-tab single-flight locking (`navigator.locks`) and exponential backoff honoring `Retry-After` *(Kleppmann Ch. 5; RFC 9110)*.
- [ ] **OF-03:** Permanent `4xx` errors quarantine items into a visible operator recovery UI (no infinite loop, no silent drop); `401` pauses sync intact until re-authentication *(RFC 9110)*.

## 2. Optimistic Concurrency & Conflict Resolution
- [ ] **OF-04:** Shared mutable records send `expectedVersion` / `If-Match` and handle `409`/`412` with explicit reload/merge UX—never silent Last-Write-Wins on financial or stock writes *(RFC 9110; Kleppmann Ch. 5 & 7)*.

## 3. Service Worker Safety
- [ ] **OF-05:** Service Worker never caches mutating requests or unisolated authenticated `/api/*` JSON responses *(W3C Service Workers Spec; OWASP ASVS V8.2)*.
- [ ] **OF-06:** Cache names are build-versioned, `activate` deletes obsolete caches, and `index.html` navigation avoids trapping users on stale JS bundles *(W3C Service Workers Spec)*.

## 4. Shared-Device Logout Hygiene
- [ ] **OF-07:** Queued items are scoped by `(userId, tenantId, branchId)` so User B can never replay User A's queue; logout warns on unsynced items and clears read caches/PII *(OWASP ASVS V3.3 & V8.2; MDN `Clear-Site-Data`)*.

## 5. Offline-to-Reconnect Drills Passed
- [ ] Offline enqueue + hard reload preserves all items and identical `Idempotency-Key`s.
- [ ] Two-tab reconnect flushes strictly once in FIFO order.
- [ ] Two-device edit triggers `409`/`412` conflict UI without silent overwrite.
- [ ] `401` expired session pauses queue without losing items; User A -> User B switch leaks `0` cached PII and replays `0` cross-user mutations.
