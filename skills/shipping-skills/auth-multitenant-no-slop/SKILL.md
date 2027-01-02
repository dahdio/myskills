---
name: auth-multitenant-no-slop
description: >-
  Audit and harden authentication, password/PIN storage, session cookies, CSRF, RBAC,
  privilege separation, cross-tenant authorization (IDOR), and PostgreSQL Row Level
  Security (RLS) before launch or after any auth/permission change. Proves isolation
  with real negative cross-tenant and privilege-escalation tests.
---

# Authentication, RBAC & Multi-Tenant Isolation Skill (`auth-multitenant-no-slop`)

Verify that every authenticated route, session, password/PIN check, role boundary, and multi-tenant database query enforces **default-deny isolation**—and prove it with concrete negative tests (User A in Tenant 1 attempting to read, mutate, or escalate against Tenant 2 or platform-admin endpoints).

**Scope boundary:** This skill owns **authentication, password/PIN security, session management, CSRF, RBAC, platform-vs-tenant privilege separation, cross-tenant IDOR prevention, and PostgreSQL RLS**. Payment/subscription lifecycle rules belong to `ship-product-no-slop`; schema/index design belongs to `db-design-no-slop`; concurrency/idempotency belongs to `idempotency-no-slop`; uploads/rate-limiting/headers belong to `api-abuse-no-slop`.

**Supporting files:**
- Tick-box audit checklist: [checklists/auth-multitenant.md](./checklists/auth-multitenant.md)
- Standardized 5-part audit report template: [templates/auth-audit-report.md](./templates/auth-audit-report.md)
- Worked example (cross-tenant IDOR & tenant-owner privilege escalation -> fix -> negative test proof): [examples/01-cross-tenant-idor-and-rls.md](./examples/01-cross-tenant-idor-and-rls.md)
- Approved references & rule-to-source matrix: [REFERENCES.md](./REFERENCES.md)

---

## 1. When to Use

Load this skill whenever:
- Launching a multi-tenant SaaS or role-based internal application
- Adding or modifying login, password/PIN reset, OAuth/SSO, sessions, or JWTs
- Adding a new API route, admin action, tenant/branch switcher, or role permission
- Enabling or modifying PostgreSQL / Supabase Row Level Security (RLS)
- Investigating a suspected data leak, privilege escalation, or session bug

---

## 2. Intake (Read-Only)

Inventory every identity and access boundary with exact `file:line`:
1. **Authentication & credential code:** Login, register, password hashing, PIN verification, password reset, MFA/OTP, OAuth callbacks. *(Ref: OWASP ASVS V2.)*
2. **Session / token issuance & revocation:** Cookie flags, JWT signing/verification, session tables, logout, password-change revocation, role-change revocation. *(Ref: OWASP ASVS V3; RFC 6265.)*
3. **Authorization middleware & RBAC matrix:** Every route group, role check, permission table, and platform-admin vs. tenant-owner boundary. *(Ref: OWASP ASVS V4; OWASP Authorization Cheat Sheet.)*
4. **Tenant scoping across DB & caches:** Every `SELECT`, `UPDATE`, `DELETE`, cache key, and file download key—confirming how `tenant_id` / `restaurant_id` / `branch_id` is derived and enforced. *(Ref: OWASP Multitenant Security Cheat Sheet; PostgreSQL Docs Ch. 5.8.)*
5. **PostgreSQL RLS & DB roles:** Check which DB role the app connects as (`postgres` superuser / `BYPASSRLS` vs. restricted app role) and whether RLS policies actually restrict queries. *(Ref: PostgreSQL Docs Ch. 5.8.)*
6. **Missing-information rule:** If tenant hierarchy rules (e.g., whether a manager in Branch A may view Branch B, or which role owns billing/admin endpoints) are undocumented, flag them in **Part d** and ask—never guess.

---

## 3. Authentication, Passwords & PINs

- **Rule AU-01 — Modern password & PIN hashing (never plaintext, MD5, SHA-1, or unsalted SHA-256)** *(OWASP ASVS V2.4.1; OWASP Password Storage Cheat Sheet)*:
  - **What to check:** Passwords and manager PINs are hashed with Argon2id (preferred), scrypt, or bcrypt (cost >= 10–12) with per-credential cryptographically random salts; comparisons use constant-time verification.
  - **How to detect:** Grep for `md5`, `sha1`, `sha256`, `== password`, or low bcrypt cost (`< 10`) in auth/PIN handlers.
  - **Expected result:** Argon2id/scrypt/bcrypt used everywhere; zero plaintext or fast-hash password/PIN storage.
- **Rule AU-02 — Account enumeration & brute-force / PIN lockout protection** *(OWASP ASVS V2.2.1–V2.2.2; OWASP Authentication Cheat Sheet)*:
  - **What to check:** Login and password-reset endpoints return uniform generic errors ("Invalid credentials") regardless of whether the email exists; failed login and 4–6 digit PIN attempts enforce persistent DB/store lockout + backoff (not reset on server restart).
  - **How to detect:** Submit wrong password for existing vs. nonexistent email; submit 10 wrong PINs/passwords rapidly and check if attempt counter persists and blocks further tries.
  - **Expected result:** Identical error messages/status codes; automated lockout/throttling blocks brute force on both login and manager PINs.
- **Rule AU-03 — Single-use, short-lived, hashed reset/invite tokens** *(OWASP ASVS V2.5; OWASP Authentication Cheat Sheet)*:
  - **What to check:** Password-reset, magic-link, and invite tokens have >= 128 bits of CSPRNG entropy, expire quickly (e.g., 15–60 min), are stored hashed (SHA-256) in the DB, and are invalidated immediately on use.
  - **How to detect:** Inspect token generation (`crypto.randomBytes`/`crypto/rand`), DB column storage, expiry check, and replay of an already-used token.
  - **Expected result:** Replaying a used or expired token fails (`400`/`401`); leaked DB read cannot replay plaintext reset tokens.

---

## 4. Session Management, Cookies & CSRF

- **Rule SE-01 — Secure cookie attributes & opaque high-entropy session IDs** *(OWASP ASVS V3.2 & V3.4; OWASP Session Management Cheat Sheet; RFC 6265)*:
  - **What to check:** Session cookies set `HttpOnly`, `Secure` (in HTTPS/production), `SameSite=Lax` or `Strict`, explicit `Path=/`, and bounded idle + absolute expiry. Session IDs have >= 128 bits CSPRNG entropy.
  - **How to detect:** Inspect `Set-Cookie` headers on login response and cookie helper functions.
  - **Expected result:** Browser JS (`document.cookie`) cannot read the session cookie; HTTP downgrade cannot transmit it in production.
- **Rule SE-02 — Session regeneration on login & full revocation on logout, password change, role change, or deactivation** *(OWASP ASVS V3.3 & V3.7; OWASP Session Management Cheat Sheet)*:
  - **What to check:** Login issues a brand-new session ID (preventing session fixation); logout deletes/revokes the server-side session record; password reset/change, user deactivation, and role/branch removal immediately invalidate all active sessions for that user.
  - **How to detect:** Capture Session A before logout/password-change/role-demotion, then replay Cookie A against an authenticated route.
  - **Expected result:** Replayed cookie returns `401 Unauthorized` immediately (no stale cache window allowing revoked users to keep mutating data).
- **Rule SE-03 — CSRF defense on cookie-authenticated state changes** *(OWASP ASVS V4.2.2; OWASP CSRF Prevention Cheat Sheet)*:
  - **What to check:** Every state-changing endpoint (`POST`/`PUT`/`PATCH`/`DELETE`) authenticated via cookies enforces CSRF protection (synchronizer/double-submit token or verified custom header + `Origin`/`Referer` allowlist + `SameSite=Lax/Strict`), and `GET` endpoints never mutate state.
  - **How to detect:** Send a cross-origin `POST` (`Origin: https://evil.example`) with a valid session cookie and no CSRF token/header.
  - **Expected result:** Request rejected (`403 Forbidden`) with zero state mutation.
- **Rule SE-04 — JWT & OAuth hardening (when used)** *(OWASP ASVS V3.5; RFC 9700 "OAuth 2.0 Security Best Current Practice")*:
  - **What to check:** JWT verification pins an explicit algorithm allowlist (rejecting `alg: none` and HS256/RS256 confusion), validates `iss`, `aud`, `exp`, and uses short-lived access tokens. OAuth flows use PKCE (`S256`), validated `state`, and exact redirect URI matching.
  - **How to detect:** Inspect JWT verify options and OAuth authorize/callback handlers.
  - **Expected result:** Forged, expired, wrong-`alg`, or wrong-`aud` tokens fail with `401`; OAuth rejects mismatched `state` or unapproved `redirect_uri`.

---

## 5. Authorization, RBAC & Multi-Tenant Isolation

- **Rule MT-01 — Default-deny authorization on every endpoint** *(OWASP ASVS V4.1.1–V4.1.3; OWASP Authorization Cheat Sheet)*:
  - **What to check:** Every protected endpoint fails closed (`401` unauthenticated, `403` unauthorized) unless the authenticated actor's role/permission explicitly permits that action. Unknown/unmapped actions are denied by default.
  - **How to detect:** Review route router/middleware and permission maps; call every admin/staff endpoint unauthenticated and as the lowest-privilege role (`cashier`/`waiter`/`viewer`).
  - **Expected result:** Zero unprotected private routes; unknown actions return `403`/`404`.
- **Rule MT-02 — Tenant & branch identity derived strictly from server session (never client body/query)** *(OWASP ASVS V4.2.1; OWASP Multitenant Security Cheat Sheet)*:
  - **What to check:** `tenant_id` / `restaurant_id` is resolved strictly from the verified server session/membership—never trusting `body.restaurantId` or `query.tenantId`. When switching branches (`X-Branch-Id`), verify the user has an active membership/assignment to that exact branch inside their own tenant.
  - **How to detect:** Authenticate as Tenant A and send `X-Branch-Id: <Tenant B branch>` or `{"restaurantId": "<Tenant B>"}`.
  - **Expected result:** Rejected (`403`/`404`); server ignores client-supplied tenant IDs.
- **Rule MT-03 — Defense-in-depth tenant predicate on EVERY query, update, delete, and cache key** *(OWASP ASVS V4.2.1; OWASP Multitenant Security Cheat Sheet)*:
  - **What to check:** Every `SELECT`, `UPDATE`, and `DELETE` on tenant-owned tables includes `AND tenant_id = $tenant` (or `restaurant_id = ?`), even when filtering by a primary key `id = ?`! In-memory/Redis cache keys and file-download routes also include `tenant_id` so Tenant A can never hit Tenant B's cached payload or uploaded file.
  - **How to detect:** Grep SQL queries for `WHERE id = ?` or `WHERE branch_id = ?` missing `AND restaurant_id = ?` / `AND tenant_id = ?`; inspect cache key builders and file-serving routes.
  - **Expected result:** Even if an attacker guesses or leaks another tenant's UUID/ID, every query and cache lookup returns `404`/`403` with zero cross-tenant leakage.
- **Rule MT-04 — Platform-admin vs. tenant-owner privilege separation** *(OWASP ASVS V4.1 & V4.3; OWASP Authorization Cheat Sheet)*:
  - **What to check:** Platform-level operations (changing tenant subscription plans/fees/paid dates, viewing all tenants, managing system secrets, impersonation) require an explicit platform-admin identity/credential completely separate from tenant `owner` accounts.
  - **How to detect:** Call platform/billing-admin endpoints authenticated as a regular tenant `owner`.
  - **Expected result:** `403 Forbidden` for all tenant roles including `owner`.
- **Rule MT-05 — PostgreSQL / Supabase Row Level Security (RLS) reality check** *(Official PostgreSQL Docs Ch. 5.8 "Row Security Policies")*:
  - **What to check:** Enabling `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` alone does **nothing** if the application connects as the `postgres` superuser or a role with `BYPASSRLS` (or as the table owner without `FORCE ROW LEVEL SECURITY`)! Verify whether RLS is relied upon for app-level isolation (in which case the app MUST connect as a non-`BYPASSRLS` role setting `SET LOCAL app.tenant_id = ...` per transaction with explicit `USING`/`WITH CHECK` policies) OR strictly as default-deny against public PostgREST while app queries enforce MT-03 everywhere.
  - **How to detect:** Inspect DB connection DSN role, `pg_roles.rolsuper`/`rolbypassrls`, `pg_class.relrowsecurity`/`relforcerowsecurity`, and `pg_policies`.
  - **Expected result:** Security boundary matches actual runtime DB role capabilities—zero false confidence in bypassed RLS.

---

## 6. Prove It — Mandatory Negative Security Tests

Run automated negative tests against a disposable local test database (never production):
1. **Unauthenticated sweep:** Hit every protected endpoint without a cookie/token -> all return `401`.
2. **Vertical escalation:** Hit every owner/manager/admin endpoint as lowest-privilege staff -> all return `403`.
3. **Platform vs. tenant escalation:** Hit platform/billing-admin endpoints as a tenant `owner` -> all return `403`.
4. **Horizontal cross-tenant IDOR matrix:** Create **Tenant A** and **Tenant B** with seeded records (orders, payments, users, files, licenses). Authenticate as Tenant A `owner` and attempt `GET`/`POST`/`PUT`/`DELETE` using Tenant B's IDs and `X-Branch-Id` -> **100% return `403`/`404` with zero leaked fields and zero DB mutations in Tenant B**.
5. **Revoked session replay:** Logout, change password, or demote role -> replay old cookie/token -> `401`/`403`.
6. **Brute-force / PIN lockout:** Exceed failed attempt threshold -> locked/throttled response.

---

## 7. Output Format (Always Five Parts)

Use [templates/auth-audit-report.md](./templates/auth-audit-report.md) verbatim:
- **a. Auth & Tenant Boundary Matrix:** Surface/Route, Auth Required, Role/Privilege Boundary, Tenant Scope in DB (`yes`/`no`), RLS Role Reality, Status.
- **b. Confirmed Issues:** Severity (`critical`, `high`, `medium`, `low`), Vulnerability Class, Rule & Reference, Files and lines, Fix diff.
- **c. Negative Cross-Tenant & Privilege Escalation Test Results:** Scenario, Actor, Target, Expected HTTP/DB result, Actual result, Status.
- **d. Remaining Risks & Missing Access Decisions:** Undocumented role/branch/admin policies and remaining gaps.
- **e. Exact Commands Run & Anything Not Verified.**

---

## 8. Guardrails (Non-Negotiable)

1. **Never test auth exploits or brute-force lockouts against production.** Use disposable local test instances only.
2. **Never log or print passwords, PINs, session cookies, JWTs, or secret keys** in reports or test output.
3. **Never rely on UI hiding as authorization.** Every permission check must be enforced server-side.
4. **Never assume PostgreSQL `ENABLE ROW LEVEL SECURITY` isolates an app connecting as `postgres`/`BYPASSRLS`.** Verify the actual DB role.
5. **Show every code or policy change as a reviewable diff.** Never push or deploy without explicit approval.
