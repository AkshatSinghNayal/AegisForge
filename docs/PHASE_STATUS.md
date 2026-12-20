# Phase status

Current phase: **Phase 18 — hybrid deployment configuration checkpoint (2026-12-20); acceptance and deployment blocked**.

The user selected Vercel + Render + private S3 + an isolated scanner VM, confirmed **Programmer.Space**, and chose platform-provided domains. Prepared root Render/Vercel profiles, AWS Terraform/storage/IAM/optional VM/CloudWatch, standalone scanner Compose, authenticated edge client-IP resolution, provider URL mapping, serialized explicit migrations, S3 evidence persistence/version-aware retention, exact-commit approval-gated release CI, deployment-boundary tests and the [production runbook](PRODUCTION_RUNBOOK.md). Automatic deployments and scanner activation remain disabled. No resources or public login were created.

Phase 18 local backend tests have since run in the acceptance follow-up below; live cloud/scanner acceptance remains unverified and the container-image release gate still fails. The later frontend follow-up has separate verification below. This checkpoint is not phase acceptance, permission to bypass gates, or proof of cloud operation. See [actual Phase 18 commands and limitations](TEST_REPORT.md#phase-18-deployment-configuration-checkpoint--2026-12-20). Phase 19 has not started.

## Automated local acceptance follow-up — 2026-12-20

The user authorized autonomous local verification/fixes. Fixed scan create/detail HTTP 500s caused by internal correlation metadata entering the strict public trigger parser, isolated process-global circuit tests, updated report streaming coverage, and separated integration/browser storage from retained development data. Updated frozen dependencies; both source dependency audits now report zero known advisories. Backend verification passed: **488 non-integration tests, 189 integration tests**; eight opt-in live-ZAP tests remain skipped. Frontend components passed **51 tests** in both serial and final default-command reruns, and the full production/lab browser suite passed **79 tests** without baseline updates. All **7 real-backend journeys** also passed (86 distinct browser journeys total), including SSE reconnect/replay, a failing demo gate and cancellation. Fixed the test migration-shell signal path and verified API/worker shutdown exit 0; the runner now rejects forced shutdown. Full evidence is recorded in [TEST_REPORT](TEST_REPORT.md); see [scope and confirmed fixes](AUTOMATED_ACCEPTANCE.md).

Previously deferred local Phase 17/18 tests now execute, including failure cases with synthetic provider/storage/edge doubles. This does not establish live cloud operation or full phase acceptance. Current production API image gate still **FAILS: 65 HIGH package/advisory occurrences, 22 unique advisories**, zero detected secrets. Other runtime images were not rescanned in this follow-up and historical blockers remain. Final Docker RECLAIMABLE: Images **1.47GB**, Build Cache **2.756GB**; neither exceeds 5GB. Existing volumes and the unrelated running container were preserved, and the project is stopped as it was initially. No deployment, push, target scan or Phase 19 was started.

## Frontend consistency follow-up — 2026-12-20

The user requested a page-wide typography, spacing, responsive-layout and usability correction while preserving colors. Shared product/public styles, account form order, accessible responsive navigation, loading/error/404 states and selected-organization navigation are corrected. Added browser coverage for every route family at 390, 768, 1280 and 1440px plus enlarged text and keyboard interactions. See [scope, corrections and limitations](FRONTEND_REVIEW.md) and [actual results](TEST_REPORT.md). This is a frontend follow-up, not Phase 19 or a clearance of the release blockers below.

Verification passed: **51 frontend unit/component tests and 79 browser tests**, with **7 opt-in real-backend journeys skipped**. ESLint, strict TypeScript, formatting and production build passed. All 53 reviewed routes passed layout/axe checks at each of the four widths, with additional finding-tab/wizard, keyboard and 200% text checks. Eight screenshot baselines were deliberately updated and inspected. Backend/cloud acceptance and the retained security release blockers are unchanged.

## Retained Phase 16 security verdict

**Phase 16 — strict review FAIL (2026-10-11); container release blockers remain**.

Strict review fixed unverified SMTP TLS and SMTP-dependent account-enumeration timing. Migration **0013** adds transactional encrypted identity-mail jobs with bound invitation organization scope, short retention, retries and terminal-payload cleanup. Both mail transports verify certificates and production requires STARTTLS. See [strict review and actual results](TEST_REPORT.md) and [security evidence](security/SECURITY_REVIEW.md).

Verification: **427 backend unit/security tests, 168 integration tests, 46 frontend tests and all 42 production plus 7 real-backend browser journeys passed**; eight live-ZAP tests skipped. Lint/types/build/static/dependency/secret checks passed. Migration roundtrips and all new mail failure cases passed. The real-backend journeys also verify SSE reconnect/replay, failing demo gates and cancellation. The ZAP image gate still fails with 670 high/critical package-advisory occurrences; other retained runtime findings also remain blocking. These are not non-blocking risk acceptances. Docker housekeeping: Images have 7.315GB reclaimable and Build Cache 1.449GB; image cleanup is a non-blocking recommendation. Git metadata is read-only. No next phase or deployment is authorized by this verdict.

## Phase 15 baseline

Administration now includes member activation/session revocation, policy availability, tenant scan controls, audited administration, safe job review and retention/credential maintenance. Migration 0012 adds audit metadata and immutable artifact purge receipts. See [operating guide](ADMINISTRATION.md) and [verification](PHASE15_TEST_REPORT.md). Production runtime-role grants and maintenance scheduling remain operator configuration. No subsequent phase or deployment was started.

## Phase 14 strict-review history

Phase 14 — strict review CONDITIONAL PASS (2026-09-25).

Phase 14 adds the reusable GitHub Actions workflow, API-key CLI, deterministic redacted CI summaries, optional PR comment updates, signed/deduplicated inbound webhooks and administrator setup UI. The strict review fixed five reproduced blockers: incomplete server CI replay fingerprints, order-dependent webhook delivery conflicts, unbounded trickling network requests, accumulated contradictory job summaries, and acceptance of passing summaries without evidence counts. See [setup and examples](GITHUB_ACTIONS.md), [current strict-review results](TEST_REPORT.md) and the [original implementation report](PHASE14_TEST_REPORT.md).

Verification: configured formatting/lint/type/schema checks and both builds passed; **378 backend non-integration tests, 145 PostgreSQL integration tests, 46 frontend tests, 2 Compose-runner tests and 2 relevant Chromium journeys passed**. Actionlint passed. GitHub setup was visually inspected at **390, 768, 1280 and 1440px**, with zero axe violations or horizontal overflow. The first integration run used stale image migrations; rerunning with current migrations passed the full suite including migration roundtrips. No schema change was needed.

Exact non-blocking limits: eight opt-in live ZAP tests skipped; no real GitHub-hosted workflow/artifact upload/PR publication; browser journeys use synthetic API fixtures. CLI total deadlines target the documented Linux runner/main thread, and hard runner loss remains best-effort for cancellation/artifacts. Older CI receipts can fail closed with 409 until expiry. Docker reclaimable space before testing was Images **633.4MB**, Build Cache **3.385GB**; neither exceeded 5GB. Phase 15 requires an explicit prompt and has not started.

Phases 0–8 remain implemented under their explicit prompts. Phase 9 adds worker-side versioned normalization, immutable per-observation evidence provenance, conservative comparable-scan lifecycle, authenticated findings/filter/detail/comparison APIs, audited review and the findings workspace. Phase 10 adds on-demand schema-constrained advisory AI and retained feedback. Phase 11 implements deterministic project policies and retained evaluations; reports remain deferred. See [normalization](FINDING_NORMALIZATION.md) and [Phase 9 verification](PHASE9_TEST_REPORT.md).

## Local runner follow-up — 2026-09-29

Added a separate manually dispatched/reusable self-hosted test workflow and a local-only CLI adapter for the exact Compose loopback origins. The production workflow and CLI remain unchanged. See [local setup and end-to-end checks](GITHUB_LOCAL_TEST.md). No deployment, key creation or live GitHub scan/comment was performed. Local verification passed: 29 focused CLI tests, 389 backend tests, 46 frontend tests, configured lint/type/schema checks and builds, and actionlint. The unauthenticated loopback readiness probe returned connection refused; restore the local API before dispatch. See [test report](TEST_REPORT.md).

Known deferred limitation: the target-registration validator cannot reach the isolated Phase 8 fixture at `172.30.88.10` under the current Compose topology. A future documented networking decision must provide a narrowly scoped validation path while preserving isolation; no ad hoc network attachment or authorization bypass is planned. The user selected `http://testphp.vulnweb.com` for current Phase 14 passive verification instead; this selection is not a claim of successful registration or scan completion. See [scanner limitation and verification target](SCANNER.md#intentionally-vulnerable-demo).

## Local scanner setup follow-up — 2026-10-02

An opt-in isolated static frontend and fixed Unix-socket validation relay are implemented in separate Compose files; no production workflow, target-validation bypass, application network attachment for ZAP or direct database authorization was added. Setup builds real images, uses the dedicated rootless daemon and retains scanner resource limits. **Live validation is blocked:** the current host delegates only memory/pids, and Docker rejects NanoCPUs. An administrator must enable CPU delegation before starting the target/runtime or claiming end-to-end verification. Unit tests and image builds do not constitute a passing real scan. See [exact host fix and startup steps](LOCAL_SCANNER.md). No target was registered and no scan or Actions run was started in this follow-up.

## Execution checklist

- [x] Phase 0 — documentation baseline
- [x] Phase 1 — executable tooling and infrastructure verification
- [x] Phase 2 — design system and development laboratories
- [x] Phase 3 — public website and touch-target follow-up
- [x] Phase 4 — database foundation and API conventions, including strict-review corrections
- [x] Phase 5 — identity, organizations, RBAC and onboarding; security/browser/regression gates passed
- [x] Phase 6 — projects, targets, secret references and scan policies; security/migration/browser/regression gates passed
- [x] Phase 7 — mock scan lifecycle, durable dispatch, live SSE and scan UI; backend/frontend/live-worker checks passed
- [x] Phase 8 — isolated ZAP execution and immutable encrypted artifact collection
- [x] Phase 9 — evidence-preserving finding normalization, review and comparison; backend, browser, security and build checks passed

- [x] Phase 10 — strict advisory AI providers, bounded private inputs, retained versions, feedback and safe guidance UI; security, database, browser and build checks passed

- [x] Phase 11 — deterministic policy engine, structured builder, immutable evaluations; unit/security/database/browser/build checks passed

Phase 11 implementation and verification are recorded in [PHASE11_TEST_REPORT](PHASE11_TEST_REPORT.md) and [POLICY_ENGINE](POLICY_ENGINE.md). The Phase 10 strict review is recorded in [TEST_REPORT](TEST_REPORT.md); [PHASE10_TEST_REPORT](PHASE10_TEST_REPORT.md) retains the original implementation handoff. The next phase requires an explicit user prompt; reporting and later phases remain unimplemented. Historical records below retain their original handoff state. Current behavior is documented in [AUTHENTICATION](AUTHENTICATION.md), [CONFIGURATION](CONFIGURATION.md) and [SCAN_ORCHESTRATION](SCAN_ORCHESTRATION.md).

## Phase 0 historical discovery

The workspace contained no source files, dependencies, lint configuration or existing documentation. `.git`, `.agents` and `.codex` were empty read-only directories. `git status --short --branch` failed with exit 128: not a Git repository. No production code was added. Runtime `.env.example` is deferred to the executable scaffold because no environment variables exist yet.

## Verification record

Completed on 2026-09-05. The repository contains 12 Markdown files: the 11 requested documents plus README.md. No production code or dependency/configuration files were added.

| Command/check                                                          | Exact result                                                                                                                                                                                                                                                                               |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `ls -la` and `ls -la .git .agents .codex`                              | Exit 0; empty protected metadata directories, no existing source                                                                                                                                                                                                                           |
| `rg --files --hidden -g '!.git/**' -g '!node_modules/**'` at discovery | Exit 1; no files matched                                                                                                                                                                                                                                                                   |
| `git status --short --branch`                                          | Exit 128; `fatal: not a git repository (or any of the parent directories): .git`                                                                                                                                                                                                           |
| `python3 /tmp/write_aegis_phase0.py`                                   | Exit 0; wrote first 7 documentation files                                                                                                                                                                                                                                                  |
| `python3 /tmp/write_aegis_phase0_remaining.py`                         | Exit 0; wrote 4 additional documentation files; status added separately                                                                                                                                                                                                                    |
| `python3 /tmp/check_aegis_phase0.py` final run                         | Exit 0; 12 required/nonempty docs and valid local links/fences, Markdown-only files, 9 mapped synopsis modules, 35 complete entity ownership/retention rows, 8 required threat categories, 13 valid acyclic forward state edges with no outgoing terminal edge, 3 Mermaid blocks extracted |
| Temporary npm tooling installation                                     | Initial restricted request failed EAI_AGAIN (exit 1); approved retry with temporary cache succeeded (exit 0, 260 packages added outside repository)                                                                                                                                        |
| Mermaid CLI rendering, commands below                                  | All three final renders exit 0; context 25,062-byte SVG, sequence 43,744-byte SVG, state 44,145-byte SVG                                                                                                                                                                                   |
| SVG XML validation using Python ElementTree                            | Exit 0; all three outputs are valid SVG roots with nonempty viewBoxes                                                                                                                                                                                                                      |
| Markdown lint                                                          | Not run: no configured linter or Markdown lint configuration exists                                                                                                                                                                                                                        |
| Application formatting/types/unit/integration/E2E/build                | Not applicable: Phase 0 contains documentation only and no application tooling                                                                                                                                                                                                             |

Temporary checks initially caught incorrect expected row/edge counts in the scratch validation script; those expectations were corrected to the reviewed catalog/graph. Model review also added explicit import, authorization, disposition and email-verification records. The first sequence render failed due to semicolons in message labels; labels were corrected and the final render succeeded. A restricted Chromium launch failed with `Operation not permitted`; rendering succeeded using approved escalation. These failures were resolved, not counted as passing checks.

Exact successful rendering commands (scratch tools and outputs remain outside the repository):

```sh
/tmp/aegis-phase0-tools/node_modules/.bin/mmdc -i /tmp/aegis-phase0-diagram-1.mmd -o /tmp/aegis-phase0-diagram-1.svg -p /tmp/aegis-puppeteer.json
/tmp/aegis-phase0-tools/node_modules/.bin/mmdc -i /tmp/aegis-phase0-diagram-2.mmd -o /tmp/aegis-phase0-diagram-2.svg -p /tmp/aegis-puppeteer.json
/tmp/aegis-phase0-tools/node_modules/.bin/mmdc -i /tmp/aegis-phase0-diagram-3.mmd -o /tmp/aegis-phase0-diagram-3.svg -p /tmp/aegis-puppeteer.json
```

## Manual review

Open README and follow its links. In a Mermaid-enabled Markdown viewer inspect CONTEXT and CONTAINERS, then review the state table's passive/active guards and universal failure edges. Trace any synopsis module through BUILD_PLAN to TEST_MATRIX. Review DATA_MODEL retention defaults and the role matrix in API_CONTRACT before implementing them. The diagrams have been renderer-validated; they are not application behavior tests.

## Known limitations

No application behavior, scanner security boundary, policy engine, retention jobs or deployment exists yet. These documents specify planned controls. Stable version resolution and lockfiles belong to Phase 1. Retention defaults and later phase numbering are explicit baseline decisions that can be revised by the user. The source synopsis contains broader claims than the MVP; advisory remediation and audit reports do not imply automatic verified fixes or compliance certification.

## Commit and next-phase gate

Repository setup was authorized after Phase 0. SSH access to `git@github.com:AkshatSinghNayal/AegisForge.git` succeeded; its existing `main` contained only the title README at `19ed322`. Local Git was initialized, origin fetched, and local main attached to that history while preserving all documentation. Local main now tracks origin/main. The earlier Git failure above is historical and resolved. Phase 1 is architecturally unblocked; no next phase starts automatically.

## Phase 1 implementation and verification — 2026-09-05

Implemented `apps/web` (React/strict TypeScript/Vite, Tailwind, requested libraries, aliases, environment validation, real health UI, Vitest/RTL/Playwright), `apps/api` (uv/FastAPI/settings, async SQLAlchemy/Redis health, JSON correlation logging, Celery, Alembic, pytest/Ruff/mypy), Dockerfiles and Compose dev/prod/test configurations, local credential setup, cleanup and Compose assertion scripts, Make targets and CI. Root manifests, lockfiles, `.env.example`, README and phase decisions/tests are included. No authentication, scanning, domain tables or product pages were added.

Environment evidence: default Node 20.19 and Python 3.10 were unsuitable for the selected stack. Verification used the bundled Node 24.19.0 and Python 3.12.14, pnpm 11.19.0, uv 0.12.10 installed under `/tmp/aegis-tools`, and standalone Compose 5.5.1. Network installs and browser/test execution required approved sandbox escalation. Temporary tooling is not committed.

Exact successful application gate (environment prefix selects the available runtimes; ordinary developer machines use the README commands):

```sh
PATH=/home/akshat/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin:/tmp/aegis-tools:$PATH UV_CACHE_DIR=/tmp/aegis-uv-cache make check build test-e2e
```

| Command/check                                                                              | Result                                                                                                                                                       |
| ------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `pnpm install --frozen-lockfile=false`                                                     | Resolved exact frontend pins and compatible TypeScript; no remaining peer conflict                                                                           |
| `uv sync --project apps/api --python <bundled Python 3.12>`                                | Resolved and installed stable backend lockfile                                                                                                               |
| `make check`                                                                               | Prettier, ESLint, Ruff, strict TypeScript, strict mypy passed; 4 frontend and 8 backend tests passed, 3 real-service integration tests deliberately excluded |
| `make build`                                                                               | Vite production distribution and API sdist/wheel built successfully                                                                                          |
| `make test-e2e`                                                                            | 1 Chromium browser test passed against production frontend assets; controlled ready/unavailable HTTP responses and keyboard refresh                          |
| `COMPOSE=/tmp/aegis-tools/docker-compose python3 scripts/check_compose.py`                 | Dev/prod configuration and network/credential/port assertions passed; scanner profile is opt-in, digest-pinned, without network/ports                        |
| Official registry manifest checks for all 7 image tags                                     | HTTP 200; ZAP digest recorded in Compose                                                                                                                     |
| `/tmp/aegis-tools/docker-compose up --build -d --wait` with approved escalation            | Exit 1: no Docker socket at `/var/run/docker.sock`; daemon not installed/running in this environment                                                         |
| Docker image builds, live services, real-service integration and fresh/repeated migrations | Original run unavailable; **passed on 2026-09-06** during the Phase 3 review                                                                                 |

Initial checks exposed TypeScript/ESLint incompatibility, an obsolete Redis stub package, pytest config discovery from the root, and the default Node runtime mismatch. These were corrected. The passing backend run reports two upstream deprecation warnings (Starlette's httpx compatibility and AnyIO portal alias); no failing tests. After the final secret-input protection, backend Ruff and strict mypy passed, all 9 backend tests passed (3 real-service tests excluded), and the API sdist/wheel rebuilt successfully. Frontend, browser and Compose checks passed after their last changes. Local environment setup was additionally checked in an isolated temporary directory: mode 0600, nonempty generated credentials, and byte-for-byte preservation on a second run.

### Manual review and boundaries

Reviewed the health root's status/error copy and keyboard flow (browser-automated), secret-free JSON log allowlist, blank example credentials, setup's preserve-existing behavior, Compose production overrides, non-root images and scanner isolation. No visual browser inspection, container startup, scanner operation or deployment has been claimed. The ZAP health check measures its idle process only. Domain migrations, demo data and per-target scan controls remain deferred.

### Original infrastructure gate — resolved on 2026-09-06

The originally outstanding gate was executed successfully on 2026-09-06: development and production image builds/startup, all default service health checks, real PostgreSQL/Redis tests, repeated migrations and the production `/health/ready` proxy. Phase 1 is now checked complete. Remote CI execution is not claimed; the local gate is documented in TEST_REPORT.

### Final local handoff

The final available checks pass: 4 frontend tests, 9 backend tests, 1 Chromium journey, formatter/lint/strict types, production web and API packages, and rendered Compose assertions. At the original handoff Docker verification was unavailable. That gate is now complete with actual successful startup, image builds, integration tests and repeated migrations recorded below; the earlier partial handoff is superseded.

## Phase 2 implementation and verification — 2026-09-05

Implemented the explicitly requested frontend-only scope. Files: `apps/web/src/ui/index.tsx` (all requested primitives and original shield/anvil wordmark), `src/ui/shells.tsx` (responsive public/app shells and scoped Lenis), `src/dev/UiLab.tsx`, `src/dev/MotionLab.tsx`, `src/style.css` (semantic tokens and responsive styling), and compile-time development routes in `src/main.tsx`. Added component/browser tests, four screenshot baselines, axe 4.13.0 as an exact dev dependency and updated pnpm lock. Updated README, BUILD_PLAN, DECISIONS, TEST_MATRIX, DESIGN_SYSTEM and `.env.example` (no new runtime settings). No backend code, migrations, product pages or scan execution was added.

Decisions: original charcoal/mint/ember identity, local system fonts, native semantic controls and top-layer overlays, 1024px sidebar breakpoint, isolated development imports, transform/opacity motion with full reduced-motion document flow. Full public pages in the provisional roadmap are superseded by this user's narrower Phase 2 prompt. All mocks are visibly illustrative.

### Commands and results

Commands used the available Node 24/uv toolchain prefix:

```sh
PATH=/home/akshat/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin:/tmp/aegis-tools:$PATH UV_CACHE_DIR=/tmp/aegis-uv-cache make check build
PATH=/home/akshat/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin:/tmp/aegis-tools:$PATH pnpm --filter @aegisforge/web exec playwright test --update-snapshots
PATH=/home/akshat/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin:/tmp/aegis-tools:$PATH pnpm --filter @aegisforge/web exec playwright test
```

| Check                              | Result                                                                                                                             |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Prettier, ESLint, Ruff lint/format | Passed                                                                                                                             |
| Strict TypeScript / mypy           | Passed                                                                                                                             |
| Vitest / existing backend pytest   | 9 frontend passed (including 5 component interaction tests); 9 backend passed, 3 service integration tests deliberately excluded   |
| Production web and API packages    | Passed; development lab text/GSAP absent from built JavaScript                                                                     |
| Chromium browser suite             | 19 passed: health, two production exclusions, 14 viewport checks, modal/sidebar/popover interaction, motion/reduced-motion cleanup |
| Axe accessibility smoke            | Zero WCAG A/AA violations for both labs at 390 and 1440px                                                                          |
| Screenshot baselines               | Four full-page Chromium/Linux images: UI/motion at 390/1440px; visually reviewed and compared                                      |
| Viewport overflow                  | No horizontal overflow at 360, 390, 768, 1024, 1280, 1440, 1920px                                                                  |

Initial authoring syntax/type errors and a dropdown accessible-name test mismatch were fixed before the final gate. Browser testing exposed native dialog Shift+Tab reaching browser chrome; explicit wrapping fixed it. The decorative-arrow accessibility fix changed only the dropdown spacing in two UI screenshots; the reviewed baselines were updated. The final 44px wordmark touch target also adjusted its vertical alignment; the two motion screenshot diffs were reviewed and accepted. Restricted dependency installation failed on pnpm store access, browser startup failed inside the sandbox, and the existing backend test runner stalled there; approved unrestricted execution passed. Upstream backend deprecation warnings remain unchanged. These initial failures are not counted as passing checks.

### Visual/manual review and limitations

Inspected all four full-page screenshots for hierarchy, readable wrapping, grid/stack behavior, table containment and reduced-motion panels. Browser-automated manual-style checks exercise modal focus wrap/restoration, Escape, popover dismissal, mobile drawer navigation, normal pin creation, count-up, live reduced-motion changes and Lenis removal on app-shell navigation. No direct interactive human screen-reader review or non-Chromium browser certification is claimed. No supplied StackHawk media was available in this workspace; all identity/composition is original. Light-theme overrides are architecturally possible but not implemented or tested.

At the Phase 2 handoff, live infrastructure verification was outstanding. The Phase 3 review on 2026-09-06 completed it using Docker. Phase 2 remains unchanged; no schema changes were introduced.

## Phase 3 public website — 2026-09-05

Implemented the explicitly requested public frontend scope in `apps/web/src/marketing/`: home, shared public layout/cockpit/metadata, five dedicated feature routes, platform, project packaging, searchable docs and five child guides, security/privacy/terms, original responsive styles and four-step GSAP story. `src/Routes.tsx` owns lazy routes; health moved to `/status` and lab navigation follows it. Added `scripts/seo.mjs`, public environment validation, static metadata/sitemap/robots generation, Playwright marketing acceptance and configuration rejection tests. Updated README, BUILD_PLAN, DECISIONS, TEST_MATRIX and `.env.example`. Dockerfile and Compose forward the public site origin/contact settings into dev and production builds. No dependencies or lockfile resolutions changed, no backend schema changes and no deployment.

Decisions: mint/cyan grid cockpit in original HTML/CSS; four steps across 320vh with scrub 0.8 and no snapping; normal-flow mobile/reduced-motion fallback; Lenis lifecycle limited to public layouts. Workspace CTAs lead to substantive setup docs because registration is unavailable. Every product specimen is illustrative and planned integrations are labeled. Security contact and canonical origin are validated public build settings. System fonts need no preload; there are no image assets requiring responsive/lazy loading. Page families are code-split; GSAP loads in the home chunk. Static per-route HTML provides SEO metadata before JavaScript; bodies are client-rendered with a no-JavaScript notice.

### Commands and results

The environment prefix selects the available Node 24/Python 3.12/uv toolchain:

```sh
PATH=/home/akshat/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin:/tmp/aegis-tools:$PATH UV_CACHE_DIR=/tmp/aegis-uv-cache make check build test-e2e
```

- Formatter, ESLint, Ruff, strict TypeScript and mypy passed.
- Vitest: 10 passed. Existing backend pytest: 9 passed, 3 real-service integration tests deselected; two unchanged upstream deprecation warnings.
- Vite production bundle and API sdist/wheel passed. SEO generation completed for 17 public routes.
- Initial browser regression: 27/29 passed; a React title with multiple children produced an empty title. Fixed to a single interpolated string; the next run passed 29/29 including axe.
- Final expanded browser run: **30 passed** (52.7s), including all 17 routes, six responsive widths, axe home checks, pin transitions/cleanup, mobile/reduced-motion/short-height flow, CTA/search behavior, static SEO without JavaScript, trailing-slash routing and Lenis removal.

Restricted Vite/browser startup failed with EPERM; approved external-sandbox execution succeeded. An initial formatter invocation included `.env.example`, which has no Prettier parser; configured repository formatting passes. The first expanded browser run passed 29/30: Playwright read empty text from the noscript element despite the notice being present; the check now verifies the original HTTP response alongside no-JavaScript title/canonical assertions. Initial script lint errors were fixed by importing Node URL. Route components moved out of the entry point to clear Fast Refresh warnings. Trailing-slash route normalization handles static directory hosting without selecting the wrong content.

Final browser command after the last frontend adjustments (includes a fresh production build):

```sh
PATH=/home/akshat/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin:$PATH pnpm --filter @aegisforge/web test-e2e
COMPOSE=/tmp/aegis-tools/docker-compose python3 scripts/check_compose.py
```

Compose configuration assertions passed after the public build-setting wiring. Live development/production image builds and startup subsequently passed on 2026-09-06. Final frontend ESLint passed with no warnings; Git whitespace validation passed. The repository gate's browser portion initially failed as described above and was rerun successfully; it is not represented as a single uninterrupted green command.

### Visual review and limitations

Inspected the 390px mobile and 1440px desktop full-page home screenshots for typography, sequence, wrapping, technical-panel containment, original branding and stacked reduced-motion content. Browser checks exercise actual desktop pin transitions and cleanup, mobile navigation, route CTAs, search and accessibility. No supplied reference video exists in this workspace: the written alternating product-story rhythm is implemented, but exact video similarity cannot be verified. No human screen-reader test, non-Chromium certification or Lighthouse score is claimed. No real scanner findings, integrations, account creation or paid plans are presented as available.

`VITE_SITE_URL` defaults to localhost with disallow-all robots. Set a real origin and verified `VITE_SECURITY_CONTACT` before public operation. Disclosure remains an explicit configuration placeholder as requested. Phase 1 Docker image/startup/integration/migration checks passed in the strict review below. Next architectural work is identity/organizations/application shell, subject to an explicit next-phase prompt. Stop after Phase 3.

## Phase 3 strict review and Docker gate resolution — 2026-09-06

**Verdict: CONDITIONAL PASS.** All confirmed implementation blockers were fixed and the complete final regression passed. The remaining limits concern visual-reference verification, browser/accessibility certification and public-deployment configuration, not a missing Docker daemon. No next-phase implementation was started.

Reviewed the original Phase 3 requirements, commit `8581b10`, its diff, public route implementations, configuration, tests and earlier handoff. Fixes are confined to Phase 3:

- Normalize case-variant public paths and documentation slugs before content lookup and canonical generation. `/SECURITY` previously crashed; other uppercase routes could select pricing instead of their intended content. Explicit case-variant regressions pass.
- Move focus to the new page/anchor heading after client navigation, including footer keyboard navigation and mobile drawer navigation. Both regressions pass.
- Correct the setup guide to invoke the environment-creation script directly. Copying the blank example first prevented credentials from being generated and could overwrite existing local configuration. A temporary-directory regression verifies credential generation and preservation on repeat.
- Share the validated environment schema between browser and SEO build, safely reject malformed URLs, and fail builds for invalid contacts with field-only diagnostics. Invalid scheme/origin/credential/header-injection cases and positive configured SEO output are tested.
- Expose a complete nonvisual workflow summary so hidden pinned panels do not hide steps from screen-reader navigation. Visual mock panels are decorative to assistive technology; the summary has every step and evidence-boundary row. Unit and browser accessibility regressions pass.
- Add the requested small mobile in-view story transitions while retaining normal flow and reduced-motion behavior.

Final local verification: Prettier, ESLint, Ruff, strict TypeScript and mypy passed; **18 frontend tests**, **9 backend unit/security tests**, **3 real-service integration tests**, web/API package builds and **42 Playwright tests** passed. Axe checked all **17 public routes × 7 widths = 119 combinations**, using WCAG 2 A/AA, 2.1 A/AA and 2.2 AA tags, with zero violations. Widths: 360, 390, 768, 1024, 1280, 1440 and 1920px. Browser checks also cover the two requested defects, complete nonvisual workflow, mobile animation/menu behavior, pin containment/cleanup, reduced motion, static SEO, search and CTAs. Screenshots were inspected at the four requested review widths and additional overview captures at 360/1024/1920px.

Docker access initially used stale process group membership; `sg docker` activated the user's already-configured group without changing system permissions. The isolated Compose project `aegisforge-phase3-review` had no pre-existing containers or volumes. `docker compose config --quiet` passed. Development `up --build -d --wait --wait-timeout 240` passed with web/API/worker/PostgreSQL/Redis healthy. All 3 real-service tests passed, including separately unreachable database and Redis returning 503. `alembic upgrade head` succeeded twice against the real database (no domain revisions exist yet). Production override image builds/startup passed with all five services healthy; Nginx served all 17 routes with the configured localhost:8080 canonical origin, `/health/live` returned 200/alive, and `/health/ready` returned 200/ready.

Teardown `down --volumes --remove-orphans` succeeded. Label-filtered assertions confirmed **zero review containers, zero review volumes and zero review networks** afterward. Other projects and cached images were preserved. The opt-in idle ZAP profile was configuration-validated, not started; no target scan was run.

See [TEST_REPORT](TEST_REPORT.md) for exact commands, reproduced failures and complete scope/limitation details. The original blocked integration notes above are historical; no required backend test remains unexecuted because of Docker availability.

## Retroactive Phase 0–2 review — 2026-09-06

Read the original Master Context and Phase 0/1/2 prompts from the earlier tasks, the separate phase commits and subsequent changes, architecture contracts, implementation and executable tests. Verified a clean export of `888ae88` with newly generated credentials and no copied dependency directories or data volumes. System dependency caches and Docker layers were reused.

- Phase 0: **PASS** after correcting stale identity phase mappings, planned-versus-existing repository layout, AGENTS baseline wording and the design guide’s health URL. All 35 entity ownership/retention rows and 13 acyclic forward state edges checked; all three current Mermaid diagrams rendered. Deferred tenant/scanner/AI/report contracts are not claimed as implemented.
- Phase 1: **PASS**. Frozen setup, quality and package builds passed. Fresh development and production Compose projects each had web/api/worker/postgres/redis healthy. Real-service integration: 3 passed; existing-head migration twice, temporary revision generation/upgrade/downgrade and unmocked Nginx browser health refresh passed. Remote hosted CI was not run; its local commands were exercised. No domain migration exists or is introduced.
- Phase 2: **CONDITIONAL PASS** after fixing two reproduced shared-component defects. Final browser suite: 49 passed, including all requested widths, four unchanged screenshot baselines, 119 public axe/layout combinations, and 14 lab target/axe combinations. All measured visible enabled lab targets meet 44px; Phase 3 links listed above do not. Phase 3 remains unchanged. Chromium only; no human screen-reader certification.

Updated AGENTS, README, BUILD_PLAN, DECISIONS, DESIGN_SYSTEM, TEST_MATRIX, this status and TEST_REPORT. Code changes are limited to Phase 2 primitives, their unit regressions and seven browser regression cases. `.env.example`, dependencies, backend and Phase 3 files required no changes. See TEST_REPORT for commands, failures and teardown evidence. No Phase 4 work started; identity remains an architectural prerequisite awaiting an explicit phase prompt.

## Authorized touch-target follow-up — 2026-09-06

**PASS for R012-04:** expanded footer, home outcome and docs masthead anchor hit areas through padding and 44px minimum width/height, preserving text size. Added seven targeted browser regressions asserting actual bounding-box dimensions and nonempty/expected link groups. The test reproduced the original failures at 360px before the fix, then passed at all seven required widths.

Final verification: **56 browser tests passed (5.8 minutes)**, including 119 public route/width axe and overflow combinations with no violations, all seven new target-size cases and existing lab/screenshot/keyboard/motion checks. Formatter/lint/strict types, 20 frontend tests, 9 backend unit/security tests and web/API builds passed. Backend tests and API build required approved retries after sandbox restrictions; Docker integration was not rerun for this CSS-only change. See TEST_REPORT for exact commands and failed-attempt accounting.

The previous Phase 2 consumer touch-target condition is resolved by this explicitly authorized Phase 3 follow-up. Human assistive-technology and non-Chromium testing remain unclaimed. Changed marketing.css, marketing-targets.spec.ts, README, DECISIONS, PHASE_STATUS and TEST_REPORT; no runtime settings, dependencies or next-phase work.

## Observability infrastructure scaffold — 2026-09-06

User-authorized infrastructure addition only; no new application phase started. Added Prometheus/Grafana to `docker-compose.yml`, empty Prometheus configuration and Grafana datasource provisioning under `infra/`, persistent named volumes, internal-only networking and health checks. Extended `scripts/check_compose.py` isolation/storage assertions and updated README, container architecture, decisions and `.env.example` comments. No dashboards, alert rules or scrape targets; Phases 16/17 remain deferred. The next application phase remains subject to explicit authorization.

Verification commands/results (Docker commands used `sg docker -c` outside the sandbox to activate existing group membership):

- `make compose-config`: dev/prod/scanner configuration and isolation assertions passed, including no published observability ports and internal network membership.
- `docker compose -p aegisforge-observability-check up --build -d --wait --wait-timeout 240`: all seven default services healthy.
- `docker compose -p aegisforge-observability-check -f docker-compose.yml -f docker-compose.prod.yml up --build -d --wait --wait-timeout 240`: production build and all seven services healthy.
- `docker compose -p aegisforge-observability-check exec -T prometheus promtool check config /etc/prometheus/prometheus.yml`: valid. Live `/api/v1/targets` returned empty active/dropped target lists. Grafana `/api/datasources/uid/prometheus` confirmed the default, read-only datasource URL; `/api/datasources/uid/prometheus/health` returned OK, with no manual datasource creation.
- `docker compose -p aegisforge-observability-check -f docker-compose.yml -f docker-compose.prod.yml up -d --force-recreate --wait --wait-timeout 120 prometheus grafana`: healthy after recreation. Test marker files in `/prometheus` and `/var/lib/grafana` survived, and datasource connectivity passed again.
- `UV_CACHE_DIR=/tmp/aegis-uv-cache make UV=/tmp/aegis-tools/uv lint typecheck`: formatter, ESLint, Ruff, TypeScript and mypy passed (executed as part of the combined quality command). Host Node 20 failed Vitest initialization; `PATH=/home/akshat/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin:$PATH pnpm --filter @aegisforge/web test` used Node 24.19.0 and passed all 20 tests. An intermediate container run passed 19/20 because the dev image omits `.env.example`, which the setup test requires.
- `UV_CACHE_DIR=/tmp/aegis-uv-cache /tmp/aegis-tools/uv run --project apps/api pytest -c apps/api/pyproject.toml apps/api/tests -m 'not integration'`: 9 passed outside the sandbox; sandboxed TestClient execution stalled and was interrupted. Same uv/cache prefix with `uv build --project apps/api`: wheel and source distribution built successfully.
- `docker compose -p aegisforge-observability-check -f docker-compose.yml -f docker-compose.test.yml run --rm --build api`: 3 real-service integration tests passed. Existing Starlette deprecation warnings remain.
- `docker compose -p aegisforge-observability-check -f docker-compose.yml -f docker-compose.prod.yml down --volumes --remove-orphans`: remove only the temporary verification resources after checks; application data from other projects is preserved.

No browser E2E/manual UI checks were run: this change adds no UI or publicly reachable Grafana route. The opt-in idle scanner was configuration-validated, not started; no scans were run. Grafana retains its image-default initial login behavior on this isolated scaffold; later access deployment must configure authentication. This is not functioning monitoring coverage yet.

## Phase 4 — database foundation and API conventions — 2026-09-06

Implemented only the explicit Phase 4 scope: 22 core SQLAlchemy entities plus IdempotencyRecord, frozen Alembic revision 0001, tenant-safe relationships/indexes, immutable-history and UTC timestamp triggers, internal scoped repositories, safe error/schema conventions, signed cursor pagination, version preconditions and transactional idempotency. Added synthetic factories and disposable-database/two-organization tests. Authentication, target CRUD, scan/report execution, webhook reception and notifications remain deferred.

Changed backend models/repositories/services/conventions, migration environment/revision, tests, schema generator and generated OpenAPI/JSON/database catalogs. Updated README, AGENTS, Makefile schema gates, .env.example comments, build plan, decisions, API/data/persistence architecture and test documentation. Dependencies/lockfiles and frontend code are unchanged. See ADR-021 and PERSISTENCE for deliberate global identity exceptions, deletion behavior, immutable policy versions and future authorization/RLS requirements.

Verification results and exact commands are recorded in TEST_REPORT. **PASS:** 29 backend tests in the final rebuilt image (14 unit/security, 15 real-service integration), 20 frontend tests and 56 Chromium browser tests; formatting/lint/strict types, generated-schema drift, production web/API builds and Compose isolation checks passed. Manual review covered generated schema/constraints, route availability and absence of secret-bearing response fields; it is not counted as runtime or human accessibility testing. Next prerequisite: authentication/authorization under a separately authorized prompt. Stop at Phase 4.

## Phase 4 strict review — 2026-09-07

**CONDITIONAL PASS after fixing confirmed blockers.** Safe to begin the separately authorized next phase. Review of commit `7b71f47`, the explicit Phase 4 requirements, migration/schema, tests and report reproduced nine failing regression cases across four defects: caught callback exceptions retained successful idempotency receipts/partial writes; cached expired receipts could execute work again after another transaction renewed them; passing evaluation snapshots could contradict failed/cancelled/timed-out/partial/degraded scans; and If-Match accepted integers outside the database version range. Also corrected the omitted readiness 503 OpenAPI response and its ready/unavailable examples.

Commands now own a rollback savepoint and refresh locked receipt state/time. New migration `0002` checks passing snapshots against the tenant-bound persisted scan under a row lock; applied revision `0001` is unchanged. Latest-revision downgrade preserves the foundation and a data marker; base downgrade/re-upgrade and metadata parity remain tested. No policy engine, scan runner, authorization service or new domain endpoint was added. Generated API/schema docs, README and persistence decisions were updated.

Verification: 50 backend tests (15 unit/security, 35 integration), 20 frontend tests and 56 Chromium E2E tests passed; lint/format/strict types, schema-drift and builds passed. See TEST_REPORT for exact commands, intermediate failures, final run details and cleanup. Manual inspection of the new Swagger documentation at 390/768/1280/1440px found no page overflow; expanded disclosures and keyboard navigation worked. No marketing UI changed.

Exact non-blocking limitation: stock development/test Swagger UI has low-contrast labels (GET badge 2.31:1, OpenAPI link 3.30:1, Expand all 1.92:1) and controls below the project's 44px target preference; narrow response columns are cramped at 390px. It is not accessibility-certified and remains disabled in production. This does not block the database/authentication prerequisite work; public exposure or an accessibility-compliance claim for these docs requires remediation. Existing third-party deprecation warnings and the intentionally deferred authentication/RLS/runtime execution boundaries remain documented, not counted as completed capabilities. Stop after this review.

## Phase 5 final handoff — 2026-09-07

**PASS for the explicitly requested phase.** Implemented registration/verification-ready identity, short-lived opaque access credentials, hashed rotating refresh families, replay rejection, sign-out/all-session revocation, single-use password recovery, Redis throttling, CSRF and `/auth/me`. Organization creation/list/read/rename/deactivation, invitation acceptance, member roles/deactivation and owner transfer enforce current server-side membership. Resource summaries enforce tenant/project assignments. Authentication and membership events retain sanitized audit provenance.

The frontend includes identity pages, protected refresh bootstrap, organization switching, a compact/collapsible/mobile sidebar, Configure/Scan/Review cards and backend-derived checklist progress. Organization/team/session controls are functional. Public workspace CTAs open registration. SMTP configuration, same-origin proxies and a disposable real-backend E2E runner are documented and included in CI.

Verification: 16 backend unit/security tests, 50 distinct integration tests (49-case full run plus the final 15-case authentication rerun covering the added onboarding case), 20 frontend unit tests, and 60 distinct Chromium tests (56 public/design-system tests plus 4 separately enabled auth journeys) passed. Formatting, lint, strict types, schema drift, production web/API builds and Compose isolation checks passed. The API package was rebuilt after the final onboarding filter. See TEST_REPORT for exact commands, intermediate failures and cleanup. Desktop/mobile screenshot review and onboarding axe verification passed; no human assistive-technology or cross-browser certification is claimed.

Limits: SMTP must be configured to receive links; delivery retries are not implemented. The screenshot reference was absent, so the written shell requirements govern. Project/target creation, scans, CI setup, policy evaluation and report generation remain deferred; onboarding does not fabricate completion. All temporary test containers and volumes were removed. No deployment or next phase was started. Next unblocked architectural work is project/target workflows under a separate explicit prompt.

## Phase 6 final handoff — 2026-09-07

Implemented project CRUD/settings/ownership/member assignments and archive/restore; scoped project scan/finding/target overview; four URL/OpenAPI target types and the four-step setup wizard; per-hop DNS/address validation with pinned connections, metadata/private/transition-address protection and bounded OpenAPI sanitization; local encrypted API-key/bearer/basic references with masked responses; administrator-controlled internal-test policy exceptions; baseline/API-passive/authorized-active presets and immutable custom-policy revisions. Migration 0004 preserves earlier schema history and adds tenant-safe owner/policy references. No ZAP execution, AI analysis, gate evaluation or later phase was started.

Files, rationale, exact commands, intermediate corrections and operational limits are recorded in [PHASE6_TEST_REPORT](PHASE6_TEST_REPORT.md). Final results: Prettier/ESLint/Ruff, strict TypeScript/mypy, generated schemas, 21 frontend tests, 142 backend tests (83 unit/security + 59 integration), production Vite/API artifacts, 5 real-backend auth/setup Playwright tests and 56 existing browser regressions passed. The general browser command skips the 5 backend-dependent tests, which passed in their separate real-backend run; skips are not counted as passes. Fresh/repeated migrations, downgrade/re-upgrade, retained data and metadata drift passed against PostgreSQL. Dev/prod Compose assertions and local key-helper checks passed. Two existing upstream Starlette/AnyIO deprecation warnings remain.

Viewed the desktop target and 390px project screenshots; desktop/mobile axe checks passed and layouts showed no clipping. No direct screen-reader session, non-Chromium verification, remote CI or deployment is claimed. Local credentials require AEGIS_LOCAL_SECRET_KEY and are refused in production; AWS/OAuth adapters remain future interfaces. Lists are bounded to 200 records; project finding counts and recent scan queries cover all targets. Future execution must re-enforce current ownership, DNS/scope/egress and a one-use active confirmation. The disposable browser and integration stacks were removed.

Git commit blocked: `git add` failed with exit 128 because `.git/index.lock` could not be created on the read-only protected Git metadata. No commit was created and no Git permissions or protected metadata were modified. Stop at Phase 6; the next phase is unblocked only for work explicitly requested next.

## Phase 6 strict review — 2026-09-08

**CONDITIONAL PASS — safe to begin the next explicitly authorized phase.** Fixed confirmed blockers in OpenAPI named-field sanitization/original-document validation/reference preflight, archived-project credential revocation and target deactivation, stale target display after failed fetches, fragmented request buffering, legacy-policy responses/preset initialization, and configuration primary-link hover contrast. Added focused security/failure-path and UI regressions. No ZAP execution or next-phase work started.

Verification: formatting/lint, strict TypeScript/mypy, generated-schema drift and web/API builds passed; **22 frontend tests and 161 backend tests (98 unit/security, 63 integration)** passed. Real-backend Playwright: **5 passed**, including **52 axe/overflow checks across 13 states at 390/768/1280/1440px**. Screenshots/contact sheets were visually inspected at every requested width; no further layout blockers found. General browser regression: **55 passed, 1 component-lab page-load timeout, 5 backend-dependent skips**; that unchanged case then passed **3/3 isolated repetitions**. The skipped cases passed in the real-backend run. The full regression run is not claimed as entirely green. Compose assertions and whitespace checks passed; disposable test services were removed.

Exact non-blocking limitations: the isolated component-lab timeout did not reproduce and its cause remains unconfirmed; configuration lists cap results at 200 without pagination; browser verification is Chromium/axe/visual inspection, without human screen-reader or other-engine certification; protected read-only Git metadata prevents creating a commit. Production managed secrets/OAuth and executor-time authorization/egress remain explicitly deferred phase boundaries. See [TEST_REPORT](TEST_REPORT.md#phase-6-strict-review--2026-09-08) for exact commands, failures, fixes and final results. Stop after this review.

## Phase 7 final handoff — 2026-09-08

Implemented the explicitly requested mock-first scan orchestration and live progress scope. Scan creation returns 202 with transactional idempotency, tenant/project authorization, current target/policy/reference validation, quotas and one-use active grants. API-side coordinators persist stage dispatch intent, allocate append-only sequence events and apply fenced results; broker-only Celery workers enforce duplicate/same-scan admission. Cancellation, deadlines, bounded safe-stage retries and SSE replay/reconnect are functional. The frontend includes scan history, the review wizard and a responsive sanitized terminal timeline.

Verification and exact commands are in [PHASE7_TEST_REPORT](PHASE7_TEST_REPORT.md): 176-case full backend pass plus the final 16-case scan rerun including an actual process-kill test (**177 distinct backend tests**); **24 frontend tests**; **6 distinct real-backend Playwright journeys**, including the real Celery pipeline, offline/reconnect, cancellation and desktop/mobile axe checks. Formatting, strict types, schema drift, Compose isolation and production builds passed; intermediate failures and permitted retries are documented. Final general browser regression and cleanup results are recorded in the report.

Viewed the 390px and 1280px live-scan screenshots; no clipping found. Mock completion remains partial/mock/report-failed with an effective fail gate and no real security evidence/evaluation/report IDs. Real ZAP, runner egress/termination, Gemini, production secret adapters and security processing are deferred. PostgreSQL/API outages delay reconciliation; durable deadlines apply on recovery. Lists cap at 200 and browser certification is Chromium/axe/visual only. No deployment or next phase started.

## Phase 8 handoff — 2026-09-09

Implemented isolated worker-only ZAP execution with a digest-pinned 2.17.0 image, explicit allowlist, fresh worker-side DNS validation, scoped HTTP/TLS gateway, resource/concurrency/time limits, private management API, revocable leases and cleanup/reaper paths. The mock adapter remains available for tests/demo. Real collection stores encrypted immutable raw artifacts and sanitized progress; completion remains partial with a failing unavailable gate. No downstream findings, AI, policy or reports are fabricated.

Verification: **232 backend tests passed** with seven opt-in live skips, **47 focused scanner tests passed** after the final DNS fix, **25 frontend tests passed**, and **all seven distinct live ZAP scenarios passed across a five-pass/two-failure run and the corrected two-case rerun**. The real-backend mock scan browser journey passed, including desktop/mobile axe checks. Lint, strict types, schema drift and the final scanner image build passed. Exact commands, intermediate failures, final checks and limitations are in [PHASE8_TEST_REPORT](PHASE8_TEST_REPORT.md); setup and responsible-use requirements are in [SCANNER](SCANNER.md).

Operational limits include local encrypted object storage, operator-managed retention, no production managed-secret adapter, and no claimed live AJAX/full HTTPS ZAP or browser-to-ZAP journey. Internet active scans remain refused. No deployment or next phase was started; further work requires a separate explicit prompt.

Final web/API builds and Compose isolation assertions passed. Disposable test services were removed. Commit blocked: `git add` returned exit 128 because protected `.git/index.lock` is read-only; no Git metadata permissions were changed. Stop at Phase 8.

## Phase 8 strict review — 2026-09-09

**CONDITIONAL PASS — safe to begin the next explicitly authorized phase.** Fixed confirmed scope-normalization, deadline/lease, gateway-statistics, artifact-permission, credential-redaction and crawl/rule-policy blockers. AJAX now fails and cleans up if it stops with no observations. Bounded Firefox profile/WebDriver storage, writable temporary cache and a 512-process ZAP ceiling enable the isolated browser while preserving the read-only root, CPU/memory/network limits and private management API.

Verification: **248 backend tests passed, 8 opt-in skips**; final focused scanner suite **63 passed**; **25 frontend tests passed** on the unchanged one-worker rerun. All **eight distinct live ZAP scenarios passed across runs**, including the final AJAX and network/lost-lease pair (**2 passed in 127.80 seconds**). Real-backend mock browser journey: **1 passed**, with **36 axe/overflow checks across nine states at 390/768/1280/1440px**, plus visual inspection at all four widths. Formatting/lint, strict types, schema drift, web/API builds, final scanner image build and Compose assertions passed. Exact chronology, commands and intermediate failures are in [TEST_REPORT](TEST_REPORT.md#phase-8-strict-review--2026-09-09).

Non-blocking limitations: no production managed-secret adapter; local encrypted object storage requires operator key/retention management and has no S3/download lifecycle; production requires a dedicated/rootless execution daemon. Full browser-to-ZAP and full HTTPS ZAP journeys remain unverified; live AJAX is now verified, superseding the original handoff limitation. Browser certification is Chromium/axe/visual only. The default-parallel frontend timing failure has an unconfirmed cause; two upstream backend deprecation warnings remain. Protected read-only Git metadata prevents a commit.

Review services were stopped after automatic approval review rejected volume/orphan deletion; containers and volumes were retained. No Docker containers were running and preview/backend ports 5173/5174/4173/8000 had no listeners at handoff. Application data was preserved. Completion remains partial with a failing unavailable gate; no downstream results are fabricated. No deployment or next phase started. Stop after this review.

## Phase 8 Git handoff clarification — 2026-09-09

The earlier commit blocker was the execution sandbox’s read-only rule for `.git`, not incorrect Unix ownership or a stale lock. Explicitly authorized escalated Git staging succeeded without changing filesystem permissions or repository configuration. The commit records the complete verified Phase 6–8 working state because HEAD previously stopped at Phase 5; see [commit inventory](PHASE8_COMMIT_MANIFEST.md) for its exact file scope. Earlier statements that a commit remains blocked are superseded by this handoff once the commit is verified. No Phase 9 work is included.

Secret verification is limited to real local worker decryption with a fake scanner runtime, separate configuration/redaction tests, and unauthenticated live scans. Authenticated real-ZAP delivery and a full saved-reference-to-target journey are not claimed. Cloud secret adapters and cloud artifact lifecycle are unimplemented. See [scanner verification boundary](SCANNER.md) for details.

## Phase 9 implementation — 2026-09-10

Added `normalization.py`, `finding_service.py`, `findings.py`, migration `0007`, the findings workspace and golden/API/browser tests. Updated worker artifact receipts and collection handoff, database models/enums, navigation, generated API/schema documentation, README, decisions, test matrix and environment comments. Fingerprinting and normalizer versions are explicit; raw records remain immutable; every alert has a separate occurrence with source pointers. Review actions use project/tenant authorization, CSRF, optimistic versions and append-only audit/history. Partial/failed scans cannot resolve findings.

Verification, exact commands, resolved failures and limitations are recorded in [PHASE9_TEST_REPORT](PHASE9_TEST_REPORT.md). The fingerprint and compatibility decisions are documented in [FINDING_NORMALIZATION](FINDING_NORMALIZATION.md). No later-phase implementation or deployment is included.

Phase 9 verification: 275 full backend tests passed (8 live-ZAP opt-in skips), 1 additional real handoff integration passed, 21 final normalizer unit tests passed, 25 frontend tests passed, and the final Chromium findings/keyboard/accessibility journey passed. Lint, strict types, schemas and production builds passed. Phase 10 is the next phase, subject to its separate explicit prompt.

Git handoff: staging failed with exit 128 because `.git/index.lock` cannot be created on the read-only filesystem. No commit or push was made; protected metadata remains unchanged. The verified Phase 9 implementation remains in the working tree.

## Phase 10 handoff — 2026-09-10

Implemented on-demand Gemini/mock advisory guidance under [AI_GUIDANCE](AI_GUIDANCE.md), with migration 0008, retained immutable analyses/feedback, strict schema/citation/URL validation, privacy controls and bounded degraded failure handling. AI is disabled by default, never changes scanner/policy values and has no tools. The optional local adapter is not bundled.

Verification: full backend suite 314 passed/8 opt-in live ZAP skipped; final focused deadline/HTTP security suite 46 passed; frontend 28 passed; full browser suite 57 passed/6 live-service scenarios skipped; formatting, lint, strict types, generated schemas, migration roundtrip and both builds passed. [Exact commands, files, manual checks and limitations](PHASE10_TEST_REPORT.md). No live Gemini call was made. Disposable test services were removed. Git commit blocked by read-only `.git/index.lock`; no metadata workaround, push or deployment. Phase 10 is the stopping point; the next phase needs an explicit prompt.

## Phase 10 strict review — 2026-09-10

**CONDITIONAL PASS: safe to begin the next explicitly requested phase.** Fixed the pre-truncation redaction leak and loss of ordinary guidance; whitespace/duplicate/overflow acceptance; ignored Gemini completion status; untyped AI HTTP response contracts; lost citation keyboard focus and stale feedback success notices. New output validation version is `guidance-v2`; prompt stays `guidance-v1`, and prior immutable records remain retained. No next-phase feature was added.

Actual results: full backend unit/integration/security/migration suite **340 passed, 8 opt-in live ZAP skipped**; final AI unit/real-SDK transport suite **58 passed**; frontend **29 passed**; Chromium **57 passed, 6 opt-in live-service workflows skipped**. Lint, formatting, strict types, generated schemas, migration checks and Vite/API builds passed. Inspected guidance at **390, 768, 1280 and 1440px**, with no horizontal overflow or axe violations and verified citation focus restoration. See [TEST_REPORT](TEST_REPORT.md) for defect evidence and exact commands.

Non-blocking limitations: no live Gemini/quality validation; opt-in live ZAP and auth/configuration/scan browser runs not enabled; input remains classification-only and generation on-demand, without the optional local adapter or durable AI queue. Provider calls remain off by default. Commit is blocked by read-only `.git/index.lock`; source changes remain uncommitted. Disposable review services were cleaned up. No push or deployment occurred. Stop after this review.

### Live Gemini verification follow-up

Checked the process environment, project `.env` configuration and the project's exited API container without revealing values: no nonempty `AEGIS_GEMINI_API_KEY`, `GEMINI_API_KEY` or `GOOGLE_API_KEY` is configured. Earlier review tests intentionally simulated the provider and had not established key availability. No live request was made; the requested real Phase 8 finding-to-Gemini verification remains blocked on local credential configuration. See [TEST_REPORT](TEST_REPORT.md).

### Authorized Git handoff through Phase 10

The user authorized the Phase 8 escalation procedure for staging and committing, with no ownership or permission changes. The commit includes the previously uncommitted Phase 9 foundation and Phase 10 implementation/review work on top of `ac06859`. See [exact commit inventory](PHASE10_COMMIT_MANIFEST.md). Earlier read-only failures remain historical records. Live Gemini verification remains unperformed because no key is configured. No push or deployment is included.

### Live Gemini attempt after credential configuration — 2026-09-10

The earlier no-key limitation is superseded: a configured key is now in ignored `.env`, with `gemini-2.5-flash`. The real end-to-end check **ran but did not succeed**. A fresh isolated Phase 8 passive ZAP scan supplied one actual persisted finding; one authenticated enrichment request exhausted three provider attempts without model text, retaining a degraded version and preserving scanner values. A single additional diagnostic invocation for the same finding reached Gemini and returned HTTP 400 (not 429); the exact rejection reason is unavailable. Four provider invocations total, one finding, no batch.

Input privacy checks passed, but live structured-output validation, evidence citations and output redaction remain **unverified**. Do not mark the requested live-success criterion complete. Separate 429 retry/backoff, Retry-After/RetryInfo, daily quota and bounded deferred/exhausted handling are now implemented; **72 AI unit/SDK/database tests passed**, with Ruff/format/mypy passing. See [actual follow-up results](TEST_REPORT.md#phase-10-live-gemini-follow-up--2026-09-10). No next phase was started.

### Gemini live verification completed — 2026-09-10

**PASS for the requested live Gemini criterion.** The exact 400 error identified an eight-second deadline below Google's ten-second minimum. SDK timeout is now 15 seconds, application attempt deadline 16 seconds. Real output also exposed a redaction-induced malformed documentation URL; masking now withholds the entire damaged URL without weakening validation.

The final same-input authenticated API replay completed in **one real `gemini-2.5-flash` attempt**. Strict structured-output validation, evidence citations, input/output privacy checks, hypothesis labeling, persistence and unchanged scanner values all passed. The replay used the original finding/evidence IDs and identical normalized classification from the verified retained real Phase 8 artifact; the original disposable database had already been removed. **73 focused tests**, lint/format/mypy and API builds passed. [Full chronology and verification boundary](TEST_REPORT.md#phase-10-gemini-deadline-correction--2026-09-10), including the intermediate degraded requests, supersede the earlier unknown-error/live-unverified status. No next phase, push or deployment.

## Phase 11 handoff — 2026-09-11

Implemented the explicit deterministic policy phase only. Migration 0009, pure versioned matching, approved expiring exceptions, baseline-aware counts, captured scan policy versions, immutable re-evaluations, structured policy UI and admin/developer authorization are verified. AI output never affects gates. See [POLICY_ENGINE](POLICY_ENGINE.md) for behavior and [PHASE11_TEST_REPORT](PHASE11_TEST_REPORT.md) for exact commands, files, decisions, manual inspection and limitations.

Verification: 320 backend unit/security tests passed (8 opt-in live ZAP tests skipped); 109 API/database integration tests passed, including migration round trips and schema drift; 31 frontend unit tests passed. Final focused policy tests: 79 passed. Production/lab browsers: 57 passed in the combined run and the one timed-out public-layout test passed in isolation; the final policy evidence/history browser test also passed. Formatting, lint, strict types, generated schema checks and production Vite/API package builds passed. Disposable test containers were removed.

Apply migrations through 0009 and explicitly publish/activate a gate for each project. Existing projects do not acquire a gate automatically. Reporting and later work remain deferred; the next phase requires a new user prompt. Stop after Phase 11.

## Phase 12 implementation — 2026-09-11

Dashboard, scoped single-statement analytics, complete sidebar, separate Team/Settings entry points, safe metadata registries, scan-state URL filter and CSV exports are implemented. Metric definitions and exclusions are in [ANALYTICS](ANALYTICS.md). Actual checks and remaining acceptance coverage are in [PHASE12_TEST_REPORT](PHASE12_TEST_REPORT.md). Reporting/provider/key issuance services remain unimplemented; these navigation entries query retained metadata. Full live multi-role browser certification and every existing-page UX state are not claimed. No next phase is started.

Phase 12 verification: **436 API tests** passed in the full run; **11 focused analytics tests** passed after final aggregation changes; **37 frontend tests** passed; **61 browser regressions** passed; and **all seven distinct live browser scenarios** passed across the first five-pass/two-failure run and the corrected two-pass rerun. Dashboard snapshots at **390/768/1280/1440** passed comparison and visual inspection. Lint, formatting, strict types, generated schema parity, Vite/API packages and API/mock-worker image builds passed. See the linked report for exact commands, intermediate failures and remaining service/coverage boundaries. Stop after Phase 12; Phase 13 requires an explicit prompt.

## Phase 12 strict review — 2026-09-11

**CONDITIONAL PASS** for the implemented dashboard/workspace scope. Fixed organization context missing from workspace/onboarding/policy links, stale registry rows on browser history navigation, review notes resetting the resolution timestamp/MTTR, and the shared Compose E2E runner's missing encryption-key preflight. The runner validates a persistent local key before touching the stack; the missing development key was stored once in ignored `.env` without printing it. All Compose commands use `-p aegisforge` and cleanup preserves volumes.

Actual review verification: baseline **440 API tests passed**, 8 opt-in live ZAP tests deselected; final focused analytics/finding regressions **22 passed**; final frontend unit suite **37 passed**; runner preflight/cleanup **2 tests passed**. The first full browser run had **58 passes, 3 failures, 7 skips**; the corrected dashboard rerun passed **3/3**, including unchanged 390/768/1280/1440 snapshots, axe, overflow, scoped links and history loading. All four dashboard baselines were visually inspected. Live API/worker verification initially passed **6/7**; the corrected configuration rerun passed **1/1**. All seven distinct live scenarios therefore passed across runs. Ruff, formatting, strict Python/TypeScript checks, ESLint, OpenAPI parity, Compose boundaries, Vite production build, API wheel/sdist and API/mock-worker image builds passed. Exact commands, failures and recovery are in [TEST_REPORT](TEST_REPORT.md#phase-12-strict-review--2026-09-11).

Non-blocking boundaries: report/integration/key metadata registries do not implement generation/downloads, provider setup or key issuance/authentication; existing resource selectors cap at 200; older lists do not uniformly show stale age; developer/viewer browser journeys use HTTP fixtures with separate real-database authorization tests; production-scale throughput, cross-browser behavior and new live ZAP/Gemini runs remain unverified. This is not an unconditional complete-product certification.

Final Docker reclaimable storage: **Images 4.824GB (94%)**, **Build Cache 9.125GB**. Cache exceeds 5GB: non-blocking housekeeping flag; suggest `docker builder prune` and optionally `docker image prune -a` before the next phase. No pruning was performed. Test containers were removed, four volumes retained. Stop here; the next phase requires an explicit prompt.

## Selector pagination correction — 2026-09-12

The 200-record selector cap was **silent truncation**, not a deliberate pagination boundary, and should not have been classified as non-blocking. It is now replaced by tested 200-record pages with visible Load more/loading/retry controls across dashboard, gate project, new-scan and target-setup selectors and configuration lists, including project-detail targets. Authorization applies on every page; dashboard targets are filtered by project before pagination. Later records remain selectable rather than disappearing. See [pagination contract](ANALYTICS.md#selector-pagination) and [actual verification](TEST_REPORT.md#selector-pagination-correction--2026-09-12). This supersedes only the earlier 200-record limitation; the other Phase 12 boundaries remain.

Verification: **41 frontend unit tests**, **4 dashboard/policy browser journeys** (including record 201 and all four unchanged viewport snapshots), and **2 real configuration/scan journeys** passed. The real API regression run passed 91 tests with one malformed new fixture failure; after correcting the fixture, both selector boundary/HTTP tests passed. Those tests cover 201 records for each selector type, stable tied ordering, project/tenant permissions on later pages and invalid offsets. Type/lint/schema checks and the production frontend build passed. Test resources were cleaned up with volumes retained.

## Phase 13 handoff — 2026-09-13

Implemented asynchronous immutable PDF/JSON reports, local/private S3 storage, expiring signed downloads, encrypted email/Slack/HMAC webhook/GitHub PR destinations, subscribed durable delivery with retries/dead-letter/manual retry, one-time organization API keys and scoped typed public API access. Workspace forms, migration 0010, generated schemas, dependency lock, local setup and configuration/docs are updated. [Operational contract](REPORTING_ACCESS.md) and [exact verification](PHASE13_TEST_REPORT.md) supersede earlier statements that report/key/provider services are deferred.

Verification: full container regression **467 passed** before the final four security cases; final focused suite **26 passed**. Final configured quality/build gate passed with **344 backend unit tests**, **43 frontend tests**, two runner checks, lint, strict types, schemas and both builds. Browser reporter: **62 passed, 7 opt-in skips**, with parent SIGTERM disclosed; final changed workflow rerun exited successfully. Final mobile/desktop screenshots and PDF pages were inspected. Non-root report-volume storage and fresh setup key preservation passed.

No live third-party message, cloud object, ZAP or Gemini call was made. External provider credentials, S3 bucket lifecycle and workload identity are deployment prerequisites; at-least-once delivery and crash-orphan retention boundaries are documented. The shared test stack is cleaned up without deleting volumes. No later phase is started; Phase 14 requires a new prompt.

Phase 13 Git handoff is blocked: ordinary staging failed on read-only `.git/index.lock`, and automatic approval review rejected escalation under the AGENTS.md protected-metadata rule. Verified changes remain unstaged in the working tree; no commit/push or metadata workaround occurred. See [Git blocker](PHASE13_TEST_REPORT.md#git-handoff-blocker).

## Phase 13 strict review — 2026-09-16

**CONDITIONAL PASS** after repairing report metadata immutability, latest-report/expiry status, API-key revocation revalidation, one-time secret retention and notification loading/response handling. Review changes stay within Phase 13. See [actual review results](TEST_REPORT.md#phase-13-strict-review--2026-09-16).

Final sources passed **348 backend unit tests + 130 PostgreSQL integration tests**, **44 frontend unit tests**, lint, strict types, schema parity, Compose isolation, Vite/API package builds and API/mock-worker image builds. All **62 non-live browser scenarios** passed across the interrupted full run and a clean 17-test recovery batch; all **7 live identity/configuration/mock-scan journeys** passed in one clean run. Reports, API Keys and Integrations were visually inspected at **390/768/1280/1440px**, with axe and overflow assertions at every size. Initial lint/test-fixture failures, a public-page timeout, SIGTERM and orphan-server cleanup are disclosed in the report.

Exact non-blocking limitations: third-party delivery/S3 boundaries use test doubles rather than live provider accounts; browser certification is Chromium and the full non-live suite required split-run recovery; production throughput is unmeasured. Git remains unstaged/uncommitted because protected metadata is read-only and the previous escalation was rejected. No Git workaround was attempted.

Final Docker RECLAIMABLE: **Images 5.469GB (95%)**, **Build Cache 1.732GB**. Images exceed 5GB: suggest `docker image prune -a` before the next phase; `docker builder prune` is optional for cache housekeeping. Neither was run. Test containers/networks were removed with all five volumes retained. Phase 14 is the next unblocked phase and requires an explicit user prompt; stop after this review.

## Phase 13 live security follow-up — 2026-09-18

The earlier seven live journeys did **not** cover webhook HMAC delivery, notification SSRF rejection or API-key issuance/authentication. All three are now separately **PASS** through the running API and real local network transport: independently verified HTTPS HMAC delivery with a bad-signature 401 control; seven malicious destination POSTs rejected with 422 and no persistence; and browser one-time key display followed by cookie-free key authentication, database hash verification, stored-hash mutation/restoration, scope denial and revocation. See [exact evidence and failed harness attempts](TEST_REPORT.md#phase-13-live-security-follow-up--2026-09-18).

The final harness exited 0 and cleaned up its disposable database, containers, network and temporary secrets while retaining existing volumes. This closes the three specified live local E2E gaps. Public-internet/provider/S3 certification and the protected Git commit restriction remain unchanged limitations. No production validation/transport was replaced or relaxed; no next phase began.

## GitHub simulation boundary — 2026-09-18

No live GitHub repository is available in this environment, and a live GitHub repository test or Actions workflow run is outside this environment. GitHub-dependent tests must use local simulated payloads with correctly computed GitHub HMAC-SHA256 signatures rather than being skipped for lack of a repository.

**Verified against simulated GitHub payloads, not a live GitHub repository:** eight tests passed for local `pull_request` and `workflow_run` deliveries, GitHub's published signature test vector, and rejection of tampered bodies, incorrect secrets, missing signatures, SHA-1 signatures and the incompatible AegisForge timestamp-prefixed signature scheme. The fixture uses `X-Hub-Signature-256: sha256=<hex HMAC-SHA256(secret, raw body)>`, UTF-8 bytes and constant-time comparison, following [GitHub's validation documentation](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries).

These are test-only payload/receiver simulations. A signed `workflow_run` event does not demonstrate that an Actions workflow actually ran. Phase 13 implements an outbound GitHub PR-comment adapter; it does not implement an incoming GitHub webhook endpoint or an Actions runner. The fixture tests do not claim production webhook ingestion, repository permissions or GitHub-hosted execution. No later-phase endpoint or workflow was added.

## Phase 14 handoff — 2026-09-22

Implemented only the requested DevSecOps CI/CD integration. Migration 0011 retains tenant-safe GitHub mappings and delivery receipts; webhook enqueue and replay use the existing organization transaction boundary. Passive automation reuses current authorization and frozen deterministic policies; active scans retain the existing one-use confirmation path. API keys and webhook secrets are displayed only at issuance. Redacted outputs and comments contain fixed text, counts and internal links.

Validation, exact commands, corrected intermediate failures, manual review and limitations are recorded in [PHASE14_TEST_REPORT](PHASE14_TEST_REPORT.md). Setup, push/PR examples, optional comment permissions, lifecycle and replay/cancellation bounds are in [GITHUB_ACTIONS](GITHUB_ACTIONS.md). README, decisions, environment example, build plan, test matrix and generated schemas are current. PostgreSQL and Redis started for tests were stopped without deleting volumes. No Phase 15 work was started.

## Phase 17 implementation checkpoint — 2026-12-20

**IN PROGRESS — acceptance pending.** The user authorized Phase 17 and explicitly deferred tests. Implemented private HTTP/provider/job metrics, operational aggregate sampling, Prometheus alert rules and a provisioned Grafana dashboard; server-owned request/scan/job correlation; broker-only worker heartbeats and bounded worker counters; provider circuit breakers; graceful coordinator draining; scanner-safe Celery visibility timeout; bounded integrity-verified report streaming/capture; batched AI feedback lookup and lazy workspace panels. See [operational contract](PHASE17_OBSERVABILITY.md).

Only actual static/build results are recorded in [TEST_REPORT](TEST_REPORT.md#phase-17-implementation-checkpoint--2026-12-20). Newly authored regression cases and extended owner/developer/viewer lazy-loading journeys have **not run**. Full unit/integration/E2E/security/scanner suites, restart/recovery and SIGTERM drills, fresh migrations, Docker image builds/scans, responsive/accessibility inspection, dashboard/rule runtime validation, database profiling and Core Web Vitals remain outstanding. No required check is silently passed.

Phase 16 abuse-control acceptance/documentation remains unfinished; its earlier container-image release gate is still open. This phase does not claim to fix those image findings. Local volumes are preserved; no deployment, external message, target scan or Phase 18 work was performed.
