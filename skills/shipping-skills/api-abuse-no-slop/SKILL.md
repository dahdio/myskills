---
name: api-abuse-no-slop
description: >-
  Audit and harden public and authenticated APIs against abuse, cost amplification
  (SMS/WhatsApp/AI/OTP pumping), unsafe file uploads (magic-byte, path traversal, SVG XSS),
  SSRF, CSV formula injection, misconfigured CORS/CSP/security headers, and internal error
  leakage. Proves controls with concrete negative HTTP tests locally.
---

# API Abuse, Uploads, Exports & Security Headers Skill (`api-abuse-no-slop`)

Harden every HTTP boundary exposed to browsers, public guest links/QR codes, file uploads, CSV/PDF imports & exports, and costly downstream integrations (AI APIs, WhatsApp/SMS, email, PDF generation) before attackers run up bills or compromise users.

**Scope boundary:** This skill owns **input/file/export safety, rate limiting & cost-amplification guards, SSRF prevention, CORS/CSP/HTTP security headers, and safe API error handling**. Auth/sessions/RBAC/multi-tenant IDOR belong to `auth-multitenant-no-slop`; payment/pricing lifecycle belongs to `ship-product-no-slop`; idempotency/concurrency belongs to `idempotency-no-slop`; backups/shutdown/timeouts belong to `ops-reliability-no-slop`; SQL injection & schema belong to `db-design-no-slop`.

**Supporting files:**
- Tick-box audit checklist: [checklists/api-abuse.md](./checklists/api-abuse.md)
- Standardized 5-part audit report template: [templates/api-abuse-report.md](./templates/api-abuse-report.md)
- Worked example (unvalidated file upload + CSV formula injection + unthrottled AI/WhatsApp endpoint -> fix -> negative test proof): [examples/01-upload-csv-and-ratelimit-hardening.md](./examples/01-upload-csv-and-ratelimit-hardening.md)
- Approved references & rule-to-source matrix: [REFERENCES.md](./REFERENCES.md)

---

## 1. When to Use

Load this skill whenever building or auditing:
- File upload routes (menu photos, avatars, receipts, CSV/PDF imports)
- CSV / Excel exports downloaded by staff or customers
- Unauthenticated public endpoints (guest QR menus, booking forms, webhooks, contact forms)
- Costly downstream triggers (LLM/vision APIs, SMS/OTP/WhatsApp sends, email blasts, PDF renders)
- Any server-side HTTP fetch of user-supplied URLs (webhooks, link previews, image fetchers)
- CORS, CSP, or reverse-proxy security headers before public launch

---

## 2. Intake (Read-Only)

Inventory every exposed API surface with exact `file:line`:
1. **Public & costly endpoints:** Unauthenticated routes, auth/OTP/SMS/WhatsApp triggers, AI/vision endpoints, search/export routes. *(Ref: OWASP ASVS V13; RFC 6585.)*
2. **Upload & parser endpoints:** Multipart form handlers, image/PDF/CSV parsers, static file-serving routes (`/uploads/*`). *(Ref: OWASP ASVS V12; OWASP File Upload Cheat Sheet.)*
3. **Export endpoints:** CSV/Excel/PDF generators. *(Ref: OWASP CSV Injection Guidance.)*
4. **Outbound URL fetchers:** Any code calling `http.Get`/`fetch` with user-controlled URLs or webhook targets. *(Ref: OWASP SSRF Prevention Cheat Sheet.)*
5. **Global HTTP middleware:** Body-size limits, rate limiters, CORS config, security headers (`CSP`, `HSTS`, `X-Content-Type-Options`, `X-Frame-Options`), and global error handler. *(Ref: OWASP ASVS V14.4; OWASP HTTP Headers Cheat Sheet; Fetch Standard.)*

---

## 3. Rate Limiting & Cost-Amplification Defense

- **Rule AB-01 — Tiered rate limiting on auth, public, and costly endpoints (`429` + `Retry-After`)** *(OWASP ASVS V13.1; OWASP Denial of Service Cheat Sheet; RFC 6585 `429 Too Many Requests` & RFC 9110 `Retry-After`)*:
  - **What to check:** Distinct rate limits protect (a) login/OTP/PIN/reset endpoints, (b) unauthenticated public routes (guest QR ordering, booking), and (c) **cost-amplifying endpoints** (LLM/photo-import APIs, SMS/WhatsApp sends, email sends, PDF exports). Verify the limiter derives client IP safely (never blindly trusting spoofable `X-Forwarded-For` without a trusted-proxy configuration) and returns HTTP `429` with `Retry-After`.
  - **How to detect:** Burst requests above the threshold (and test with rotated fake `X-Forwarded-For` headers) against login, public guest, AI import, and WhatsApp test endpoints.
  - **Expected result:** Requests above limit return `429 Too Many Requests` + `Retry-After`; spoofing `X-Forwarded-For` from an untrusted client cannot bypass the limiter; costly AI/WhatsApp actions enforce per-tenant daily/hourly quotas.
- **Rule AB-02 — Strict request body, multipart, and pagination size caps** *(OWASP ASVS V5.1 & V13.1; OWASP Input Validation Cheat Sheet)*:
  - **What to check:** Global JSON body size limit (e.g., 1–2 MB), explicit `io.LimitReader` / multipart size cap on uploads, bounded array lengths (e.g., max order items/batch size), and server-capped `limit` query parameters.
  - **How to detect:** Send a 20 MB JSON payload or `limit=9999999` to a list endpoint.
  - **Expected result:** Oversized payload rejected early (`413 Payload Too Large`); `limit` clamped or rejected (`400`).

---

## 4. File Upload, Parsing & Static Serving Safety

- **Rule AB-03 — Magic-byte validation, random storage names, path-traversal block & safe serving** *(OWASP ASVS V12.1–V12.5 "Files and Resources"; OWASP File Upload Cheat Sheet)*:
  - **What to check:**
    1. Validate actual file content via **magic bytes** (`http.DetectContentType` / image header decode)—NEVER trust `Content-Type` header or filename extension alone!
    2. Reject or sanitize **SVG** and HTML uploads (SVG embeds `<script>` -> stored XSS if served inline on the app origin!).
    3. Generate server-owned random filenames (UUID + allowlisted extension)—NEVER join user-supplied `filepath.Join(uploadDir, filename)` without stripping directories and verifying `filepath.Clean` stays strictly inside `uploadDir` (preventing `../../etc/passwd` path traversal!).
    4. Serve user-uploaded files with `X-Content-Type-Options: nosniff` and `Content-Disposition: attachment` (or from a separate sandboxed/object-storage origin), and enforce pixel-dimension caps before image decoding (preventing decompression bombs).
  - **How to detect:** Upload an HTML/JS file renamed to `.jpg` with `Content-Type: image/jpeg`, upload an `.svg` with `<script>`, and request `/api/uploads/..%2F..%2F.env`.
  - **Expected result:** Fake `.jpg` and executable `.svg` rejected (`400`/`415`); traversal returns `400`/`404`; served uploads include `X-Content-Type-Options: nosniff`.

---

## 5. SSRF Prevention & CSV/Export Safety

- **Rule AB-04 — SSRF protection on all server-side outbound URL fetches** *(OWASP ASVS V12.6; OWASP SSRF Prevention Cheat Sheet)*:
  - **What to check:** Any server feature fetching a user-provided URL (merchant webhooks, menu image URLs, link previews) parses the URL strictly (`https://` only), resolves DNS and **blocks private, loopback, link-local, and cloud-metadata IP ranges** (`127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.169.254`, `::1`, `fc00::/7`, `fe80::/10`)—re-checking on every HTTP redirect (or disabling redirects) to prevent DNS rebinding and redirect bypasses.
  - **How to detect:** Supply `http://169.254.169.254/latest/meta-data/` or `http://127.0.0.1:5432/` to any URL-accepting endpoint.
  - **Expected result:** Blocked before socket dial with HTTP `400`/`422`.
- **Rule AB-05 — CSV formula-injection sanitization on exports** *(OWASP CSV Injection / Formula Injection Guidance; OWASP ASVS V5.3)*:
  - **What to check:** Every CSV/spreadsheet export neutralizes user-controlled cells starting with `=`, `+`, `-`, `@`, `\t`, or `\r` (e.g., prefixing with a leading single quote `'` or safe quoting rule so Excel/LibreOffice/Sheets cannot execute formulas like `=CMD|...` or `=HYPERLINK(...)` when a manager opens a sales or customer export!).
  - **How to detect:** Create a guest name or order note `=1+1` / `@SUM(1+1)`, export the CSV report, and inspect the raw output line.
  - **Expected result:** Formula-leading characters in text fields are neutralized before download (while keeping legitimate negative numeric columns typed/handled safely).

---

## 6. CORS, Security Headers & Safe Error Handling

- **Rule AB-06 — Strict CORS allowlist (never `*` with credentials or arbitrary `Origin` reflection)** *(Fetch Standard "CORS"; OWASP ASVS V14.5; OWASP REST Security Cheat Sheet)*:
  - **What to check:** `Access-Control-Allow-Credentials: true` is NEVER paired with `*` or blind reflection of the incoming `Origin` header; allowed origins come from an explicit exact-match allowlist.
  - **How to detect:** Send `OPTIONS` / `GET` with `Origin: https://evil.example` and inspect `Access-Control-Allow-Origin` and `Access-Control-Allow-Credentials`.
  - **Expected result:** Unlisted origins receive no `Access-Control-Allow-Origin` header.
- **Rule AB-07 — Baseline HTTP security headers & CSP** *(OWASP ASVS V14.4; OWASP HTTP Headers Cheat Sheet; W3C CSP Level 3)*:
  - **What to check:** Responses include `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` (or CSP `frame-ancestors 'none'`), `Referrer-Policy: strict-origin-when-cross-origin`, `Strict-Transport-Security` (when served over HTTPS), and a meaningful `Content-Security-Policy` blocking inline untrusted script execution.
  - **How to detect:** Inspect response headers on HTML and `/api/*` endpoints (`curl -I`).
  - **Expected result:** All baseline headers present; zero `X-Powered-By` / verbose server version banners.
- **Rule AB-08 — Safe error responses with zero stack traces or internal SQL leakage** *(OWASP ASVS V7.4 & V14.3; OWASP REST Security Cheat Sheet)*:
  - **What to check:** Unhandled exceptions and DB errors return a generic JSON error message + correlation ID to the client while logging full diagnostics server-side—never exposing raw SQL syntax, table names, file paths, or Go/Node stack traces in production HTTP responses.
  - **How to detect:** Trigger a malformed JSON body, invalid UUID/type, and forced `500` error in non-production mode and inspect the JSON response body.
  - **Expected result:** Clean generic error JSON (`{"error":"Internal server error","requestId":"..."}`), zero stack traces or raw SQL errors.

---

## 7. Prove It — Mandatory Negative API Tests (Local Env Only)

1. **Upload spoof & traversal:** Upload fake `.jpg` (HTML content), executable `.svg`, and path traversal `../.env` -> all blocked (`400`/`404`/`415`).
2. **Rate limit & `X-Forwarded-For` spoof:** Burst past limit on auth/AI/WhatsApp/public routes -> `429` + `Retry-After` even when rotating spoofed `X-Forwarded-For`.
3. **CSV formula export:** Export row with `=HYPERLINK("http://evil")` -> neutralized in raw CSV output.
4. **SSRF block (if URL fetchers exist):** Pass `http://127.0.0.1` / `http://169.254.169.254` -> blocked (`400`/`422`).
5. **CORS & headers:** Request with `Origin: https://evil.example` -> no reflected `ACAO`; `nosniff`, `frame-ancestors`/`X-Frame-Options`, `Referrer-Policy`, and `CSP` verified.

---

## 8. Output Format (Always Five Parts)

Use [templates/api-abuse-report.md](./templates/api-abuse-report.md):
- **a. API Exposure & Defense Matrix:** Endpoint/Surface, Exposure (`public`/`auth`), Cost/Abuse Risk, Protections Present, Status.
- **b. Confirmed Issues:** Severity, Attack Vector, Rule & Reference, Files and lines, Fix diff.
- **c. Negative Abuse Test Results:** Test, Payload/Trigger, Expected, Actual, Status.
- **d. Remaining Risks & Missing Quota Decisions (per-tenant AI/SMS/WhatsApp daily caps, upload size limits).**
- **e. Exact Commands Run & Anything Not Verified.**

---

## 9. Guardrails (Non-Negotiable)

1. **Never run rate-limit floods, SSRF probes, or malicious upload tests against production.** Use disposable local test servers only.
2. **Never invent business quota caps** (e.g., max AI imports or WhatsApp messages per day); flag missing caps in Part d.
3. **Show every middleware, parser, or header change as a reviewable diff.**
