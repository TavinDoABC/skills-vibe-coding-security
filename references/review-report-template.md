# Review Report Template

Use this template when delivering findings from the skill.

## Executive Summary

- What was reviewed?
- What was the risk level?
- Which findings are the highest priority?
- What is already fixed vs still pending deploy or migration?

## Findings

For each finding, record:

### Title

- Severity
- Affected component

### What was wrong

- Describe the vulnerable path in plain language.
- Name the actor, route, RPC, table, bucket, or workflow involved.

### Why it mattered

- Explain the actual impact.
- Avoid vague statements like "could be bad." Say what could be read, changed, or abused.

### Root cause

- missing auth
- weak authorization
- bad RLS
- broad public surface
- missing limits
- race condition
- business-logic flaw
- secrets exposure
- prompt injection / agentic boundary issue

### Repair

- What changed?
- Was it contained first?
- Were additional guardrails added?

### Validation

- How was the exploit replayed?
- What now fails that previously succeeded?
- What test or script proves the regression is closed?

## Residual Risks

List anything still open:

- pending deploy
- pending migration
- pending secret rotation
- pending manual infra step
- known low-risk issue deferred by product decision

## Recommended Next Actions

Prioritize by:

1. public exploitability
2. blast radius
3. tenant isolation impact
4. financial or business impact
5. ease of remediation

