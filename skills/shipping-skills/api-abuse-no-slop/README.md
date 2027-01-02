# `api-abuse-no-slop`

Reusable API abuse, cost-amplification rate limiting, file-upload magic-byte & path-traversal safety, SSRF prevention, CSV formula-injection sanitization, CORS/CSP/security headers, and error-boundary skill.

## Scope Boundary
- **Owns:** Tiered rate limits (`429` + `Retry-After`) & AI/SMS/WhatsApp cost guards, body/pagination caps, magic-byte file upload & SVG/path-traversal protection, SSRF IP-range blocks, CSV formula neutralization, strict CORS/CSP/security headers, and safe error boundaries.
- **Delegates (zero duplication):** Auth/RBAC/multi-tenant IDOR -> `auth-multitenant-no-slop`; payment lifecycle -> `ship-product-no-slop`; idempotency/concurrency -> `idempotency-no-slop`; backups/shutdown/timeouts -> `ops-reliability-no-slop`; SQL injection & schema -> `db-design-no-slop`.

## Directory Layout
- [`SKILL.md`](./SKILL.md)
- [`REFERENCES.md`](./REFERENCES.md)
- [`checklists/api-abuse.md`](./checklists/api-abuse.md)
- [`templates/api-abuse-report.md`](./templates/api-abuse-report.md)
- [`examples/01-upload-csv-and-ratelimit-hardening.md`](./examples/01-upload-csv-and-ratelimit-hardening.md)
