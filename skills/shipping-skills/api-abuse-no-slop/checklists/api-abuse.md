# API Abuse, Uploads, Exports & Security Headers Checklist (`api-abuse-no-slop`)

Tick each item only after inspecting code (`file:line`) or executing negative HTTP tests on a local test instance.

## 1. Rate Limiting & Cost-Amplification Guards
- [ ] **AB-01:** Rate limiting protects login/PIN/OTP, public unauthenticated endpoints, and costly AI/SMS/WhatsApp/PDF triggers, returning `429 Too Many Requests` + `Retry-After` *(OWASP ASVS V13.1; RFC 6585; RFC 9110)*.
- [ ] **AB-01:** Trusted-proxy IP extraction prevents bypassing rate limits via spoofed `X-Forwarded-For` headers *(OWASP DoS Cheat Sheet)*.
- [ ] **AB-02:** Explicit body size limits, multipart caps, array length caps, and clamped pagination `limit` parameters enforced server-side *(OWASP ASVS V5.1 & V13.1)*.

## 2. File Uploads & Static Serving
- [ ] **AB-03:** Uploads validate true **magic bytes** (not just `Content-Type` or extension), block or sanitize executable SVG/HTML, write random filenames with strict path-traversal containment, enforce pixel/size bounds, and serve with `X-Content-Type-Options: nosniff` *(OWASP ASVS V12.1–V12.5; File Upload Cheat Sheet)*.

## 3. SSRF & CSV Exports
- [ ] **AB-04:** Every server-side URL fetcher enforces `https://`, blocks loopback/private/link-local/metadata IP ranges (IPv4 & IPv6), and re-validates on redirects *(OWASP ASVS V12.6; SSRF Prevention Cheat Sheet)*.
- [ ] **AB-05:** Every CSV/spreadsheet export neutralizes cells starting with `=`, `+`, `-`, `@`, `\t`, or `\r` to prevent formula injection *(OWASP CSV Injection Guidance; ASVS V5.3)*.

## 4. CORS, Headers & Error Safety
- [ ] **AB-06:** CORS uses an explicit exact-match origin allowlist; never reflects arbitrary `Origin` or combines `*` with `Access-Control-Allow-Credentials: true` *(Fetch Standard; OWASP ASVS V14.5)*.
- [ ] **AB-07:** Baseline headers present (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` / `frame-ancestors`, `Referrer-Policy`, `HSTS` over HTTPS, `Content-Security-Policy`) *(OWASP ASVS V14.4; W3C CSP3)*.
- [ ] **AB-08:** Error responses never leak stack traces, file paths, or raw SQL errors in production *(OWASP ASVS V7.4 & V14.3)*.

## 5. Negative Local Proof Passed
- [ ] Spoofed `.jpg` (HTML payload), `.svg` `<script>`, and `../.env` traversal blocked.
- [ ] Rate-limit burst returns `429` + `Retry-After` even with spoofed `X-Forwarded-For`.
- [ ] CSV export neutralizes `=1+1` / `=HYPERLINK(...)`.
- [ ] Unlisted `Origin: https://evil.example` not reflected; baseline security headers verified.
