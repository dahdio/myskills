# Authentication, RBAC & Multi-Tenant Checklist (`auth-multitenant-no-slop`)

Tick each item only after inspecting code (`file:line`) or executing negative tests on a disposable test instance.

## 1. Authentication, Passwords & PINs
- [ ] **AU-01:** Passwords and PINs hashed with Argon2id, scrypt, or bcrypt (cost >= 10) with per-credential random salts and constant-time comparison *(OWASP ASVS V2.4.1; Password Storage Cheat Sheet)*.
- [ ] **AU-02:** Uniform error responses prevent user/email enumeration; persistent brute-force lockout/throttling protects both login and PIN entry *(OWASP ASVS V2.2; Authentication Cheat Sheet)*.
- [ ] **AU-03:** Password-reset and invite tokens use >= 128-bit CSPRNG entropy, short expiry, hashed DB storage, and single-use invalidation *(OWASP ASVS V2.5)*.

## 2. Sessions, Cookies, CSRF & Tokens
- [ ] **SE-01:** Session cookies enforce `HttpOnly`, `Secure` (prod), `SameSite=Lax|Strict`, explicit `Path`, >= 128-bit CSPRNG IDs, and idle + absolute expiry *(OWASP ASVS V3.2/V3.4; RFC 6265)*.
- [ ] **SE-02:** Session ID regenerated on login; active sessions immediately invalidated on logout, password change, deactivation, and role/branch removal *(OWASP ASVS V3.3/V3.7; Session Management Cheat Sheet)*.
- [ ] **SE-03:** Cookie-authenticated state-changing endpoints enforce CSRF protection; `GET` endpoints never mutate state *(OWASP ASVS V4.2.2; CSRF Cheat Sheet)*.
- [ ] **SE-04:** JWTs pin explicit algorithm allowlists + `iss`/`aud`/`exp`; OAuth flows enforce PKCE (`S256`), `state`, and exact redirect URI matching *(OWASP ASVS V3.5; RFC 9700)*.

## 3. RBAC, Privilege Separation & Multi-Tenant Isolation
- [ ] **MT-01:** Default-deny authz middleware protects every private endpoint; unknown actions denied *(OWASP ASVS V4.1; Authorization Cheat Sheet)*.
- [ ] **MT-02:** `tenant_id` / `restaurant_id` derived strictly from server session; branch switching validates membership within the user's own tenant *(OWASP ASVS V4.2.1; Multitenant Cheat Sheet)*.
- [ ] **MT-03:** Every tenant-owned SQL `SELECT`/`UPDATE`/`DELETE`, cache key, and file download includes `tenant_id` / `restaurant_id` *(OWASP ASVS V4.2.1; Multitenant Cheat Sheet)*.
- [ ] **MT-04:** Platform-admin operations (billing overrides, cross-tenant support, global config) strictly separated from tenant `owner` accounts *(OWASP ASVS V4.1/V4.3)*.
- [ ] **MT-05:** Verified actual runtime PostgreSQL DB role (`rolsuper`/`rolbypassrls`) against RLS assumptions *(PostgreSQL Docs Ch. 5.8)*.

## 4. Negative Test Proof (Disposable Local DB Only)
- [ ] Unauthenticated sweep returns `401` on all private routes.
- [ ] Vertical escalation (staff -> owner/admin) and platform-admin escalation (tenant owner -> platform admin) return `403`.
- [ ] Cross-tenant IDOR matrix (Tenant A using Tenant B's IDs and `X-Branch-Id`) returns `403`/`404` with `0` leaked fields and `0` Tenant B DB mutations.
- [ ] Revoked session replay after logout/password-change/demotion returns `401`/`403`.
