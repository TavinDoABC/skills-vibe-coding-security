# Vibe Coding Security

Security playbook for building, auditing, and repairing AI-generated or "vibe coded" systems.

This skill was designed for teams using LLMs, coding agents, or prompt-driven workflows to ship applications quickly without losing control of security fundamentals. It is especially useful for systems that mix public forms, auth, storage, business logic, webhooks, and database policies.

## What it covers

- security-first prompting before code generation
- review workflow for AI-generated applications
- repair workflow after findings or incidents
- Supabase / RLS / storage / edge-function hardening
- business-logic abuse testing
- race-condition and replay analysis
- pentest templates and repeatable heuristics
- agentic coding risks such as prompt injection, overbroad tool access, and unsafe secret exposure

## Best use cases

Use this skill when you need to:

- harden a vibe-coded MVP before production
- audit a codebase heavily built with AI prompts
- review Supabase public surfaces, RLS, RPCs, and storage
- translate pentest findings into concrete fixes
- create a safer prompt contract for future AI-assisted development
- test concurrency and idempotency risks in money, orders, referrals, rewards, or counters

## Included files

- [SKILL.md](./SKILL.md): main operating guide
- [agents/openai.yaml](./agents/openai.yaml): skill metadata
- [references/](./references): attack catalog, checklists, templates, and research notes
- [scripts/](./scripts): helper scanners and report generators

## Bundled scripts

- [scan_supabase_public_surface.py](./scripts/scan_supabase_public_surface.py)
  - scans current-state Supabase surface first
  - highlights `verify_jwt = false`, public RPC exposure, broad policies, and legacy drift
- [audit_storage_policies.py](./scripts/audit_storage_policies.py)
  - reviews bucket policies for overbroad access and weak path scoping
- [scan_race_condition_smells.py](./scripts/scan_race_condition_smells.py)
  - looks for `MAX()+1`, read-then-write flows, replay/idempotency gaps, and concurrency smells
- [generate_vibe_pentest_report.py](./scripts/generate_vibe_pentest_report.py)
  - generates a pentest checklist/report skeleton seeded with common vibe-coding attack paths

## Publishing checklist

Before publishing this skill publicly, verify:

1. No local absolute paths remain anywhere in the skill.
2. No secrets, tokens, project refs, or private URLs are embedded.
3. Example commands and file paths are generic enough for public reuse.
4. The repo includes a license if you want others to reuse it clearly.
5. The README explains what the skill is, who it is for, and how to use it.
6. Scripts run with standard Python and do not require private project files by name unless documented.

## Recommended repository structure

If you want to publish this as a standalone GitHub repo, this structure works well:

```text
vibe-coding-security/
  README.md
  LICENSE
  SKILL.md
  agents/
    openai.yaml
  references/
  scripts/
```

## Installation

Copy the folder into your local skills directory, for example:

```text
$CODEX_HOME/skills/vibe-coding-security
```

Or place it in a repo-specific agent/skills directory if your workflow supports project-local skills.

## Usage

Invoke it when a task involves security review or hardening of AI-generated systems, for example:

- "Use `vibe-coding-security` to audit this Supabase app."
- "Use `vibe-coding-security` to repair these race-condition findings."
- "Use `vibe-coding-security` to build a secure prompt contract for this MVP."

The main flow is in [SKILL.md](./SKILL.md). Start there.

## Suggested open-source extras

These are optional, but helpful if you want to make the repo easier to adopt:

- `LICENSE`
- `CHANGELOG.md`
- `CONTRIBUTING.md`
- one or two example outputs in an `examples/` folder
- a short release note describing the first public version

## Current status

The skill is already structured enough to publish. A license, changelog, and example folder are already included in this package.
