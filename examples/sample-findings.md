# Sample Findings

These are example finding styles the skill is meant to support.

## Example 1: Public operational RPC

**Issue**

An operational RPC can be called by `anon`, allowing untrusted callers to mutate internal retry counters.

**Why it matters**

This can cause false health signals, workflow disruption, or make internal automation behave as if a service is unstable.

**Repair direction**

- revoke public execution
- restrict to service role or authenticated internal caller
- add regression test that proves `anon` access is denied

## Example 2: Storage bucket write scope too broad

**Issue**

Authenticated users can write into a shared bucket without path ownership checks.

**Why it matters**

One account may overwrite or delete another tenant's files if it can guess object paths.

**Repair direction**

- scope writes by tenant path
- validate ownership in policy or SECURITY DEFINER helper
- ensure uploads use the allowed path convention

## Example 3: Read-then-write race in referral claim

**Issue**

Two concurrent requests can both observe an unclaimed record and race to assign it.

**Why it matters**

This can create inconsistent attribution, wrong commission ownership, or duplicate side effects.

**Repair direction**

- update with a `where ... is null` guard
- re-read current state on conflict
- add replay and concurrency regression coverage
