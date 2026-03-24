# Rails Vibe Checklist

Use this guide when the system is built with Ruby on Rails.

## Highest-Risk Review Order

1. controller auth and policy enforcement
2. mass assignment and strong params
3. ActiveStorage and uploads
4. transactions and locking
5. background jobs and idempotency
6. admin and backoffice flows

## Authorization

- Review Devise or chosen auth setup.
- Use explicit authorization with Pundit, CanCanCan, or equivalent.
- Confirm every controller action enforces ownership or role.
- Review nested resources for cross-tenant access.

## Strong Parameters and Model Trust

- Check every controller for strong params.
- Do not rely on model-level defaults alone to protect sensitive fields.
- Confirm users cannot set admin flags, plan state, ownership IDs, payout fields, or hidden workflow fields.

## Transactions and Race Conditions

- Use transactions for money, credits, purchases, refunds, reward redemption, and inventory.
- Use locking where concurrent purchase or payout is possible.
- Back uniqueness with DB constraints, not just Rails validations.

## ActiveStorage and Uploads

- Validate type and size server-side.
- Review whether users can replace or attach files to records they do not own.
- Sanitize or constrain file and URL inputs used in content rendering.

## Jobs and Callbacks

- Review background jobs for duplicate execution safety.
- Be careful with callback chains that hide side effects.
- Confirm refund, payout, email, and message jobs are idempotent.

## Common Rails Vibe Failures

- over-trusting scaffold defaults
- missing policy checks on non-CRUD actions
- controller-only validation without DB constraints
- money logic outside transactions
- broad ActiveStorage permissions

