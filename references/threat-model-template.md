# Threat Model Template

Use this template before building, reviewing, or repairing a vibe-coded system.

## 1. System Summary

- What does the system do?
- Who uses it?
- What actions change money, identity, access, inventory, orders, or customer-visible state?

## 2. Actors

List all actors explicitly:

- guest
- customer
- authenticated user
- restaurant operator
- admin
- support impersonator
- internal job / worker / webhook sender
- agent / AI workflow if applicable

For each actor, define:

- what they can read
- what they can mutate
- what they should never see or do

## 3. Assets

List all assets that matter:

- credentials and sessions
- personal data
- customer contact data
- orders and order state
- money, credits, refunds, commissions, payouts
- uploaded files and images
- admin actions and support actions
- secrets, tokens, service-role credentials

For each asset, ask:

- who owns it?
- who can read it?
- who can change it?
- what would abuse look like?

## 4. Trust Boundaries

Map boundaries explicitly:

- browser to backend
- public internet to auth layer
- tenant to tenant
- app to storage
- app to database
- app to edge function / webhook / queue worker
- agent to filesystem / shell / network

Anything that crosses a trust boundary needs explicit validation and authorization.

## 5. Dangerous Transitions

List transitions that deserve special testing:

- signup
- login / reset / invite claim / first access
- plan upgrade / downgrade
- support access / impersonation
- order creation / dispatch / completion / cancellation
- payment / refund / payout / commission release
- loyalty redemption / coupon use
- file upload / replace / delete
- status toggle / counter increment

For each transition, ask:

- can it be replayed?
- can it race?
- can it be called by the wrong actor?
- can it happen out of order?

## 6. Public Surface

Document every public-facing or `anon`-reachable entry:

- landing pages
- auth endpoints
- public APIs
- public RPCs
- public buckets or signed URL issuers
- edge functions and webhooks
- public search, lookup, and invite checks

Assume the first critical finding will often live here.

## 7. Abuse Hypotheses

Write concrete attack hypotheses:

- Can a guest enumerate users?
- Can one tenant read or overwrite another tenant's data?
- Can a user double-spend or refund after benefit release?
- Can uploads be used for XSS, SSRF-like fetches, or tracker URLs?
- Can support or admin context leak into the wrong tenant?
- Can the agent be prompt-injected into reading or exfiltrating secrets?

Do not move to coding or repair until you have at least one abuse hypothesis per major asset or workflow.

