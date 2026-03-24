# Attack Catalog

This is the reusable abuse catalog for vibe-coded systems. It starts from the attacks discussed in the video and expands them into a repeatable checklist.

## Identity and Auth

- user enumeration through signup, login, reset, invite, first-access, or admin helper checks
- weak rate limits or missing lockouts on auth endpoints
- homemade auth replacing mature provider features without good reason
- support/admin impersonation without strong validation

## Public Surface and Tenant Isolation

- public RPCs that read or mutate operational state
- `anon` access to delivery, pricing, system status, admin hints, or internal IDs
- tenant isolation bypass through predictable IDs or missing ownership checks
- support mode leaking the wrong tenant context

## File and Content Attacks

- upload accepted by extension only
- MIME type mismatch
- missing magic byte validation
- external image URL allowed where owned assets were expected
- same-domain URL bypass through query-string length or transformed path abuse
- tracker image injection for IP leakage

## Input Validation and Resource Abuse

- giant text payloads in comments, descriptions, bios, notes, prompts, or metadata
- giant arrays or search filters
- oversized URLs
- unbounded import files or CSV uploads
- missing server-side limits causing storage abuse or degraded performance

## Race Conditions and State Abuse

- like/favorite toggle race condition
- concurrent purchase of multiple items with balance deducted once
- replayed refund or reward redemption
- duplicated state transition on status changes
- counters based on `MAX(...) + 1`
- message dispatch or queue replay without idempotency

## Business Logic Abuse

- self-referral or affiliate self-dealing
- buy with own coupon, unlock benefit, then refund
- payout released before refund window closes
- loyalty reward claimed before cancellation/reversal handling
- plan unlock persisting after downgrade or refund
- operational side effects triggered in the wrong order

## Operational Hygiene

- secrets pushed into source code during deploy troubleshooting
- service-role key used too broadly
- debug logs exposing internal state
- error messages revealing internals or environment details

## Agentic Threats

- prompt injection through issue text, docs, or copied logs
- autonomous agent with overly broad filesystem access
- autonomous agent with unrestricted network access
- agent reading secrets it does not need
- agent executing or applying unreviewed changes

