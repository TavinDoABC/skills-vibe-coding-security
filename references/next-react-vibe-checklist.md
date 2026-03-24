# Next.js / React Vibe Checklist

Use this guide when the vibe-coded system uses React or Next.js.

## Core Rule

The client is presentation, not authority.

Anything hidden, disabled, or filtered in the UI must still be enforced on the server.

## Highest-Risk Review Order

1. route handlers / API routes / server actions
2. auth and middleware assumptions
3. client-submitted state
4. HTML rendering and sanitization
5. upload and media flows
6. environment variable exposure

## App and Route Security

- Review route handlers and server actions for auth and ownership checks.
- Do not treat middleware as the only authorization layer.
- Verify redirects do not imply actual permission checks.
- Confirm that server-rendered data is tenant-scoped before it reaches the client.

## Client Trust Violations

- Check whether price, role, status, or ownership comes from the client.
- Verify hidden buttons are backed by server checks.
- Replay disabled actions from DevTools or direct requests.
- Review optimistic UI flows for unsafe assumptions.

## Rendering and XSS

- Search for `dangerouslySetInnerHTML`.
- Review markdown, rich text, CMS, and help content rendering.
- Sanitize HTML before render, not just before save.
- Validate image and iframe embeds.
- Review third-party widget or embed configuration.

## Env Vars and Secrets

- Review every `NEXT_PUBLIC_` variable.
- Ensure private secrets stay server-side only.
- Confirm that AI or deploy tooling did not suggest inlining secrets into client config.

## Uploads and Media

- Validate type, size, origin, and path ownership.
- Review image proxies, remote image domains, and signed URL logic.
- Check whether same-origin media rules can be bypassed with query strings or transformed URLs.

## State and Workflow

- Review cart, checkout, loyalty, coupon, referral, and plan state for race or replay.
- Confirm server actions are idempotent where retries are likely.
- Add abuse tests for toggles, coupons, and checkout transitions.

