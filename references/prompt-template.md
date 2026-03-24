# Prompt Template

Use this as a starting point when a user wants to build a new vibe-coded system with security constraints.

## Security-First Build Prompt

```text
Build this system as if it will receive a professional pentest before release.

Security is a hard requirement, not a best-effort goal.

Apply defense in depth:
- each layer must remain safe even if another layer fails
- never trust the frontend for authorization, pricing, ownership, or workflow state
- use managed authentication instead of custom auth
- prevent user enumeration in auth and recovery flows
- require explicit server-side authorization on every read and mutation
- add rate limits or lockouts to sensitive flows
- enforce input size and shape limits on every public field
- validate uploads by extension, MIME type, size, and magic bytes where possible
- keep secrets in environment variables only, never in source code
- use atomic operations or DB transactions for money, counters, inventory, credits, likes, rewards, and refunds
- design storage paths so one tenant cannot overwrite another tenant's files
- minimize public APIs, public RPCs, and guest-readable data

Business rules are security boundaries. Treat workflows like payouts, refunds, referrals, discounts, loyalty, admin access, support access, and plan changes as attack surfaces.

For every feature, generate:
- success-path tests
- authorization tests
- validation boundary tests
- concurrency/race tests if state or money is involved
- a short note describing likely abuse cases

After implementation, review the system as an attacker and identify likely:
- IDOR or broken access control
- race conditions
- business-logic abuse
- secrets exposure
- storage or upload issues
- public-surface oversharing

Then patch any discovered issue and add regression tests.
```

## Repair Prompt

Use this when a vulnerability already exists:

```text
We have a confirmed vulnerability. Do not rewrite the feature broadly.

1. Reproduce the exploit path exactly.
2. Identify the narrow root cause.
3. Patch the root cause with the smallest safe change.
4. Add supporting controls if needed: auth, ownership check, input bounds, rate limit, transaction, unique constraint, storage path scoping, or RLS.
5. Add a regression test that proves the original exploit is blocked.
6. Explain any required migration, deploy, or manual infra change.

Do not store secrets in code. Do not rely on frontend checks. Do not close the task until the exploit path has been replayed and blocked.
```

