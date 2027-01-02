# `auth-multitenant-no-slop`

Reusable authentication, session security, CSRF, RBAC, platform-vs-tenant privilege separation, cross-tenant IDOR prevention, and PostgreSQL RLS verification skill.

## Scope Boundary
- **Owns:** Password/PIN hashing & lockouts, secure cookie/JWT/OAuth sessions, session revocation, CSRF, RBAC, platform-admin vs. tenant-owner separation, cross-tenant DB/cache/file scoping, and PostgreSQL RLS role reality checks.
- **Delegates (zero duplication):** Payment lifecycles -> `ship-product-no-slop`; schema/index design -> `db-design-no-slop`; idempotency/concurrency -> `idempotency-no-slop`; uploads/rate limits/headers -> `api-abuse-no-slop`.

## Directory Layout
- [`SKILL.md`](./SKILL.md)
- [`REFERENCES.md`](./REFERENCES.md)
- [`checklists/auth-multitenant.md`](./checklists/auth-multitenant.md)
- [`templates/auth-audit-report.md`](./templates/auth-audit-report.md)
- [`examples/01-cross-tenant-idor-and-rls.md`](./examples/01-cross-tenant-idor-and-rls.md)
