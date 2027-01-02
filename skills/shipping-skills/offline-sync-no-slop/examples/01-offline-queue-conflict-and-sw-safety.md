# Worked Example: Unordered `Promise.all` Offline Flush & Cross-User Queue Leak

## 1. Flawed Code (Before)
`src/lib/offlineQueue.ts` stores queued mutations globally without `userId`/`tenantId`, flushes them concurrently via `Promise.all` (breaking parent->child order and double-sending across 2 open tabs), and deletes items even on `401` or `409`:

```ts
// src/lib/offlineQueue.ts (BUGGY)
24: export async function flushQueue() {
25:   const items = loadQueue(); // shared across all users on the tablet!
26:   await Promise.all(
27:     items.map(async (item) => {
28:       // BUG 1: unordered parallel flush; BUG 2: fresh key on retry; BUG 3: drops item on 401/409!
29:       await fetch(item.url, {
30:         method: "POST",
31:         headers: { "Content-Type": "application/json", "Idempotency-Key": crypto.randomUUID() },
32:         body: JSON.stringify(item.body),
33:       });
34:       removeItem(item.id);
35:     })
36:   );
37: }
```

## 2. Finding
- **Severity:** `critical`
- **Rule & Reference:** **OF-01, OF-02, OF-03, OF-04, OF-07** — *W3C IndexedDB / Web Locks API*; *RFC 9110 (`401`/`409`/`412`)*; *Kleppmann DDIA Ch. 5 & Ch. 7*; *OWASP ASVS V3.3 & V8.2*.
- **Root cause:** Regenerating `Idempotency-Key` inside `flushQueue` breaks server deduplication; `Promise.all` replays child mutations before parents and races across tabs; unconditionally calling `removeItem` drops unsynced POS orders on `401`/`409`; omitting `userId`/`tenantId` lets Cashier B flush Cashier A's queue.

## 3. Fix Diff
```diff
--- a/src/lib/offlineQueue.ts
+++ b/src/lib/offlineQueue.ts
@@ -24,14 +24,37 @@
-export async function flushQueue() {
-  const items = loadQueue();
-  await Promise.all(
-    items.map(async (item) => {
-      await fetch(item.url, {
-        method: "POST",
-        headers: { "Content-Type": "application/json", "Idempotency-Key": crypto.randomUUID() },
-        body: JSON.stringify(item.body),
-      });
-      removeItem(item.id);
-    })
-  );
+export async function flushQueue(actor: { userId: string; tenantId: string }) {
+  const run = async () => {
+    // Strict FIFO order scoped to the active authenticated actor only
+    const items = (await loadQueueFromIDB()).filter(
+      (i) => i.userId === actor.userId && i.tenantId === actor.tenantId && i.state === "queued"
+    );
+    for (const item of items) {
+      const res = await fetch(item.url, {
+        method: "POST",
+        headers: {
+          "Content-Type": "application/json",
+          "Idempotency-Key": item.idempotencyKey, // persisted once at enqueue time
+        },
+        body: JSON.stringify(item.body),
+      });
+      if (res.ok) {
+        await removeItemFromIDB(item.id);
+        continue;
+      }
+      if (res.status === 401) {
+        // Pause sync intact until user re-authenticates
+        return { pausedReason: "auth_required" as const };
+      }
+      if (res.status === 409 || res.status === 412) {
+        await markItemConflictInIDB(item.id, await res.text());
+        continue;
+      }
+      if (res.status >= 400 && res.status < 500) {
+        await markItemFailedInIDB(item.id, await res.text());
+        continue;
+      }
+      // 5xx / network error: stop dependent items and back off
+      break;
+    }
+    return { pausedReason: null };
+  };
+  return navigator.locks ? navigator.locks.request("app_offline_flush", run) : run();
 }
```

## 4. Verification Proof
- Offline enqueue 3 dependent mutations -> hard reload -> all 3 retain identical `idempotencyKey`.
- Reconnect with 2 open tabs -> `navigator.locks` serializes flush -> strict FIFO order, `1` server execution each.
- Simulated `401` pauses queue with `3/3` items preserved; simulated `409` moves item to `conflict` state for operator review; Cashier B login sees `0` items from Cashier A.
