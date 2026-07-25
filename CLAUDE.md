<!-- ENGINEERING-MANDATES:v1 -->
# Engineering Mandates

> Standing engineering rules for this repository. Every contributor and every
> AI agent must follow them. ERP-specific items apply only when this repo is a
> multi-tenant / ERP application. Failure to follow is a critical error.

## 1. Git & GitHub Workflow — no code changes outside a structured workflow

- **NEVER push directly to `main`.** One branch per task: `feature/<desc>`,
  `fix/<desc>`, `refactor/<desc>` (reference the issue id when available).
- **Issue first**: ensure/create a GitHub Issue (title, problem, scope,
  acceptance criteria) and link all work to it.
- Keep changes scoped to the issue; follow existing architecture and
  conventions; ensure type safety, multi-tenant safety (`company_id` isolation),
  and no regressions.
- Add/update tests: unit (Vitest), integration (tRPC caller flow), E2E
  (Playwright for real critical workflows — not just navigation).
- Commit often with conventional messages (`feat:`, `fix:`, `test:`); no vague
  "update"/"fix stuff" commits.
- Open a PR with: linked Issue · summary · screenshots (if UI) · test-coverage
  notes · risks/edge cases. Title `[Feature] …` / `[Fix] …`.
- Before "ready": all unit + integration tests pass · Playwright covers real
  workflows · no console errors or runtime failures · validated against a fresh
  tenant (for ERP flows).
- Self-review (remove dead code, clear naming, tenant-safe queries); address all
  review comments. Merge only after tests pass AND review is complete; prefer
  squash merge; then delete the branch and close the issue.
- Treat GitHub as the single source of truth: link PR ↔ Issue, use issue
  comments for progress and PR discussion for technical reasoning.

## 2. Environment Variables & Secrets — no hardcoded configuration

- **NEVER hardcode** API keys, secrets, URLs, tokens, or credentials. Everything
  environment-specific comes from env vars.
- Structure: `.env` (local, never committed) · `.env.example` (committed
  template, no secrets) · `.env.test` (safe test values) · `.env.production`
  (managed externally, never in repo).
- New variable: UPPERCASE, `_`-separated; `NEXT_PUBLIC_` prefix ONLY for
  client-safe values. Update `.env.example` with a placeholder. Classify
  PUBLIC / SERVER / SECRET.
- Access env vars through ONE centralized, schema-validated config layer
  (e.g. `src/env.ts` / `src/config/env.ts`) that fails fast — never scatter
  `process.env.X`. Validate all required vars at startup; crash early if
  missing/invalid.
- Keep variable names consistent across dev/test/prod; adding one means adding
  it everywhere without breaking existing envs.
- **Forbidden**: committing `.env` files · logging secrets · sending secrets to
  the frontend · service-role keys in client code · different var names across
  envs · silent fallbacks for critical config.
- Secrets live only in the deployment platform (Vercel/Docker) or CI/CD secret
  manager — never in the repo, code, or logs.
- Any env-var change ships via the Git workflow above, flagged "⚠️ Requires env
  update", with `.env.example` + config-validation + usage updated together.

### ERP-specific (when applicable)
- All reads/writes respect `company_id`; new tenants must work out-of-the-box
  (seed data properly); validate financial flows end-to-end (invoice → payment).
- `SERVICE_ROLE_KEY` is backend-only, never exposed to the client. Tenant
  isolation and business rules must not depend on env-based branching.
