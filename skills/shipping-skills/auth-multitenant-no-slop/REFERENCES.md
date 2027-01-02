# Approved References & Rule Traceability Matrix (`auth-multitenant-no-slop`)

This skill is grounded **exclusively** in the four official standards and documentation sets below. No blogs, tutorials, or forum answers are cited.

| Ref ID | Organization | Work | Approved Scope | Rules Backed |
| :--- | :--- | :--- | :--- | :--- |
| **REF-1** | **OWASP** | **Application Security Verification Standard (ASVS v4.0.3)** (`https://owasp.org/www-project-application-security-verification-standard/`) | V2 Authentication (V2.2 brute-force/lockout, V2.4 password hashing, V2.5 credential recovery), V3 Session Management (V3.2–V3.5, V3.7 cookie flags, regeneration, termination, JWT), V4 Access Control (V4.1 default-deny, V4.2 IDOR & CSRF, V4.3 administrative interfaces) | Intake, AU-01, AU-02, AU-03, SE-01, SE-02, SE-03, SE-04, MT-01, MT-02, MT-03, MT-04 |
| **REF-2** | **OWASP** | **OWASP Cheat Sheet Series** (`https://cheatsheetseries.owasp.org/`) | Authentication Cheat Sheet, Password Storage Cheat Sheet (Argon2id/scrypt/bcrypt), Session Management Cheat Sheet, Authorization Cheat Sheet, Cross-Site Request Forgery Prevention Cheat Sheet, Multitenant Security Cheat Sheet | AU-01, AU-02, AU-03, SE-01, SE-02, SE-03, MT-01, MT-02, MT-03, MT-04 |
| **REF-3** | **IETF** | **RFC 6265** (*HTTP State Management Mechanism*) & **RFC 9700** (*OAuth 2.0 Security Best Current Practice*) | Cookie security attributes (`HttpOnly`, `Secure`, `SameSite`, `Path`), OAuth 2.0 PKCE (`S256`), `state` CSRF binding, exact redirect URI validation | SE-01, SE-04 |
| **REF-4** | **PostgreSQL Global Development Group** | **Official PostgreSQL Documentation** (`https://www.postgresql.org/docs/current/ddl-rowsecurity.html`) | Ch. 5.8 Row Security Policies (`ENABLE ROW LEVEL SECURITY`, `FORCE ROW LEVEL SECURITY`, `BYPASSRLS` / superuser bypass, `USING` / `WITH CHECK`, `pg_policies`, `pg_roles`) | Intake, MT-05, Guardrail 4 |
