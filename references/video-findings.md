# Video Findings

Source context:

- YouTube video: [4DzMbBYXa7M](https://www.youtube.com/watch?v=4DzMbBYXa7M)
- Auto-generated Portuguese transcript retrieved on 2026-03-23

This file distills the security lessons from the four systems shown in the video. It is not a verbatim transcript. It is the working security model extracted from the cases.

## Global Conclusion

The video's practical conclusion is:

- AI does not produce secure code by default.
- AI can produce much safer code than expected when the operator forces security constraints, tests, and attack simulation.
- AI amplifies the operator.
- Weak operator plus high freedom produces fragile systems.
- Strong operator plus strong constraints can produce surprisingly robust systems.

## Case 1: Social Network With Strong Prompting

Observed behavior:

- The builder forced defense in depth from the prompt.
- They explicitly required Argon2, anti-enumeration responses, rate limiting, server-side validation, XSS/SQLi protection, and upload checks.
- The system resisted several obvious attacks.

Finding pattern:

- The main issue was not classic injection.
- The exploit came from business and content flow: editing a post allowed arbitrary external image URLs.
- That created a tracker-image problem, exposing user IPs when content loaded.
- A second major failure was operational: the AI tried to place secrets into code during deploy troubleshooting.

Lesson:

- Strong prompting materially improves baseline security.
- Even good prompts leave room for content-origin flaws and operational hygiene failures.
- "No secrets in source code" must be explicit.

## Case 2: Course Platform With Weak Security Scaffolding

Observed behavior:

- The builder defined only a few basic access rules.
- The rest of the implementation drifted into trial-and-error prompting.
- Features broke often and the builder accepted blind code repair loops.

Finding pattern:

- Concurrent purchases across different courses allowed state desync.
- Balance deduction happened once while multiple purchases succeeded.
- Refund flow amplified the exploit into money creation.
- Some inputs lacked size limits.

Lesson:

- Financial or credit logic must be atomic.
- Input size limits are security controls, not just UX details.
- Blind "fix the bug" prompting is dangerous because it increases code churn without preserving invariants.

## Case 3: Marketplace With Structured Workflow and Tests

Observed behavior:

- The builder used a staged framework to break work into smaller steps.
- The AI generated integration tests during development.
- Some tests already covered abuse and security scenarios.
- The builder pushed explicit prompt rules such as JWT revocation, access rules, and never trusting the frontend.

Finding pattern:

- The reviewer did not find a meaningful vulnerability during the video.

Lesson:

- The combination of structure, small steps, and tests behaves like a security multiplier.
- This is the closest case to a repeatable "secure vibe coding" workflow.
- Security improves sharply when every feature is validated before moving on.

## Case 4: Affiliate Course Platform With Supabase and Self-Attack Loop

Observed behavior:

- The builder used managed auth instead of rolling custom auth.
- They restricted RLS and asked for atomic operations.
- They used AI to attack the system and fed findings back into the repair loop.

Finding pattern:

- Affiliate commission and refund flow exposed a business-logic abuse path.
- A user could potentially self-deal through affiliate/refund timing if manual review failed.
- Input validation was strong overall, but a URL-length bypass remained through query string abuse on a same-domain image URL.

Lesson:

- Good RLS and auth do not protect against bad business economics.
- "Only same-domain URLs" is not enough if length and shape constraints still allow abuse.
- Self-attack loops are highly effective and should be standard.

## Security Principles Confirmed By the Video

These principles appeared repeatedly:

1. Security must be present in the prompt, not added as a vague wish.
2. Defense in depth changes model behavior.
3. Anti-enumeration, rate limiting, validation, and access control need explicit instructions.
4. Uploads need deeper validation than extension checks.
5. Race conditions must be assumed in money, credits, refunds, toggles, and counters.
6. Business logic is a security boundary.
7. Tests must include abuse cases.
8. AI should be used to attack its own output.
9. Secrets in code are a hard failure.
10. Managed auth is safer than inventing auth in a vibe-coded product.

## What This Skill Inherits From the Video

This skill deliberately adopts the strongest lessons from the video:

- narrow prompt freedom around security-sensitive work
- require explicit authorization and abuse constraints
- require atomic operations for sensitive state
- make AI-generated tests part of the default workflow
- treat self-pentest as a standard step
- use repair loops that always replay the exploit after patching

