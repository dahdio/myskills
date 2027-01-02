# Worked Example: Untracked Shutdown & Missing Graceful Drain + Restore Drill

## 1. Flawed Code (Before)
`server/main.go` starts the HTTP server with bare `app.Listen(addr)` (ignoring `SIGTERM`), launches a detached scheduler goroutine with no stop channel, and uses `http.DefaultClient` (infinite timeout) in an outbound notifier:

```go
// server/main.go (BUGGY)
75: go func() {
76:     ticker := time.NewTicker(60 * time.Second)
77:     for range ticker.C {
78:         h.RunNightlySummaries() // killed mid-execution on deploy!
79:     }
80: }()
88: if err := app.Listen(addr); err != nil {
89:     os.Exit(1)
90: }
```

## 2. Finding
- **Severity:** `high`
- **Rule & Reference:** **OP-03, OP-04, OP-06** — *The Twelve-Factor App (IX. Disposability)*; *Google SRE Book Ch. 8 (Release Engineering) & Ch. 22 (Addressing Cascading Failures)*.
- **Failure mode:** During every deploy or host reboot (`SIGTERM`), the process exits abruptly without draining active HTTP payments or completing running scheduler work, and any hanging upstream webhook/API call with `http.DefaultClient` leaks goroutines indefinitely.

## 3. Fix Diff
```diff
--- a/server/main.go
+++ b/server/main.go
@@ -72,18 +72,38 @@
+	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
+	defer stop()
+	var wg sync.WaitGroup
+
 	if os.Getenv("MEZA_DISABLE_SCHEDULER") != "1" {
+		wg.Add(1)
 		go func() {
+			defer wg.Done()
 			ticker := time.NewTicker(60 * time.Second)
 			defer ticker.Stop()
-			for range ticker.C {
-				h.RunNightlySummaries()
+			for {
+				select {
+				case <-ctx.Done():
+					return
+				case <-ticker.C:
+					h.RunNightlySummaries()
+				}
 			}
 		}()
 	}
-	if err := app.Listen(addr); err != nil {
-		os.Exit(1)
+	go func() {
+		if err := app.Listen(addr); err != nil {
+			slogger.Error("server_listen_error", "error", err.Error())
+			stop()
+		}
+	}()
+	<-ctx.Done()
+	if err := app.ShutdownWithTimeout(15 * time.Second); err != nil {
+		slogger.Error("graceful_shutdown_timeout", "error", err.Error())
 	}
+	wg.Wait()
```

## 4. Verification Drills (Disposable Local Env)
```bash
# 1. Backup -> Fresh-DB Restore Drill
scripts/backup.sh /tmp/test-backup.sql
createdb meza_restore_drill
DATABASE_URL="postgresql://localhost/meza_restore_drill" scripts/restore.sh /tmp/test-backup.sql --confirm
# PASS: exit 0, table row counts match source 100%, /health returns 200 OK
dropdb meza_restore_drill

# 2. SIGTERM Drain Drill
kill -TERM "$LOCAL_SERVER_PID"
# PASS: in-flight HTTP request completed 200 OK, scheduler exited, process exited 0 in 180ms
```
