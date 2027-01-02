# Worked Example: Header-Only Image Upload & Unsanitized CSV Export

## 1. Flawed Code (Before)
The upload handler trusts `fh.Header.Get("Content-Type")` without inspecting magic bytes, and the CSV export writes user-supplied guest names raw (allowing Excel formula execution):

```go
// server/internal/api/uploads_and_exports.go (BUGGY)
22: mime := fh.Header.Get("Content-Type") // BUG 1: attacker-controlled header!
23: if mime != "image/jpeg" && mime != "image/png" { return fail(c, 400, "Invalid image") }
...
55: // BUG 2: guestName "=HYPERLINK(\"http://evil\",\"click\")" executes in Excel!
56: _ = csvWriter.Write([]string{row.ID, row.GuestName, strconv.Itoa(row.Total)})
```

## 2. Finding
- **Severity:** `high`
- **Rule & Reference:** **AB-03 & AB-05** — *OWASP ASVS v4.0.3 V12.2 & V5.3*; *OWASP File Upload Cheat Sheet*; *OWASP CSV Injection Guidance*.
- **Attack vector:** (1) An attacker uploads an HTML/SVG payload with `Content-Type: image/jpeg`; (2) a malicious guest enters name `=1+1` or `=CMD|...` on a public QR order, which executes when the restaurant manager downloads the daily CSV report in Excel.

## 3. Fix Diff
```diff
--- a/server/internal/api/uploads_and_exports.go
+++ b/server/internal/api/uploads_and_exports.go
@@ -20,4 +20,9 @@
-	mime := fh.Header.Get("Content-Type")
-	if mime != "image/jpeg" && mime != "image/png" {
-		return fail(c, 400, "Invalid image")
+	detected := http.DetectContentType(imgBytes)
+	switch detected {
+	case "image/jpeg", "image/png", "image/webp":
+	default:
+		return fail(c, 415, "Uploaded file content must be a valid JPEG, PNG, or WebP image.")
 	}
@@ -54,2 +59,13 @@
-	_ = csvWriter.Write([]string{row.ID, row.GuestName, strconv.Itoa(row.Total)})
+	_ = csvWriter.Write([]string{row.ID, safeCSVCell(row.GuestName), strconv.Itoa(row.Total)})
+}
+
+func safeCSVCell(v string) string {
+	if v == "" {
+		return v
+	}
+	switch v[0] {
+	case '=', '+', '-', '@', '\t', '\r':
+		return "'" + v
+	}
+	return v
 }
```

## 4. Verification Proof
```bash
# Before: uploading "<script>alert(1)</script>" with Content-Type: image/jpeg -> 200 OK
# After:  http.DetectContentType detects "text/html" -> 415 Unsupported Media Type
# Before: CSV export contains raw "=HYPERLINK(...)"
# After:  CSV export neutralizes cell to "'=HYPERLINK(...)"
```
