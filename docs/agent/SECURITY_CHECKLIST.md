# Security Checklist

Use this for auth, payments, uploads, user data, admin, secrets, permissions, dependencies, and deployment changes.

## Required checks
- [ ] No secrets committed or echoed into logs.
- [ ] No `.env` files are tracked.
- [ ] Authenticated routes enforce authentication and authorization.
- [ ] User-controlled input is validated before use.
- [ ] File uploads restrict type, size, destination, and access.
- [ ] Server-side data access cannot cross tenant/user boundaries.
- [ ] Payment/webhook handlers verify signatures and idempotency where applicable.
- [ ] Dependencies added or updated are justified and reviewed.
- [ ] Production config/deploy changes are explicit and reversible.
- [ ] Mobile permissions are justified and minimally scoped.
- [ ] `security-reviewer` ran or was marked not applicable with reason.

## Findings
| Date | Area | Severity | Finding | Resolution |
| --- | --- | --- | --- | --- |
