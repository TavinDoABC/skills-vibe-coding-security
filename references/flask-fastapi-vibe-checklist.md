# Flask / FastAPI Vibe Checklist

Use this guide when the system uses Flask, FastAPI, or a similar Python web stack.

## Highest-Risk Review Order

1. auth and dependency/middleware gates
2. request validation
3. direct object access and tenant scoping
4. file handling
5. async job or worker behavior
6. CORS, secrets, and deployment posture

## Authentication and Authorization

- Prefer maintained auth integrations over hand-rolled JWT/session code.
- In FastAPI, review dependencies on every route, not just global middleware.
- In Flask, review decorators, blueprint guards, and per-route checks.
- Confirm ownership is validated server-side for every record mutation.

## Input Validation

- Use explicit request models and length limits.
- Validate URLs, numbers, enums, and nested payloads.
- Reject oversized payloads and giant text blobs early.
- Ensure "same-domain" URL rules cannot be bypassed by query string abuse.

## Files and Media

- Validate extension, MIME type, size, and, when possible, magic bytes.
- Avoid saving untrusted filenames directly.
- Store files in tenant-scoped or ownership-scoped paths.
- Review any server-side fetch, transform, or proxy of user-provided URLs.

## Concurrency and Background Work

- Do not assume Python app-level checks are enough for financial flows.
- Put atomicity in the database or storage layer where possible.
- Review Celery, RQ, background tasks, or async workers for replay safety.

## CORS, Secrets, and Deployment

- Restrict CORS origins intentionally.
- Keep secrets in env vars only.
- Review debug settings, stack traces, and exception handlers.
- Ensure generated code did not hardcode keys to "fix deploy."

## Common Flask/FastAPI Vibe Failures

- route exists without auth dependency
- Pydantic or schema validation too loose
- direct object reference through predictable IDs
- file upload accepted by extension only
- background task can replay money or message side effects

