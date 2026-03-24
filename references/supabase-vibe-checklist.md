# Supabase Vibe Checklist

Use this guide when the vibe-coded system uses Supabase for auth, Postgres, edge functions, storage, or realtime.

## Highest-Risk Review Order

1. public tables and views
2. RLS coverage
3. public RPCs and `SECURITY DEFINER` functions
4. edge functions and webhook auth
5. storage bucket policies
6. service-role usage
7. background jobs and triggers

## Auth

- Prefer Supabase Auth instead of custom auth.
- Review signup, magic link, invite, reset, and first-access flows.
- Check whether guest flows reveal whether an email or phone exists.
- Confirm support/admin flows do not piggyback on customer auth assumptions.

## RLS

- Confirm RLS is enabled on every sensitive table.
- Review `SELECT`, `INSERT`, `UPDATE`, `DELETE` policies separately.
- Ensure policies are tenant-scoped, not just `auth.uid() IS NOT NULL`.
- Check whether support or admin bypasses are explicit and narrow.
- Review whether helper functions in policies leak broad access.

## RPCs

- List every RPC reachable by `anon`.
- Ask whether it truly needs to be public.
- Public RPCs should be read-only and minimal.
- Review all `SECURITY DEFINER` functions line by line.
- Check whether RPCs expose internal IDs, operational counters, or account existence.

## Edge Functions

- Require auth or internal secret unless the function is intentionally public.
- Verify that `verify_jwt = false` is justified and compensated by another control.
- Review internal headers, scheduler secrets, and webhook signatures.
- Confirm service-role logic cannot be reached by arbitrary callers.

## Storage

- Paths must be tenant-scoped.
- Policies must bind object operations to ownership or trusted context.
- `auth.uid() IS NOT NULL` alone is not enough for write/delete.
- Review signed URL creation paths.
- Validate uploads by MIME type, extension, size, and, when possible, magic bytes.

## Postgres Logic

- Use transactions or atomic updates for counters, credits, refunds, loyalty, order numbering, payouts, and commissions.
- Avoid `MAX(...) + 1` for operational counters.
- Back business-critical uniqueness with database constraints, not just code.
- Add DB-level limits where possible, not only frontend validation.

## Realtime and Background Work

- Check whether realtime channels expose tenant data broadly.
- Review retry counters, health flags, and operational state mutations for public reachability.
- Background jobs must be idempotent where replay is possible.

## Common Supabase Failure Modes in Vibe Coding

- public RPC mutates operational state
- broad storage write policies
- RLS missing on one table in an otherwise protected schema
- `SECURITY DEFINER` used as a shortcut around proper policy design
- service-role key drifting into frontend or public function flow

