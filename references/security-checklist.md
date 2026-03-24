# Security Checklist

Use this checklist during review or pentest of vibe-coded systems.

## 1. Public Surface

- Which routes, RPCs, webhooks, edge functions, and storage paths are callable by guests?
- Can `anon` read anything operational, commercial, or user-specific?
- Are there endpoints that mutate counters, queues, health flags, retries, or sessions without auth?
- Do public APIs reveal whether an email, phone, username, or account exists?

## 2. Authentication and Session Handling

- Is auth managed or custom?
- Are session flows delegated to a maintained provider?
- Do auth errors avoid enumeration?
- Are password reset, invite claim, and first-access flows bounded and verified?

## 3. Authorization and Tenant Isolation

- Does every mutation verify ownership or role on the server?
- Do support or admin flows preserve tenant boundaries?
- Are privileged helpers or `SECURITY DEFINER` functions scoped tightly?
- Can one tenant read or overwrite another tenant's storage objects or records?

## 4. Input Validation

- Are text fields length-limited?
- Are numeric fields range-limited?
- Are lists, filters, search queries, and pagination bounded?
- Are URL fields constrained by scheme, host, length, and shape?
- Do same-domain URL rules still allow query-string abuse?

## 5. Uploads and Files

- Are extension, MIME, size, and magic bytes validated?
- Are files stored in tenant-scoped paths?
- Can authenticated users overwrite arbitrary object keys?
- Are external URLs allowed where owned assets were expected?

## 6. Race Conditions

Attack these aggressively:

- purchases
- refunds
- loyalty redemptions
- wallet top-ups
- inventory decrements
- likes/favorites toggles
- invite claims
- payout or commission releases
- order counters

Check whether the system uses atomic DB operations, transactions, locks, or unique constraints.

## 7. Business Logic Abuse

Try flows such as:

- buy twice, pay once
- refund after benefit release
- self-referral or affiliate self-dealing
- upgrade then revert
- claim reward then cancel
- trigger support mode without support entitlement
- unlock feature via stale plan state

If the exploit works without injection, it is still a security issue.

## 8. Frontend Trust Violations

- Does the backend trust client-submitted price, role, ownership, or status?
- Does hidden UI equal missing server validation?
- Can a user replay a hidden or disabled action from the network layer?

## 9. Secrets and Operational Hygiene

- Are secrets ever committed, hardcoded, or leaked in logs?
- Did the AI suggest writing secrets into code to "make deploy work"?
- Are service-role keys isolated from public runtime?
- Do error responses reveal internal table names, SQL, or stack traces?

## 10. Test Expectations

Require tests for:

- auth and role boundaries
- tenant isolation
- input boundaries
- race and concurrency
- upload abuse
- regression of every confirmed exploit

No finding is closed without replaying the exploit after the patch.

