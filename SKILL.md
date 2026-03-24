---
name: vibe-coding-security
description: Security playbook for building, auditing, and repairing AI-generated or "vibe coded" systems. Use when reviewing vibe-coded apps, writing security-first prompts, hardening Supabase/RLS/API flows, designing pentest checklists, or repairing vulnerabilities such as race conditions, IDOR, user enumeration, upload validation flaws, secrets exposure, and business-logic abuse.
---

# Vibe Coding Security

Use this skill when the task involves:

- auditing a system largely built with AI prompts
- creating a security-first workflow for vibe coding
- hardening apps that were built quickly and may have weak auth, RLS, validation, or business rules
- building a repair plan after a pentest or incident
- designing prompts, tests, and release gates so AI-generated code stays secure

This skill is based on a recurring pattern seen in real vibe-coded systems: security improves sharply when the operator forces explicit constraints, tests, and attack simulation. It gets much worse when the operator lets the model improvise business rules, auth, or validation.

## Operating Model

Always decide which lane the task belongs to before acting:

1. **Build lane**: The user is still creating the system and needs a secure workflow.
2. **Review lane**: The system exists and needs a security audit or pentest.
3. **Repair lane**: Findings already exist and you need to contain, patch, retest, and document them.

If the system is mixed or unclear, start in review lane and move into repair lane only after you can name a concrete issue.

## Core Rules

These rules are mandatory unless the user explicitly overrides them for a non-production prototype:

- Treat every client-controlled field as hostile.
- Never trust the frontend for authorization, pricing, limits, or workflow state.
- Prefer managed authentication over homemade auth.
- Require defense in depth in prompts and in implementation.
- Make authorization explicit per route, RPC, object, and business action.
- Keep secrets out of source code, commits, logs, screenshots, and prompts.
- Put hard limits on text, files, lists, retries, and search ranges.
- Use atomic operations or transactions for money, inventory, quotas, likes, redemptions, credits, and counters.
- Restrict public surfaces aggressively, especially Supabase `anon`, storage buckets, and edge functions.
- Validate uploads by MIME type, extension, size, ownership, and magic bytes when possible.
- Treat business logic as a security boundary, not just a product rule.
- Add tests for abuse cases, not just success cases.

## Workflow

### 1. Write a Security Contract Before Coding

Before generating or changing code, define:

- actors: guest, authenticated user, admin, support, internal worker
- assets: money, customer data, orders, messages, files, secrets, admin actions
- dangerous transitions: refunds, payouts, status changes, storage writes, plan unlocks, impersonation, invite claims
- public surfaces: marketing pages, auth pages, public APIs, webhooks, edge functions, Supabase `anon`, uploads

If the user is still building, use the template in [references/prompt-template.md](references/prompt-template.md).

### 2. Force Security Requirements Into the Prompt

Do not ask the model for "a secure app" in generic terms. State requirements directly:

- use defense in depth
- use managed auth
- prevent user enumeration
- rate-limit auth and sensitive endpoints
- validate server-side ownership and access on every mutation
- cap input lengths and file sizes
- use atomic operations for money and counters
- keep secrets in environment variables only
- generate abuse-case tests with the feature

Good vibe coding is not "let the model figure it out". Good vibe coding is narrowing the model's freedom at the cliffs.

### 3. Audit the Public Surface First

When reviewing an existing system, inspect in this order:

1. public pages and forms
2. auth flows and password reset
3. public APIs, webhooks, edge functions, RPCs
4. storage buckets and upload paths
5. RLS policies and role assumptions
6. financial logic, credits, refunds, and counters
7. admin and support impersonation flows

This catches high-impact issues early: open RPCs, bad RLS, public uploads, enumeration, missing auth, and writable operational endpoints.

Use the concrete checklist in [references/security-checklist.md](references/security-checklist.md).

### 4. Attack Business Logic, Not Just Endpoints

Many vibe-coded systems survive basic SQLi/XSS checks but fail at workflow abuse. Always test:

- double-submit and concurrent submit
- refund then payout
- claim reward then refund
- toggle-like and repeated state transitions
- coupon self-use or affiliate self-dealing
- draft vs published object ownership
- support/admin routes leaking tenant data
- public lookup endpoints that reveal account existence

If money, credits, referrals, loyalty, delivery pricing, or moderation are involved, assume business logic is the weakest layer until proven otherwise.

### 5. Require Security Tests as First-Class Output

Ask the model to produce:

- positive-path tests
- authorization tests
- concurrency/race tests
- validation boundary tests
- upload abuse tests
- regression tests for each fixed finding

If the code changes but the abuse tests do not exist, the fix is incomplete.

### 6. Use AI Against the System

After implementing or reviewing:

- ask the model to attack the system as an adversary
- ask for likely race conditions and business logic bypasses
- ask which endpoints should be impossible for `anon`
- ask which mutations lack ownership checks
- ask where secrets, tokens, or service-role behavior could leak

Do not trust the model's answer blindly. Use it to generate hypotheses, then verify with code and controlled tests.

## 7. Protect the Agentic Layer

Once the workflow uses an AI agent with shell access, repo write access, browsing, or file reads, the agent itself becomes part of the threat model.

Apply these rules:

- minimize filesystem scope
- minimize network scope
- never expose secrets the agent does not strictly need
- assume prompt injection can arrive through issues, comments, docs, HTML, copied logs, and repo files
- stage and review writes before release
- prefer sandboxed or isolated execution for code generation, testing, and exploit replay

When the user's setup is agentic rather than simple prompt-and-paste coding, read [references/research-materials.md](references/research-materials.md) and apply those controls as first-class requirements.

## Repair Protocol

When a finding exists, repair in this order:

1. **Reproduce**: Name the route, actor, payload, and real effect.
2. **Scope**: Identify who can exploit it and what data or state it touches.
3. **Contain**: Revoke public access, disable the route, tighten policy, or gate the feature if needed.
4. **Patch**: Fix the narrowest true cause, not just the visible symptom.
5. **Backstop**: Add or tighten validation, auth, RLS, rate limits, and ownership checks around the fix.
6. **Regression-test**: Add a test that proves the old exploit no longer works.
7. **Retest**: Replay the exploit path manually or with a script.
8. **Document**: Record what was wrong, what changed, and what still needs deployment or migration.

Never call a vulnerability fixed until the exploit path has been replayed and blocked.

## Supabase-Specific Guardrails

If the system uses Supabase, inspect all of these explicitly:

- RLS enabled on every sensitive table
- policies scoped by tenant, ownership, and action type
- `SECURITY DEFINER` functions reviewed line-by-line
- public RPCs limited to minimal read-only data
- edge functions requiring auth or internal secret when appropriate
- storage bucket policies tied to path ownership, not just `auth.uid() IS NOT NULL`
- service-role usage confined to trusted backend code

Many vibe-coded Supabase apps fail not because Supabase is weak, but because the developer leaves public surfaces too broad.

## Stack-Specific Guides

After reading the core workflow, load the guide that matches the stack:

- Supabase: [references/supabase-vibe-checklist.md](references/supabase-vibe-checklist.md)
- Next.js / React: [references/next-react-vibe-checklist.md](references/next-react-vibe-checklist.md)
- Rails: [references/rails-vibe-checklist.md](references/rails-vibe-checklist.md)
- Flask / FastAPI: [references/flask-fastapi-vibe-checklist.md](references/flask-fastapi-vibe-checklist.md)

If the system spans multiple stacks, read all relevant guides but keep the attack plan unified. Do not run separate disconnected reviews for frontend, backend, and database unless the user explicitly wants separate deliverables.

## Scripts

Use the bundled scripts when the task benefits from repeatable checks or report generation:

- `scripts/scan_supabase_public_surface.py`
  - heuristically scans current-state Supabase surface first, using `schema_dump.sql` and `supabase/config.toml`
  - groups `verify_jwt = false` by edge function instead of flooding line-by-line
  - separates expected storefront writes from truly broad mutation exposure
  - supports `--include-migrations` for historical drift review and `--format json` for machine-readable output
- `scripts/audit_storage_policies.py`
  - reviews Supabase storage bucket policies for broad guest/authenticated write access and missing path scoping
  - defaults to current-state-first mode and supports `--format json`
- `scripts/generate_vibe_pentest_report.py`
  - generates a markdown pentest template seeded with the attack paths emphasized in the video and in this skill
- `scripts/scan_race_condition_smells.py`
  - scans SQL and backend code for concurrency and idempotency smells such as `MAX()+1`, read-then-write business flows without visible guards, parallel mutations, and status transitions that may replay badly

These scripts do not replace review. They accelerate triage and help avoid forgetting common failure modes.

## Release Gate

Before approving a vibe-coded feature for production, require all of the following:

- auth path is explicit
- authorization path is explicit
- public surface is minimal
- inputs and uploads are bounded
- concurrency-sensitive actions are atomic
- abuse tests exist
- secrets are not in repo
- logs and errors do not leak sensitive internals
- docs note any required migration, deploy, or manual infra step

If one of these is missing, do not describe the feature as production-ready.

## References

Read these as needed:

- [references/video-findings.md](references/video-findings.md): lessons extracted from the YouTube case study, with the four participant patterns and what they got right or wrong
- [references/security-checklist.md](references/security-checklist.md): offensive and defensive checklist for reviews and pentests
- [references/prompt-template.md](references/prompt-template.md): reusable security-first prompt contract for vibe-coded systems
- [references/research-materials.md](references/research-materials.md): curated reading and source-backed takeaways from OWASP, GitHub, Anthropic, Veracode, Semgrep, and academic research
- [references/threat-model-template.md](references/threat-model-template.md): structured prompt for mapping actors, assets, trust boundaries, dangerous transitions, and likely abuses
- [references/review-report-template.md](references/review-report-template.md): template for documenting findings, repairs, regressions, and residual risks
- [references/supabase-vibe-checklist.md](references/supabase-vibe-checklist.md): Supabase-focused review and hardening guide
- [references/next-react-vibe-checklist.md](references/next-react-vibe-checklist.md): Next.js and React review and hardening guide
- [references/rails-vibe-checklist.md](references/rails-vibe-checklist.md): Rails review and hardening guide
- [references/flask-fastapi-vibe-checklist.md](references/flask-fastapi-vibe-checklist.md): Flask and FastAPI review and hardening guide
- [references/attack-catalog.md](references/attack-catalog.md): attack ideas pulled from the video and expanded into a reusable abuse catalog
