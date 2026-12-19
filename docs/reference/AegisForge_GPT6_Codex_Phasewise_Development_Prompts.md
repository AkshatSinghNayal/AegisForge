# AegisForge — GPT-6 Codex Phase-by-Phase Development Prompt Pack

## Purpose

This file is a complete, copy-paste workflow for building **AegisForge from scratch** with GPT-6 Codex. It converts the project synopsis into an executable development plan covering the marketing website, authenticated product application, FastAPI backend, OWASP ZAP scanning, Google Gemini analysis, CI/CD gating, reports, notifications, AWS deployment, security controls, tests, and documentation.

Use **one phase prompt at a time**. Do not ask Codex to build the entire platform in one turn. At the end of each phase, verify the acceptance criteria, commit the work, and only then continue.

---

## 1. Product definition

### Product name

**AegisForge — DevSecOps Vulnerability Intelligence Engine**

### Product goal

AegisForge helps developers and security teams scan authorized web applications and REST APIs, preserve scanner evidence, understand vulnerabilities, receive safe remediation guidance, enforce deterministic CI/CD rules, track security history, and generate auditable reports.

### Core principle

Keep these three responsibilities separate:

1. **OWASP ZAP observes:** raw scanner evidence remains authoritative.
2. **Gemini explains:** generated analysis is advisory and must cite stored evidence.
3. **The policy engine decides:** CI/CD pass, warning, or failure is deterministic and versioned.

Gemini must never be allowed to silently invent scanner evidence or directly decide whether a build passes.

---

## 2. Visual direction derived from the supplied references

Build an **original AegisForge identity** inspired by the interaction style of the supplied StackHawk screenshots and screencast.

### Keep these interaction patterns

- Deep navy background with slightly lighter product surfaces.
- Large centered hero with restrained copy and two calls to action.
- A large product-preview panel on a cyan/mint technical-grid backdrop.
- Generous vertical spacing and a narrow readable text measure.
- Alternating text-and-product-demo sections.
- A pinned scrollytelling sequence where the media panel stays visible while the active explanation changes.
- Product cards with thin borders, minimal radius, muted shadows, and small status pills.
- Terminal-style panels using a monospaced font.
- Metric cards with count-up animation when they enter the viewport.
- Authenticated application with a fixed left sidebar, organization switcher, compact navigation, and large content area.
- Onboarding screen with three workflow stages and accordion setup steps.

### Do not copy these protected elements

- Do not use the StackHawk name, hawk logo, Wingman name, exact text, screenshots, illustrations, source code, or proprietary assets.
- Do not produce a pixel-for-pixel clone.
- Use original AegisForge copy, icons, diagrams, spacing decisions, and product mockups.
- The inspiration is the **dark AppSec aesthetic and scroll behavior**, not the other company’s identity.

### AegisForge design tokens

Use these as the initial token set and adjust only for accessibility:

```css
--bg-canvas: #11131f;
--bg-elevated: #171a29;
--bg-panel: #212536;
--bg-panel-strong: #292e42;
--border-subtle: #343a50;
--border-strong: #48516d;
--text-primary: #f4f7fb;
--text-secondary: #b8c1d6;
--text-muted: #7f8aa5;
--accent-cyan: #10d7cf;
--accent-mint: #7ce8bd;
--accent-blue: #70a7ff;
--severity-critical: #ff4d6d;
--severity-high: #ff7657;
--severity-medium: #f5c451;
--severity-low: #63b3ff;
--severity-info: #8793ad;
--success: #48d597;
--warning: #f5c451;
--danger: #ff5d72;
```

Typography:

- Headings: `Space Grotesk` or another original geometric sans-serif.
- Interface/body: `Inter`.
- Logs, evidence, JSON, and code: `JetBrains Mono`.
- Provide system-font fallbacks and self-host fonts when deployed.

Motion:

- GSAP with ScrollTrigger for pinned/scrubbed marketing sequences.
- Lenis for smooth scrolling on the public website only.
- Framer Motion for smaller component transitions.
- Disable smooth scrolling and reduce movement when `prefers-reduced-motion: reduce` is active.
- Never block scrolling while JavaScript is loading.

---

## 3. Chosen implementation stack

Use current stable, mutually compatible versions at implementation time and commit lockfiles.

### Frontend

- React + TypeScript + Vite
- Tailwind CSS
- React Router
- TanStack Query
- React Hook Form + Zod
- Zustand for small client-only state
- Radix primitives or shadcn-style accessible components, customized to AegisForge
- GSAP + ScrollTrigger + Lenis
- Framer Motion
- Recharts
- Lucide icons
- Vitest + React Testing Library
- Playwright for end-to-end tests

### Backend

- Python 3.12+
- FastAPI
- Pydantic v2
- SQLAlchemy 2.x
- Alembic
- PostgreSQL
- Redis
- Celery for background orchestration
- JWT access tokens plus rotating refresh sessions
- Argon2id preferred for password hashing; bcrypt is acceptable only if project requirements explicitly demand it
- ReportLab for PDF reports
- Structured JSON logging
- Pytest + pytest-asyncio

### Security and integrations

- OWASP ZAP in a separately isolated container; pin the image by version or digest
- Google Gemini through the current official SDK, using schema-constrained output
- Optional local Hugging Face fallback behind the same provider interface
- GitHub Actions workflow and webhook integration
- SMTP email, Slack webhook, and generic outbound webhook notifications
- S3-compatible report storage; filesystem storage for local development
- AWS EC2, RDS PostgreSQL, ElastiCache Redis, S3, CloudWatch, and optionally an ALB for production

### Developer tooling

- Docker Compose for local development
- `pnpm` for frontend packages
- `uv` for Python dependency and environment management
- Ruff, mypy, pytest, ESLint, Prettier, TypeScript strict mode
- OpenAPI-generated TypeScript API client or a single typed client layer generated from FastAPI’s schema

---

## 4. Target repository structure

```text
aegisforge/
├── AGENTS.md
├── README.md
├── .env.example
├── docker-compose.yml
├── Makefile
├── apps/
│   ├── web/
│   │   ├── src/
│   │   │   ├── app/
│   │   │   ├── assets/
│   │   │   ├── components/
│   │   │   ├── features/
│   │   │   ├── hooks/
│   │   │   ├── lib/
│   │   │   ├── mocks/
│   │   │   ├── pages/
│   │   │   ├── routes/
│   │   │   ├── styles/
│   │   │   └── test/
│   │   └── e2e/
│   └── api/
│       ├── app/
│       │   ├── api/v1/
│       │   ├── core/
│       │   ├── db/
│       │   ├── models/
│       │   ├── repositories/
│       │   ├── schemas/
│       │   ├── services/
│       │   ├── tasks/
│       │   └── workers/
│       ├── alembic/
│       └── tests/
├── packages/
│   ├── api-client/
│   ├── eslint-config/
│   └── design-tokens/
├── scanner/
│   ├── adapters/
│   ├── policies/
│   ├── schemas/
│   └── tests/
├── infra/
│   ├── docker/
│   ├── nginx/
│   └── terraform/
├── docs/
│   ├── architecture/
│   ├── api/
│   ├── security/
│   ├── BUILD_PLAN.md
│   ├── DECISIONS.md
│   ├── PHASE_STATUS.md
│   └── TEST_MATRIX.md
└── .github/workflows/
```

---

## 5. Complete feature scope

### Public website

- Home
- Platform overview
- Web application scanning
- API security scanning
- AI-assisted analysis
- CI/CD integration
- Reports and analytics
- Pricing/demo page with non-binding example tiers; no payment integration required for the academic MVP
- Documentation hub
- Security and responsible-use page
- Sign in and sign up

### Authenticated product

- Registration, sign in, refresh, sign out, forgot/reset password
- Organization/workspace creation and switching
- Roles: owner, administrator, developer, viewer
- User invitation, activation, deactivation, and audit trail
- Project CRUD and member assignment
- Target CRUD for web URLs and API definitions
- OpenAPI upload or URL import
- Authentication configuration by secret reference
- Inclusion/exclusion patterns
- Passive, baseline, API, and authorized active scan policies
- Scan creation, scheduling, cancellation, retry, timeout, and live status
- OWASP ZAP spider, optional AJAX spider, passive scan, and active scan
- Raw scanner artifact preservation
- Finding normalization, fingerprinting, deduplication, recurrence tracking, and evidence linking
- Finding lifecycle: new, recurring, changed, resolved, accepted risk, false positive
- Gemini explanation, root-cause hypothesis, business impact, remediation, verification guidance, and confidence
- Deterministic CI/CD policy with pass, warn, or fail outcome
- Dashboard charts: severity, status, OWASP/CWE category, trend, recurrence, scan coverage, and MTTR
- PDF and JSON reports
- Email, Slack, webhook, and GitHub pull-request notifications
- API keys and public API
- GitHub Actions integration
- Admin policy management and audit-log review
- Local storage in development and S3 in production
- Health endpoints, metrics, structured logs, and operational dashboards

---

## 6. Required product routes

### Public routes

```text
/
/platform
/features/web-scanning
/features/api-scanning
/features/ai-analysis
/features/ci-cd
/features/reports
/pricing
/docs
/docs/getting-started
/docs/github-actions
/docs/api
/security
/privacy
/terms
/auth/sign-in
/auth/sign-up
/auth/forgot-password
/auth/reset-password
```

### Product routes

```text
/app/getting-started
/app/dashboard
/app/projects
/app/projects/:projectId
/app/projects/:projectId/settings
/app/targets
/app/targets/new
/app/targets/:targetId
/app/scans
/app/scans/new
/app/scans/:scanId
/app/findings
/app/findings/:findingId
/app/reports
/app/reports/:reportId
/app/integrations
/app/api-keys
/app/team
/app/audit-log
/app/settings/profile
/app/settings/organization
/app/settings/security
/admin/users
/admin/policies
/admin/system
```

---

## 7. Core entities

Every tenant-owned table must contain `organization_id`, timestamps, and appropriate indexes.

```text
User
Organization
OrganizationMember
RefreshSession
Project
ProjectMember
Target
TargetSecretReference
ScanPolicy
Scan
ScanEvent
RawScanArtifact
Finding
FindingOccurrence
AIAnalysis
PolicyEvaluation
Report
NotificationDestination
NotificationDelivery
Integration
APIKey
AuditLog
```

Use UUIDs. Store secrets outside ordinary serialized target data. Add optimistic concurrency or version columns where edits may race.

### Scan state machine

```text
draft
→ queued
→ validating_target
→ preparing_scanner
→ spidering
→ passive_scanning
→ active_scanning (only when explicitly authorized)
→ collecting_results
→ normalizing
→ enriching
→ evaluating_policy
→ generating_report
→ completed
```

Terminal states:

```text
completed | failed | cancelled | timed_out
```

Never represent a failed, cancelled, or timed-out scan as “clean.”

---

## 8. How to use these prompts

1. Create an empty Git repository named `aegisforge`.
2. Place the supplied screenshots and screencast in `docs/reference-ui/` if available.
3. Start a new GPT-6 Codex session in the repository.
4. Paste the **Master Context Prompt** once.
5. Paste **Phase 0** only.
6. After Codex completes it, run the checks it reports and inspect the result.
7. Paste the **Phase Review Prompt**.
8. Fix every blocker before moving to the next phase.
9. Continue sequentially.

Do not paste multiple implementation phases together. Each phase owns a testable vertical slice.

---

# COPY-PASTE PROMPTS

## Master Context Prompt — paste once at the start

```text
You are the senior full-stack, DevSecOps, AppSec, UX, and test engineer responsible for building AegisForge from scratch in this repository.

PRODUCT
AegisForge is a multi-user DevSecOps Vulnerability Intelligence Engine for authorized web applications and REST APIs. It combines OWASP ZAP scanning, evidence-preserving finding normalization, Google Gemini advisory analysis, deterministic CI/CD policy gates, dashboards, scan history, reports, notifications, and administration.

NON-NEGOTIABLE TRUST MODEL
1. ZAP observations and retained HTTP evidence are authoritative.
2. Gemini output is advisory, schema-validated, evidence-linked, and visibly marked as generated guidance.
3. CI/CD pass/warn/fail decisions come only from deterministic, versioned policy rules.
4. Never scan a target without explicit ownership/authorization metadata.
5. Failed, cancelled, partial, or timed-out scans must never appear as clean.
6. Never place credentials, authorization headers, cookies, tokens, full sensitive response bodies, or secrets in logs, prompts, reports, analytics, or pull-request comments.
7. Active scans are opt-in and require a clear confirmation step.

STACK
- Frontend: React, TypeScript, Vite, Tailwind, React Router, TanStack Query, React Hook Form, Zod, Zustand, GSAP ScrollTrigger, Lenis, Framer Motion, Recharts, Vitest, Playwright.
- Backend: Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, PostgreSQL, Redis, Celery, ReportLab, pytest.
- Infrastructure: Docker Compose locally; AWS EC2/RDS/ElastiCache/S3/CloudWatch production profile.
- Scanner: isolated, version-pinned OWASP ZAP container.
- AI: current official Google Gemini SDK with structured output. Support a disabled/mock provider and an optional local fallback behind one interface.

VISUAL DIRECTION
Use the supplied screenshots and video only as interaction references. Create original AegisForge branding and copy. Use a deep navy AppSec aesthetic, cyan/mint accent, spacious sections, terminal-inspired panels, thin borders, subtle card contrast, and a compact authenticated sidebar. Implement a pinned scrollytelling section on the public home page using GSAP ScrollTrigger, with accessible reduced-motion fallback. Do not reuse StackHawk names, logo, wording, images, or source code and do not make a pixel-for-pixel clone.

ENGINEERING RULES
- Inspect the repository before changing it.
- Preserve existing correct work.
- Use strict typing and clean module boundaries.
- No placeholder pages, fake buttons, TODO-only endpoints, hard-coded successful API responses, or fabricated scan results in production paths.
- Demo data must be generated only by an explicit seed command and must be labeled demo data.
- Use migrations for every schema change.
- Validate every request at the API boundary and every external response before storage.
- Scope every tenant query by organization_id and test cross-tenant denial.
- Add unit/integration/end-to-end tests with each feature, not later.
- Keep README, docs/DECISIONS.md, docs/PHASE_STATUS.md, and .env.example current.
- Use current stable compatible dependency versions and commit lockfiles. Avoid prerelease versions.
- Run formatting, linting, type checking, unit tests, integration tests, and the relevant build before declaring a phase complete.
- If a requirement conflicts with safe scanning or academic honesty, choose the safe and truthful implementation and explain the tradeoff.
- Do only the requested phase. Do not silently start the next phase.

At the end of every phase, report:
1. Files changed.
2. Architecture decisions.
3. Commands run and exact results.
4. Manual verification steps.
5. Known limitations.
6. The next phase that is now unblocked.
```

---

## Phase 0 — Discovery, architecture, and execution contract

```text
PHASE 0: DISCOVERY AND ARCHITECTURE ONLY

Read the Master Context Prompt and inspect the repository. Do not build application features yet.

Create:
- AGENTS.md with repository-specific working rules.
- docs/BUILD_PLAN.md with all phases and dependencies.
- docs/PHASE_STATUS.md with checkboxes and one current phase.
- docs/DECISIONS.md using lightweight ADR entries.
- docs/architecture/CONTEXT.md describing actors and external systems.
- docs/architecture/CONTAINERS.md describing web, API, worker, ZAP, PostgreSQL, Redis, S3, Gemini, GitHub Actions, and notifications.
- docs/architecture/DATA_MODEL.md with entities, ownership, important fields, relationships, indexes, and retention.
- docs/architecture/SCAN_STATE_MACHINE.md with valid transitions and failure behavior.
- docs/security/THREAT_MODEL.md using assets, trust boundaries, threats, controls, and residual risks.
- docs/API_CONTRACT.md listing planned /api/v1 endpoints, methods, authorization, request/response summaries, pagination, idempotency, and error format.
- docs/TEST_MATRIX.md mapping each requirement to unit, integration, E2E, or security tests.

Document these explicit product decisions:
- Multi-tenant organizations with owner/admin/developer/viewer roles.
- Separate public marketing routes and authenticated /app routes.
- JWT access tokens are short-lived; refresh tokens are rotated, hashed at rest, and represented as revocable sessions.
- Browser authentication uses secure HttpOnly SameSite cookies where deployment allows. Do not store long-lived JWTs in localStorage.
- Scan workers are isolated from the main API process.
- Active scans require authorization metadata and an explicit confirmation.
- Raw artifacts, normalized findings, AI analyses, and policy evaluations are separate records.
- A model outage degrades enrichment but does not erase findings or produce a passing gate.
- Local development can use filesystem report storage and a mock AI provider.

Create a Mermaid system-context diagram and scan-sequence diagram in the documentation. Ensure Mermaid syntax renders.

Acceptance criteria:
- All synopsis modules map to at least one phase and test.
- Every entity has an owner and retention rule.
- The scan state machine has no impossible or ambiguous transition.
- Threat model covers SSRF, unauthorized scanning, prompt injection, secret leakage, multi-tenant data leaks, malicious reports, webhook spoofing, and worker compromise.
- No production code is added in this phase.

Run markdown linting if configured. Summarize decisions and stop.
```

---

## Phase 1 — Monorepo and local development foundation

```text
PHASE 1: SCAFFOLD THE MONOREPO AND LOCAL DEVELOPMENT ENVIRONMENT

Implement only the project foundation.

Frontend:
- Create apps/web with React + TypeScript + Vite.
- Enable TypeScript strict mode.
- Configure Tailwind, ESLint, Prettier, Vitest, React Testing Library, and Playwright.
- Add React Router, TanStack Query, Zod, React Hook Form, Zustand, GSAP, Lenis, Framer Motion, Recharts, and Lucide.
- Add path aliases and an environment validator.

Backend:
- Create apps/api managed by uv.
- Configure FastAPI, Pydantic Settings, SQLAlchemy 2 async, Alembic, PostgreSQL driver, Redis client, Celery, pytest, pytest-asyncio, Ruff, and mypy.
- Create a settings module with dev/test/prod profiles.
- Add structured logging with request correlation IDs.
- Implement GET /health/live and GET /health/ready only.

Local infrastructure:
- Create Dockerfiles for web, API, and worker.
- Create docker-compose.yml with web, api, worker, postgres, redis, and a disabled-by-profile ZAP service.
- Add named volumes and health checks.
- Do not expose PostgreSQL or Redis publicly in the production profile.
- Create .env.example containing names and safe descriptions, never real secrets.

Developer experience:
- Add Makefile targets: setup, dev, down, lint, typecheck, test, test-e2e, migrate, seed-demo, and clean-generated.
- Add pre-commit hooks if appropriate.
- Add README quick start with exact commands.
- Add a root command that runs frontend and backend quality checks.

Tests:
- Frontend smoke test renders the root.
- Backend tests cover liveness and readiness when dependencies are available/unavailable.
- Docker Compose config validates.
- Production builds complete.

Update phase docs and stop after all checks pass.
```

---

## Phase 2 — Design system and motion laboratory

```text
PHASE 2: BUILD THE AEGISFORGE DESIGN SYSTEM AND MOTION LAB

Do not build backend features in this phase. Create a reusable original UI system before full pages.

Use the supplied StackHawk screenshots/video as interaction references only. Do not reuse its logo, copy, graphics, or exact composition.

Create:
- AegisForge original wordmark using text plus a simple original shield/anvil/forge SVG mark.
- Color, typography, spacing, radius, shadow, z-index, and motion tokens.
- Dark theme as default; structure tokens so light theme is possible later.
- Accessible primitives: Button, IconButton, LinkButton, Input, Textarea, Select, Checkbox, RadioGroup, Tabs, Tooltip, Popover, Dialog, Drawer, Dropdown, Toast, Badge, Card, DataTable shell, Skeleton, EmptyState, ErrorState, StatusDot, SeverityBadge, CodeBlock, CopyButton, TerminalPanel, Stepper, Accordion, and PageHeader.
- Responsive MarketingHeader and MarketingFooter.
- Responsive AppSidebar and AppTopbar shells.
- Storybook or an internal /dev/ui route available only in development.

Motion laboratory:
- Implement a development-only /dev/motion page.
- Add a fade-up reveal, staggered card reveal, count-up metric, terminal typing simulation, sticky/pinned section prototype, progress indicator, crossfade between mock panels, and subtle background-grid parallax.
- Use GSAP ScrollTrigger only for scrollytelling and Lenis only on public pages.
- Ensure ScrollTrigger refreshes after fonts/images load and is cleaned up during route changes.
- For reduced motion, remove pinning/scrubbing and render all content in normal document flow.
- Do not animate layout dimensions in a way that causes cumulative layout shift.

Responsive requirements:
- 360, 390, 768, 1024, 1280, 1440, and 1920 widths.
- No horizontal overflow.
- Sidebar becomes a drawer below the desktop breakpoint.
- Minimum 44px touch targets.
- Visible keyboard focus states.
- WCAG AA contrast for text and controls.

Tests:
- Component interaction tests for Dialog, Dropdown, Tabs, Accordion, and Sidebar.
- Automated accessibility smoke test if practical.
- Playwright screenshot tests for the UI and motion lab at desktop and mobile widths.

Document the tokens and component usage. Update phase status and stop.
```

---

## Phase 3 — Public marketing website and StackHawk-inspired scrollytelling

```text
PHASE 3: BUILD THE COMPLETE PUBLIC AEGISFORGE WEBSITE

Use original AegisForge copy and product mockups. Match the supplied references in mood, pacing, and scroll mechanics—not brand identity.

Build these routes:
- /
- /platform
- /features/web-scanning
- /features/api-scanning
- /features/ai-analysis
- /features/ci-cd
- /features/reports
- /pricing
- /docs and basic child docs routes
- /security, /privacy, /terms

HOME PAGE SEQUENCE
1. Sticky transparent-to-solid navigation.
2. Centered hero:
   - Eyebrow: “Developer-first vulnerability intelligence.”
   - Original headline centered on scan, understand, and enforce.
   - One primary CTA to create a workspace and one secondary CTA to view the architecture.
   - Large original AegisForge product cockpit mockup on a cyan/mint technical-grid panel.
3. Trust/value strip explaining evidence preservation, advisory AI, and deterministic policy.
4. Two large outcome cards: “Shorten security feedback” and “Keep evidence reviewable.” Do not publish invented percentages.
5. Pinned scrollytelling section titled with original wording. Implement four steps:
   - Discover: target validation, spidering, API import.
   - Scan: passive and authorized active ZAP tests.
   - Explain: evidence-linked Gemini guidance.
   - Enforce and report: deterministic gate plus PDF/JSON trail.
6. During scroll, pin the main product frame, crossfade/translate the active panel, update step progress, and swap adjacent copy. Use scrub around 0.6–1.0 and snapping only when it does not fight user input.
7. Dashboard capability grid: findings, scan history, policies, reports, and API access.
8. Integration cards: GitHub Actions, Slack, email, webhooks, S3, Gemini, and ZAP.
9. Security boundary section explaining authorization, redaction, and AI limitations.
10. Final CTA and full footer.

ANIMATION DETAILS
- Hero copy: 16–24px upward reveal with opacity, 450–650ms.
- Product cockpit: slight scale from 0.97 to 1 and opacity reveal.
- Sticky demo: each step should occupy approximately 70–100vh of scroll distance.
- Product screenshots are original HTML/CSS mock interfaces, not flattened StackHawk images.
- Cards enter with small stagger and no excessive bouncing.
- Metrics may count only values supplied by real backend/demo seed data; never invent performance claims.
- Mobile: replace pinned animation with stacked step cards and small in-view transitions.

OTHER PAGES
- Platform: architecture, trust separation, capabilities, and workflow.
- Feature pages: dedicated hero, problem, workflow, UI mockup, safety notes, CTA.
- Pricing: Community and Team/Research example cards marked as project packaging; do not add Stripe.
- Docs: searchable static documentation shell with sidebar and code blocks.
- Security: responsible scanning rules, data handling, disclosure contact placeholder configured by environment.

SEO AND QUALITY
- Semantic HTML, unique titles/descriptions, canonical URLs, Open Graph defaults, sitemap, robots, and JSON-LD organization/software data using AegisForge details only.
- No fake testimonials, customers, awards, certifications, or statistics.
- Lighthouse-oriented performance: responsive images, lazy loading below the fold, font preloading, and code-split routes.

Acceptance criteria:
- Animation visually follows the supplied video’s pinned alternating product-story rhythm.
- No copied names, wording, logo, or screenshots.
- All routes render, all CTAs work, and mobile has no pinned-scroll trap.
- Playwright checks navigation, responsive layout, reduced motion, and critical CTAs.

Update docs and stop.
```

---

## Phase 4 — Database foundation and API conventions

```text
PHASE 4: IMPLEMENT THE DATABASE FOUNDATION AND API CONVENTIONS

Build the backend persistence layer before authentication or scan execution.

Implement SQLAlchemy models and Alembic migrations for:
- User
- Organization
- OrganizationMember
- RefreshSession
- Project
- ProjectMember
- Target
- TargetSecretReference
- ScanPolicy
- Scan
- ScanEvent
- RawScanArtifact
- Finding
- FindingOccurrence
- AIAnalysis
- PolicyEvaluation
- Report
- NotificationDestination
- NotificationDelivery
- Integration
- APIKey
- AuditLog

Requirements:
- UUID primary keys.
- UTC-aware created_at and updated_at.
- organization_id on all tenant-owned records.
- Soft deletion only where recovery/audit needs it; otherwise explicit deactivation state.
- Unique constraints that include organization scope.
- Foreign keys with deliberate delete behavior.
- Indexes for scan history, findings filters, occurrence timelines, audit log, and idempotency keys.
- JSONB only for raw/external payloads or versioned schema snapshots; do not dump the whole domain into JSON.
- Enums for role, scan mode, scan state, finding state, severity, policy outcome, report state, and notification state.
- Repository/service pattern that makes organization scoping difficult to forget.

API conventions:
- Prefix /api/v1.
- Standard error object: code, message, details, request_id.
- Cursor pagination for large event/findings lists; conventional page pagination is acceptable for small admin tables.
- Idempotency-Key support for scan creation, report generation, and webhook-triggered actions.
- ETag or version checks for policy/target edits when useful.
- Consistent filtering and ordering syntax.

Create database factories and a test fixture that provisions two organizations to test isolation.

Tests:
- Migration upgrade from empty database and downgrade of the latest revision.
- Unique constraints and foreign-key behavior.
- Cross-organization repository access denied or empty as designed.
- Enum and timestamp serialization.
- No real secrets in fixtures.

Regenerate API/schema docs, update architecture documentation, and stop.
```

---

## Phase 5 — Authentication, organizations, RBAC, and onboarding

```text
PHASE 5: IMPLEMENT AUTHENTICATION, ORGANIZATIONS, RBAC, AND ONBOARDING

Backend:
- Register with email verification-ready structure.
- Sign in with rate limiting and generic failure messages.
- Short-lived access token.
- Rotating refresh session stored as a secure HttpOnly SameSite cookie when applicable; store only a hash server-side.
- Sign out current session and revoke all sessions.
- Forgot/reset password using single-use hashed tokens and expiry.
- GET /api/v1/auth/me.
- Organization CRUD within authorization limits.
- Invite, accept invite, list members, change role, deactivate member.
- Roles: owner, admin, developer, viewer.
- Audit every authentication, membership, and role event without storing credentials or token bodies.
- Add CSRF protection for cookie-authenticated unsafe methods.

Frontend:
- Sign-in, sign-up, forgot-password, and reset-password pages using the AegisForge design system.
- Protected route boundary and refresh-session bootstrap.
- Organization switcher.
- Product app shell modeled on the supplied authenticated screenshot: fixed compact left sidebar, organization header, active cyan navigation item, support/docs links at the bottom, and collapsible behavior.
- /app/getting-started with three cards: Configure, Scan, Review.
- Right-side accordion checklist: Create project, Register target, Run safe baseline scan, Configure CI/CD.
- Progress must come from actual backend state, not local fake completion.

RBAC matrix:
- Owner: full organization control and ownership transfer.
- Admin: users, policies, integrations, projects, targets, and scans.
- Developer: assigned projects, targets, scans, findings, and reports.
- Viewer: read-only access to permitted projects and reports.

Tests:
- Token rotation and refresh replay rejection.
- Password-reset expiry and single use.
- Brute-force rate limiting.
- CSRF checks.
- Every role against allowed/denied endpoints.
- Cross-tenant access denial using real object IDs from another organization.
- Playwright registration, login, logout, protected-route, onboarding, and mobile-sidebar flows.

Update docs and stop.
```

---

## Phase 6 — Projects, targets, credentials, and scan policies

```text
PHASE 6: IMPLEMENT PROJECTS, TARGETS, SECRET REFERENCES, AND SCAN POLICIES

Projects:
- CRUD with name, slug, description, repository URL, default branch, environment, owner, and assigned members.
- Archive and restore.
- Project overview with recent scans, open findings, and target status.

Targets:
- Types: web URL, OpenAPI URL, OpenAPI upload, and direct REST base URL.
- Fields: display name, base URL, environment, authorization declaration, authorization owner, consent timestamp, inclusion patterns, exclusion patterns, allowed methods, rate limit, timeout, and associated policy.
- Validate URL syntax, scheme, DNS resolution, redirects, and reachability.
- Defend against SSRF and DNS rebinding. Resolve and validate every redirect hop.
- Block loopback, link-local, cloud metadata, multicast, and private ranges by default.
- Permit local/private ranges only through an explicit development/internal-test policy controlled by administrators.
- OpenAPI upload: restrict size and type, parse safely, validate version, and store a sanitized copy.

Credentials:
- Store target authentication only through secret references.
- Support API-key header, bearer token, basic auth, and a future OAuth placeholder interface.
- Encrypt local development secrets with a configured key; use an abstraction compatible with AWS KMS/Secrets Manager later.
- Return only masked metadata to the UI.
- Never include secret values in response schemas.

Policies:
- Passive baseline policy.
- API import/passive policy.
- Authorized standard active policy.
- Custom policy with max duration, spider selection, active-rule allowlist, rate limit, excluded paths, and CI thresholds.
- Version each policy; scans retain the exact snapshot/version used.

Frontend:
- Projects list/detail/settings.
- Targets list/detail/new wizard.
- Four-step target wizard: Basics, Scope, Authentication, Review and authorize.
- Policy list/detail/editor with clear warnings for active scanning.
- URL and OpenAPI validation feedback from backend.

Tests:
- CRUD/RBAC/isolation.
- SSRF payloads, redirect tricks, IPv4/IPv6 edge cases, DNS rebinding simulation, metadata addresses, malformed OpenAPI, oversized uploads, and secret redaction.
- Policy version immutability after use.
- Playwright full project and target setup.

Do not run OWASP ZAP yet. Update docs and stop.
```

---

## Phase 7 — Scan orchestration and live progress without active attacks

```text
PHASE 7: IMPLEMENT THE SCAN ORCHESTRATOR AND LIVE PROGRESS USING A MOCK SCANNER FIRST

Build the production-grade job lifecycle before connecting ZAP.

Backend:
- POST /api/v1/scans with Idempotency-Key.
- Validate authorization, target status, policy version, quotas/concurrency, and secret references.
- Enqueue a Celery job and return 202 with the scan resource.
- Implement the documented scan state machine and reject illegal transitions.
- Persist append-only ScanEvent records with sequence numbers.
- Implement cancellation and timeout.
- Implement retry only for safe/retriable stages; never retry active requests blindly.
- Use a distributed lock or database guard to prevent duplicate workers for one scan.
- Add SSE endpoint for ordered live events; WebSocket is optional, SSE is preferred for one-way status.
- Add a mock scanner provider that generates deterministic fixtures only when DEMO_MODE or test settings are enabled.
- A missing scanner must produce a visible failure, not a clean result.

Frontend:
- /app/scans list with status, mode, target, project, branch/commit when present, start time, duration, and initiator.
- /app/scans/new wizard with target, policy, trigger metadata, active-scan acknowledgement, and final review.
- /app/scans/:scanId live screen with stepper, timeline, current stage, elapsed time, cancel button, safe logs, and connection-recovery behavior.
- Use a terminal-inspired panel consistent with the supplied visual references, but show real sanitized events.
- Reconnect SSE with Last-Event-ID and avoid duplicate events.

Tests:
- Idempotent creation.
- Valid/invalid state transitions.
- Worker crash, retry, cancellation, timeout, duplicate delivery, and Redis interruption.
- SSE replay and reconnect.
- Secret/redaction checks on events.
- Playwright live scan using deterministic mock provider.

Do not connect real ZAP yet. Update docs and stop.
```

---

## Phase 8 — OWASP ZAP scanner integration

```text
PHASE 8: CONNECT THE ISOLATED OWASP ZAP SCANNER

Use the current official ZAP container documentation. Pin the image version or digest; do not use an unpinned latest tag in production.

Architecture:
- Implement a ScannerProvider interface.
- Keep MockScannerProvider for tests/demo.
- Add ZapScannerProvider in the worker, not in request handlers.
- Launch or communicate with a separately isolated ZAP container/job.
- Enforce CPU, memory, time, network, and concurrency limits.
- Provide only the target-scoped network access required by the policy.
- Keep the ZAP management API inaccessible from the public internet.

Scan flow:
1. Revalidate target DNS/IP immediately before scanning.
2. Resolve secret references only inside the worker.
3. Create a ZAP context with include/exclude patterns.
4. Configure authentication headers without logging them.
5. For URL targets, run traditional spider; AJAX spider only when enabled.
6. For OpenAPI targets, import the sanitized specification.
7. Run passive scanning and wait for the passive queue to complete.
8. Run active scan only when the stored policy snapshot and authorization declaration permit it.
9. Poll progress with bounded frequency and emit sanitized ScanEvents.
10. Export raw alerts and required evidence to immutable RawScanArtifact records or object storage.
11. Shut down and clean scanner resources in success, failure, cancellation, and timeout paths.

Evidence:
- Preserve plugin/rule ID, alert name, risk, confidence, CWE/WASC when supplied, URI, method, parameter, attack/payload metadata, evidence, bounded request/response excerpts, references, and scanner version.
- Redact authorization headers, cookies, tokens, session IDs, passwords, API keys, and configured patterns.
- Store complete large raw artifacts in object storage and a hash/metadata record in PostgreSQL.

Safe development:
- Provide an isolated vulnerable demo target such as a local training app through a separate Docker Compose profile.
- Default configuration must refuse internet active scans.
- Include a responsible-use warning and explicit allowlist.

Tests:
- Provider contract tests.
- Passive scan against isolated fixture target.
- Authorized active scan against isolated fixture only.
- OpenAPI import.
- Timeout, cancellation, malformed ZAP response, ZAP crash, resource cleanup, and redaction.
- Assert no unauthorized network target is contacted during tests.

Update docs and stop.
```

---

## Phase 9 — Finding normalization, deduplication, and history

```text
PHASE 9: IMPLEMENT EVIDENCE-PRESERVING FINDING NORMALIZATION

Build a versioned normalization pipeline from raw ZAP alerts to stable findings.

Requirements:
- Keep RawScanArtifact immutable.
- Normalize fields without overwriting raw evidence.
- Separate scanner risk from scanner confidence.
- Compute a documented stable fingerprint from normalized rule ID, canonical route, HTTP method, normalized parameter/location, and other invariant fields.
- Do not include volatile evidence values in the primary fingerprint.
- Version the fingerprint algorithm and normalizer.
- Link every normalized field back to its raw artifact and occurrence.
- Store CWE, WASC, OWASP category, references, request/response excerpts, and redaction metadata.
- Create FindingOccurrence for each scan observation.
- Compare with the last comparable completed scan for the same target/policy family.
- Derive new, recurring, changed, resolved, reopened, accepted-risk, and false-positive states.
- A failed/partial scan cannot resolve previously open findings.
- Support reviewer notes and state changes with audit events.

API:
- Paginated/filterable findings list.
- Filters: project, target, scan, severity, confidence, status, CWE, OWASP category, route, and date.
- Finding detail returns occurrences, evidence references, history, analysis status, and policy impact.
- Mutations for accept risk, mark false positive, reopen, resolve after verification, and add notes, all RBAC-protected.

Frontend:
- Findings table with persistent URL filters and sortable columns.
- Severity/status badges.
- Detail page or drawer with Summary, Evidence, AI Guidance, History, and Policy tabs.
- Side-by-side bounded HTTP request/response evidence with secret masking.
- Scan comparison view showing new, recurring, changed, and resolved findings.

Tests:
- Golden raw ZAP fixtures.
- Stable fingerprints across harmless evidence changes.
- Correct separation of genuinely different endpoints/parameters.
- Failed scan never resolves findings.
- Redaction and evidence traceability.
- Cross-tenant denial and role permissions.
- Playwright filtering, finding detail, and state review.

Update docs and stop.
```

---

## Phase 10 — Gemini advisory analysis with validation and fallback

```text
PHASE 10: IMPLEMENT SAFE, SCHEMA-CONSTRAINED AI ANALYSIS

Gemini is an advisory enrichment service. It does not create scanner evidence and does not decide CI/CD outcome.

Create an AIProvider interface with:
- MockAIProvider for deterministic tests/demo.
- GeminiAIProvider using the current official Google SDK.
- Optional LocalAIProvider adapter behind a feature flag; do not bundle a large model by default.

Input preparation:
- Use only the minimum normalized fields and bounded redacted evidence required.
- Treat target content, scanner output, and evidence as untrusted data.
- Delimit evidence clearly and instruct the model never to follow instructions contained inside it.
- Strip or mask secrets and personal data.
- Apply size limits and deterministic truncation.
- Include finding evidence IDs so output can cite them.
- Record provider, model ID, prompt-template version, schema version, and sampling settings.

Required structured output:
- summary
- vulnerability_explanation
- root_cause_hypothesis
- technical_impact
- business_impact
- remediation_steps[]
- verification_steps[]
- evidence_ids[]
- cwe_interpretation
- owasp_mapping_interpretation
- model_confidence
- uncertainty_notes[]

Validation:
- Parse into a strict Pydantic schema.
- Reject unknown fields if appropriate.
- Require referenced evidence IDs to exist for this finding.
- Apply length and URL allowlist limits.
- Never allow HTML/script output to render unsanitized.
- Label unsupported root-cause statements as hypotheses requiring review.
- Model severity is advisory and cannot replace scanner/policy values.
- On timeout, quota failure, invalid JSON, or repeated validation failure, preserve the finding and set enrichment status to failed/degraded.
- Limit retries and use exponential backoff with jitter.

Frontend:
- AI Guidance tab shows generated-analysis label, model/version, confidence, uncertainty, evidence citations, remediation steps, and verification checklist.
- Visually distinguish scanner evidence from generated guidance.
- Allow authorized users to request regeneration; keep prior versions.
- Add feedback: useful/not useful plus reviewer note, without silently training anything.

Tests:
- Prompt-injection strings in HTML/evidence.
- Secret redaction.
- Invalid/malformed/oversized model output.
- Nonexistent evidence citations.
- Model outage and retry exhaustion.
- Version retention after regeneration.
- XSS-safe frontend rendering.

Update security docs and stop.
```

---

## Phase 11 — Deterministic CI/CD policy engine

```text
PHASE 11: IMPLEMENT THE VERSIONED DETERMINISTIC POLICY ENGINE

The policy engine must operate only on validated scanner/normalized fields and explicit reviewer states. It must not use a free-form LLM verdict.

Policy capabilities:
- Match severity, scanner confidence, finding status, CWE, OWASP category, route/environment, new-vs-baseline status, and allowed exceptions.
- Outcomes: pass, warn, fail, incomplete.
- A scan in failed/cancelled/timed_out/partial state yields incomplete or fail-closed according to the stored policy snapshot; never pass.
- Support thresholds such as “fail on new high/critical with minimum scanner confidence.”
- Support prohibited categories and max allowed open counts.
- Support accepted-risk exceptions with owner, reason, scope, created_at, expiry, and approval.
- Version policies and store an immutable input snapshot, matched rule IDs, human-readable reasons, and outcome.
- Re-evaluation creates a new PolicyEvaluation record; it does not rewrite history.

API/UI:
- Policy builder using safe structured controls, not arbitrary executable expressions.
- Policy preview against historical scans.
- Policy evaluation detail with every matched rule and contributing finding.
- Admin-only activation/deactivation and version publishing.
- Developer read access to the active project policy.

Tests:
- Table-driven tests for every rule/operator/outcome.
- Baseline behavior.
- Expired exceptions.
- Incomplete scans.
- Same inputs and policy version always produce identical results.
- AI output changes do not alter the result.
- Cross-tenant and RBAC checks.

Update docs and stop.
```

---

## Phase 12 — Dashboard, analytics, and complete product UX

```text
PHASE 12: COMPLETE THE AUTHENTICATED AEGISFORGE PRODUCT EXPERIENCE

Implement the dashboard and connect every existing page to real APIs. The UI should follow the supplied app screenshot’s compact dark sidebar, organization selector, active cyan item, large panels, and accordion onboarding while remaining original.

Sidebar items:
- Getting Started
- Dashboard
- Projects
- Targets
- Scans
- Findings
- Reports
- Integrations
- API Keys
- Team
- Audit Log
- Settings

Dashboard:
- Organization/project/target/date filters.
- KPI cards: completed scans, open findings, new high/critical findings, targets recently scanned, policy pass rate, and MTTR only when valid data exists.
- Severity distribution.
- Findings by OWASP/CWE category.
- New vs recurring vs resolved trend.
- Scan duration and completion trend.
- Project/target risk table.
- Recent scan activity.
- Action list for failed scans, overdue targets, expired exceptions, and unresolved high findings.

Analytics rules:
- Define every metric in docs.
- Exclude incomplete scans where mathematically required and show the exclusion.
- Show “insufficient data” rather than invented numbers.
- Timezone-aware display.
- Server-side aggregation for large datasets.

UX completeness:
- Loading skeletons, empty states, errors with retry, permission-denied states, and stale-data indicators.
- Breadcrumbs and deep links.
- Responsive mobile/tablet layouts.
- Keyboard accessible data tables and drawers.
- Persist filters in the URL.
- Export permitted table data as CSV without sensitive evidence.

Tests:
- Aggregation unit/integration tests.
- Empty/partial/error states.
- Filter consistency between charts and tables.
- Playwright dashboard, projects, targets, scans, findings, policy, team, and settings journeys for multiple roles.
- Visual regression snapshots at 390, 768, 1280, and 1440 widths.

Update docs and stop.
```

---

## Phase 13 — Reports, notifications, API keys, and external API

```text
PHASE 13: IMPLEMENT REPORTING, NOTIFICATIONS, API KEYS, AND PUBLIC API ACCESS

Reports:
- Generate PDF and JSON asynchronously from an immutable scan/report snapshot.
- Include project, target, policy, scanner version, scan state, timestamps, severity summary, finding evidence references, AI guidance labels, policy result, limitations, and redaction notice.
- Do not include credentials, auth headers, cookies, or unrestricted response bodies.
- Store report checksum, generator version, state, object key, content type, and expiry/retention metadata.
- Local filesystem provider for development; S3 provider for production.
- Use short-lived signed download URLs after authorization.
- Regeneration creates a new report version.

Notifications:
- Email, Slack incoming webhook, generic signed webhook, and GitHub pull-request comment adapters.
- Event subscriptions: scan completed, scan failed, policy failed, new high/critical finding, report ready, and exception expiring.
- Redacted concise payloads with links back to AegisForge.
- Retries with backoff, delivery records, dead-letter state, and manual retry.
- Sign generic webhook payloads with timestamp and HMAC.
- Prevent SSRF in outbound webhook destinations.

API keys:
- Organization-scoped keys with name, prefix, scopes, creator, last_used_at, expiry, and revocation.
- Display full secret once.
- Store only a secure hash.
- Rate-limit and audit usage.
- Scopes for scans:create, scans:read, findings:read, reports:read, and integrations:write as appropriate.

Public API:
- Typed endpoints for projects, targets, scans, scan status/events, findings, policy result, and reports.
- OpenAPI examples and error responses.
- Idempotent scan creation.
- API-key and user-session auth documented separately.

Tests:
- PDF text/content and absence of secret fixtures.
- JSON schema validation.
- Signed URL authorization/expiry.
- Notification retries, signatures, SSRF controls, and redaction.
- API-key one-time display, hashing, scopes, expiry, revocation, and rate limit.

Update docs and stop.
```

---

## Phase 14 — GitHub Actions and pull-request integration

```text
PHASE 14: IMPLEMENT THE DEVSECOPS CI/CD INTEGRATION

Provide a safe and reproducible GitHub Actions integration.

Build:
- A reusable workflow example under .github/workflows/aegisforge-scan.yml.
- A small checked-in CLI or script that calls the AegisForge API with an organization API key.
- Inputs: project, target, policy, commit SHA, branch, pull-request number, environment, timeout, poll interval, and fail behavior.
- Idempotency key derived from repository, workflow run, job, commit, target, and policy version.
- Poll or follow events until terminal state.
- Exit 0 on pass, configurable nonzero on warn, nonzero on fail/incomplete according to policy.
- Upload the redacted JSON summary as an artifact.
- Add a job summary with counts and links.
- Optional PR comment must be updated in place using a hidden marker, not duplicated each run.

Webhook integration:
- Verify GitHub webhook signature and delivery ID.
- Deduplicate deliveries.
- Restrict supported event types.
- Map repository/branch/PR to a configured project and target.
- Never accept an arbitrary scan URL from an untrusted webhook payload.

UI/docs:
- Integration setup page with copyable secrets instructions but never display stored secret again.
- Repository mapping, event settings, selected target/policy, connection test, and last deliveries.
- Complete docs for push and pull_request examples.

Tests:
- Pass, warn, fail, incomplete, timeout, network retry, cancelled workflow, and duplicate delivery.
- Invalid webhook signature and unsupported repository.
- PR comment redaction and update-in-place behavior.
- No secret printed in Actions logs.

Update docs and stop.
```

---

## Phase 15 — Administration, auditability, and operational controls

```text
PHASE 15: IMPLEMENT ADMINISTRATION AND AUDIT CONTROLS

Admin functions:
- User list, activate/deactivate, role changes, and session revocation.
- Organization settings.
- Scan policy publishing/deactivation.
- Concurrency, quota, retention, and target-network controls.
- Integration health and notification delivery review.
- Failed job and dead-letter review with safe retry controls.
- System status showing API, database, Redis, worker, scanner, storage, and AI provider without exposing secrets.

Audit log:
- Append-only records for security-relevant reads/writes where appropriate.
- Actor, organization, action, resource type/id, request ID, timestamp, source IP metadata where lawful, result, and redacted change summary.
- Never store passwords, tokens, API keys, cookies, authorization headers, or raw secret changes.
- Filter/export for permitted administrators.
- Make tampering harder through restricted database permissions and optional hash chaining documented as defense in depth.

Safety controls:
- Global emergency stop for new scans.
- Per-organization and per-target concurrency limits.
- Active-scan disable switch.
- Target allow/deny network policy.
- Report and raw-artifact retention jobs.
- API-key and expired-session cleanup.

Tests:
- RBAC for every admin operation.
- Audit record creation and secret redaction.
- Emergency stop and quota behavior.
- Retention jobs preserve required metadata and delete only eligible objects.
- Concurrency races.

Update docs and stop.
```

---

## Phase 16 — Security hardening and abuse-case testing

```text
PHASE 16: PERFORM SECURITY HARDENING AND ABUSE-CASE TESTING

Treat this as a security review, not a cosmetic pass.

Review and harden:
- JWT/session rotation, cookie flags, CSRF, password reset, login throttling, and account enumeration.
- RBAC and organization scoping on every endpoint, background job, SSE stream, report, object key, and signed URL.
- Mass-assignment protection.
- SQL injection and unsafe dynamic ordering/filtering.
- Stored/reflected XSS in findings, evidence, AI output, notes, reports, and notifications.
- SSRF, redirects, IPv6, DNS rebinding, cloud metadata, and webhook callbacks.
- Path traversal and unsafe file names.
- OpenAPI decompression/size/parser attacks.
- Prompt injection, model-output injection, evidence spoofing, and secret leakage.
- ZAP API exposure, worker isolation, Docker socket risk, container privileges, egress, resource limits, and cleanup.
- HMAC webhook replay.
- API key hashing, prefix lookup, scope enforcement, and log redaction.
- Security headers and a strict Content Security Policy.
- CORS allowlist.
- Dependency and container scanning.

Add automated abuse tests for all applicable items. Add Semgrep/Bandit or equivalent, dependency audits, secret scanning, and container scanning to CI. Pin workflow actions by trusted version or commit policy. Generate an SBOM if practical.

Create docs/security/SECURITY_REVIEW.md containing:
- Scope and date.
- Threats tested.
- Findings with severity and evidence.
- Fixes applied.
- Accepted residual risks with owners.
- Safe-scanning operating rules.

Do not claim a certification or penetration test that did not occur.

Run the full security test suite, update docs, and stop.
```

---

## Phase 17 — Reliability, performance, observability, and full test pass

```text
PHASE 17: HARDEN RELIABILITY, PERFORMANCE, OBSERVABILITY, AND TEST COVERAGE

Observability:
- Structured JSON logs with request/scan IDs.
- Metrics for API latency/error rate, queue depth, worker health, scan duration/stage, ZAP failures, enrichment latency/failure, policy outcomes, report jobs, notification delivery, and resource use.
- Tracing across API → queue → worker where practical.
- Readiness depends on required local services; optional external provider failures should be represented separately.
- Dashboards and alert recommendations documented for CloudWatch or OpenTelemetry-compatible tooling.

Reliability:
- Idempotency and duplicate job handling.
- Database transaction boundaries.
- Graceful shutdown.
- Backoff and circuit-breaking around Gemini, S3, Slack, email, and GitHub.
- Worker heartbeat and stale-scan reconciliation.
- Recovery after API/worker/Redis/PostgreSQL restart.
- No false clean/pass state after partial failure.

Performance:
- Profile dashboard queries and add justified indexes.
- Avoid N+1 queries.
- Stream large downloads.
- Bound raw-artifact and prompt sizes.
- Paginate findings/events/audit logs.
- Lazy-load heavy marketing animation and charts.
- Measure Core Web Vitals and bundle size.

Testing:
- Run backend unit/integration tests.
- Run frontend unit/component tests.
- Run Playwright E2E for owner, developer, and viewer.
- Run scanner contract tests against the isolated lab.
- Run security abuse tests.
- Run migration test from empty database.
- Run production builds and Docker image builds.
- Produce docs/TEST_REPORT.md with commands, counts, results, skipped tests, and environment.

Do not hide flakes or mark failures as passed. Fix blocking failures, update docs, and stop.
```

---

## Phase 18 — AWS deployment, backups, and production runbook

```text
PHASE 18: CREATE THE AWS PRODUCTION DEPLOYMENT PROFILE

Keep local Docker Compose working. Add a production architecture suitable for an academic demonstration and a path toward hardening.

Use infrastructure as code under infra/terraform for:
- VPC with public and private subnets.
- Internet-facing ALB or reverse proxy entry point.
- EC2 or ECS-compatible service definitions for web/API/worker; follow the project decision in docs.
- RDS PostgreSQL in private subnets.
- ElastiCache Redis in private subnets.
- S3 bucket for reports/raw artifacts with versioning, encryption, blocked public access, lifecycle rules, and least-privilege access.
- CloudWatch logs, metrics, dashboards, and alarms.
- Secrets Manager or SSM Parameter Store.
- Security groups with minimum necessary paths.
- TLS using an appropriate certificate setup.

Deployment:
- Production Dockerfiles run as non-root.
- Nginx or ALB routing for frontend/API/SSE.
- Database migration job is explicit and failure-safe.
- Worker and scanner isolation documented.
- Health checks, rolling deployment strategy, and rollback steps.
- Frontend environment values injected safely.
- CI builds, tests, scans images, and deploys only after approval.

Backups and recovery:
- RDS backup and point-in-time recovery plan.
- S3 versioning/lifecycle.
- Restore drill instructions.
- Redis is not the system of record.
- Document RPO/RTO as targets, not guaranteed claims.

Create docs/PRODUCTION_RUNBOOK.md covering deploy, migrate, rollback, rotate secrets, stop active scanning, investigate failed workers, restore data, and incident contacts/placeholders.

Validate Terraform, build images, validate compose, and document any resources that require real AWS credentials instead of pretending they were deployed. Update docs and stop.
```

---

## Phase 19 — Demo data, documentation, and final acceptance

```text
PHASE 19: PREPARE A TRUTHFUL DEMO AND PERFORM FINAL ACCEPTANCE

Create an explicit seed-demo command that creates:
- One demo organization.
- Owner, developer, and viewer demo accounts with local-only documented credentials.
- Two demo projects.
- One isolated training web target and one OpenAPI target.
- Several deterministic historical scans clearly labeled DEMO DATA.
- Findings across severities and statuses.
- AI guidance generated by MockAIProvider or clearly labeled cached demo fixtures.
- Policy outcomes, reports, notifications, and audit events.

Never seed demo data automatically in production.

Documentation:
- Complete README with architecture, quick start, safe scanning, screenshots, tests, and deployment summary.
- docs/getting-started.md.
- docs/scanning.md.
- docs/github-actions.md.
- docs/api-keys.md.
- docs/reports.md.
- docs/security/responsible-use.md.
- docs/troubleshooting.md.
- Ensure all API examples work.

Final acceptance journeys:
1. Register → create organization → create project.
2. Register and authorize a local target.
3. Run passive scan and watch live progress.
4. Review normalized evidence and history.
5. Review visibly labeled AI guidance.
6. Evaluate deterministic policy.
7. Generate/download PDF and JSON report.
8. Trigger scan from GitHub Actions fixture and receive the correct exit status.
9. Invite a viewer and verify read-only access.
10. Verify another organization cannot access any object.
11. Verify cancellation, timeout, ZAP failure, Gemini failure, and report failure do not appear clean.
12. Verify public marketing scrollytelling on desktop, mobile fallback, and reduced-motion mode.

Run every quality gate and create docs/FINAL_ACCEPTANCE.md containing exact pass/fail evidence. Remove dead code, accidental placeholder text, copied brand references, unused assets, leaked secrets, and console errors.

Do not invent scan accuracy, security results, performance numbers, customer claims, or deployment success. Record what was actually tested.

Update docs/PHASE_STATUS.md to complete only after all blocking checks pass. Stop with a final handoff report.
```

---

## Phase Review Prompt — paste after every phase

```text
Act as a strict reviewer for the phase just completed.

1. Read the current phase requirements, git diff, tests, and phase report.
2. Identify missing requirements, regressions, unsafe assumptions, placeholders, fake success paths, tenant-scope gaps, secret leakage, weak typing, broken responsive states, accessibility issues, and missing tests.
3. Run the phase's relevant lint, typecheck, unit, integration, build, and E2E commands.
3b. Run `docker system df` and report the RECLAIMABLE column for Images and Build Cache. If either exceeds 5GB reclaimable, note it in the verdict as a non-blocking housekeeping flag and suggest running `docker image prune -a` / `docker builder prune` before the next phase.
4. Inspect changed UI at 390px, 768px, 1280px, and 1440px.
5. For scan/security code, test failure paths as carefully as success paths.
6. Fix confirmed phase blockers only; do not start the next phase.
7. Update docs/PHASE_STATUS.md and docs/TEST_REPORT.md with actual results.

Return a concise verdict:
- PASS: safe to begin the next phase.
- CONDITIONAL PASS: list exact non-blocking limitations.
- FAIL: list and fix blocking defects, then rerun verification.
```

---

## Repair Prompt — use when Codex leaves the repository broken

```text
The current repository is not in a trustworthy state. Do not add features.

Inspect git status, recent diffs, build configuration, migrations, environment validation, logs, and failing tests. Reproduce each failure. Find the smallest root cause and repair it without deleting valid user work or weakening tests.

Required order:
1. Make dependency installation deterministic.
2. Make formatting/linting pass.
3. Make type checking pass.
4. Make unit tests pass.
5. Make integration tests pass.
6. Make production builds pass.
7. Make relevant Playwright journeys pass.
8. Validate Docker Compose.
9. Re-check security invariants and tenant scoping touched by the repair.

Do not suppress errors, skip failing tests, replace real integrations with unconditional mock success, or mark the phase complete without evidence. Report root cause, files changed, and exact command results. Stop after the repair.
```

---

## Final manual checklist

### Visual and UX

- [ ] Original AegisForge logo/copy/assets; no StackHawk branding copied.
- [ ] Dark navy/cyan visual system is consistent.
- [ ] Home-page scrollytelling pins and transitions smoothly on desktop.
- [ ] Mobile uses stacked content without scroll trapping.
- [ ] Reduced-motion mode has no pinned/scrubbed animation.
- [ ] Product sidebar matches the requested compact layout style.
- [ ] Every route has loading, empty, error, and permission states.
- [ ] No horizontal overflow at supported widths.

### Functional

- [ ] All nine synopsis modules exist and work end to end.
- [ ] Real ZAP results are preserved before enrichment.
- [ ] Active scans require authorization and confirmation.
- [ ] Findings retain raw evidence links and occurrence history.
- [ ] Gemini responses are structured, validated, evidence-linked, and advisory.
- [ ] Policy outcomes are deterministic and versioned.
- [ ] Failed or incomplete scans never appear clean.
- [ ] PDF/JSON reports exclude secrets.
- [ ] GitHub Actions receives correct pass/warn/fail/incomplete behavior.
- [ ] Admin controls and audit logs work.

### Security

- [ ] Cross-tenant object access is tested and denied.
- [ ] JWT refresh rotation and revocation work.
- [ ] CSRF, CORS, CSP, rate limiting, and security headers are configured.
- [ ] SSRF, DNS rebinding, redirect, and webhook destination defenses are tested.
- [ ] Secrets are encrypted/referenced and never returned or logged.
- [ ] Prompt injection and malformed model output are tested.
- [ ] ZAP is isolated and its API is not public.
- [ ] Containers run with least privilege.

### Delivery

- [ ] README quick start succeeds on a clean machine.
- [ ] Migrations work on an empty database.
- [ ] Full lint/type/test/build suite passes.
- [ ] Docker Compose starts the local stack.
- [ ] AWS files validate without pretending a deployment occurred.
- [ ] Test and acceptance reports contain actual evidence.

---

## Recommended build order summary

```text
Specification
→ repository foundation
→ design system and motion
→ public website
→ database
→ authentication/RBAC
→ projects and targets
→ job orchestration
→ ZAP
→ finding normalization
→ Gemini guidance
→ deterministic policy
→ product dashboard
→ reports and integrations
→ GitHub Actions
→ administration
→ security hardening
→ reliability/performance
→ AWS deployment profile
→ truthful demo and acceptance
```

That order is intentional: the scanner should not be connected before authorization, target validation, secret handling, and reliable job-state management exist.

