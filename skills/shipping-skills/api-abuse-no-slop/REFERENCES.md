# Approved References & Rule Traceability Matrix (`api-abuse-no-slop`)

This skill is grounded **exclusively** in the four official specifications and standards below.

| Ref ID | Organization | Work | Approved Scope | Rules Backed |
| :--- | :--- | :--- | :--- | :--- |
| **REF-1** | **OWASP** | **Application Security Verification Standard (ASVS v4.0.3)** (`https://owasp.org/www-project-application-security-verification-standard/`) | V5 Validation, Sanitization and Encoding (V5.1, V5.3), V7.4 Error Handling, V12 Files and Resources (V12.1–V12.6 uploads, path traversal, SSRF), V13 API and Web Service (V13.1 rate limits & sizing), V14 Configuration (V14.3–V14.5 error config, security headers, CORS) | Intake, AB-01, AB-02, AB-03, AB-04, AB-05, AB-06, AB-07, AB-08 |
| **REF-2** | **OWASP** | **OWASP Cheat Sheet Series & Formula Injection Guidance** (`https://cheatsheetseries.owasp.org/`) | File Upload Cheat Sheet, SSRF Prevention Cheat Sheet, Input Validation Cheat Sheet, HTTP Headers Cheat Sheet, REST Security Cheat Sheet, Denial of Service Cheat Sheet, OWASP CSV Injection Guidance | Intake, AB-01, AB-02, AB-03, AB-04, AB-05, AB-06, AB-07, AB-08 |
| **REF-3** | **IETF & WHATWG** | **RFC 9110** (*HTTP Semantics*), **RFC 6585** (`429 Too Many Requests`), & **WHATWG Fetch Standard** (CORS) | `429 Too Many Requests`, `413 Payload Too Large`, `Retry-After`, CORS preflight & `Access-Control-Allow-Origin` + `Access-Control-Allow-Credentials` rules | Intake, AB-01, AB-02, AB-06 |
| **REF-4** | **W3C** | **Content Security Policy Level 3** (`https://www.w3.org/TR/CSP3/`) | `Content-Security-Policy`, `script-src`, `frame-ancestors`, defense against XSS and clickjacking | AB-07 |
