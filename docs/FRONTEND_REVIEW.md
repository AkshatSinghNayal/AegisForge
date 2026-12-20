# Frontend consistency and usability review — 2026-12-20

Scope: the requested frontend follow-up, after the Phase 18 configuration checkpoint. This does not start Phase 19 or authorize deployment. Preserve the existing dark, mint and teal palette and original branding.

## Corrections

| Finding                                                                                                             | Change                                                                                                                                                                     |
| ------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Nested application headings inherited the oversized public-page scale.                                              | Apply the same compact, fluid h1 scale throughout the workspace; consistent body, heading and control line heights.                                                        |
| Form grids combined field margins with grid gaps, producing uneven spacing.                                         | Use one spacing rhythm for account, configuration and organization forms, plus readable panel/action spacing.                                                              |
| Account forms followed a large marketing introduction on phones.                                                    | Place the account form first in reading order and on mobile; retain the split introduction on desktop.                                                                     |
| Collapsing the workspace removed useful navigation labels; short viewports clipped controls.                        | Use decorative icons with retained accessible names, tooltips, an independently scrolling navigation region and fixed support actions. Scale sidebar width with text size. |
| Tablet navigation competed with page content.                                                                       | Switch to a modal drawer below 1024px; retain Escape/focus restoration and close on desktop resize.                                                                        |
| Long labels, badges, URLs and narrow grids could overflow; documentation labels collided at 200% text size.         | Allow content-aware wrapping and zero-minimum grid tracks; stack documentation navigation on narrow phones.                                                                |
| Findings and retained-record tables compressed words into vertical fragments.                                       | Preserve readable table width within a horizontal scroll area; maintain 44px sort controls and compact pagination.                                                         |
| Action links lost contrast on hover.                                                                                | Exclude button links from the generic link-color hover rule; keep existing button colors.                                                                                  |
| Secondary navigation could drop the selected organization and return to the initially preferred organization.       | Carry the resolved workspace organization through links and imperative navigation, preserving existing filters/fragments. Server authorization remains the trust boundary. |
| Some unknown application/account routes rendered unrelated content; a policy finding link used an unsupported path. | Use explicit account routes and useful 404 states; point finding links to the implemented query-based detail view.                                                         |
| Loading/errors lacked consistent layout; status and public copy still described earlier scaffolding.                | Add branded loading/error/404 states and correct outdated copy without claiming connected providers, real scans or production readiness.                                   |

No runtime dependencies, environment variables, API contracts, database data or backend authorization rules change.

## Reproducible browser coverage

`apps/web/e2e/frontend-production.spec.ts` exercises 17 public routes, six account routes, 25 workspace list/detail/create/settings routes, service status and four unknown-route cases at **390, 768, 1280 and 1440px**. Each route must settle, show one visible h1, avoid loading/error fallbacks, pass overflow/text-collision/control-size checks and automated axe checks, and produce a full-page screenshot. Missing-email-link account errors and failed-scan warnings are asserted explicitly. Unhandled fixture requests fail rather than return generic success data.

The browser data is synthetic HTTP interception only, clearly labeled where shown. A failed, partial demo scan remains failed/incomplete. No database seed, live scan, real provider analysis or external write is performed.

Additional regressions open all finding-detail tabs and walk target/scan setup through final review without execution. They also cover selected-organization navigation, collapsed sidebar names, mobile drawer keyboard behavior/resize, and 200% root text size at 320, 768 and 1440px. The collision check has a positive control for overlapping visible labels and excludes hidden disclosure contents. Existing frontend browser tests cover filter/retry states, reporting, GitHub setup, administration, evidence/provenance, development labs, motion and focus behavior.

## Verification record

**51 unit/component tests and 79 browser tests passed; 7 real-backend journeys were skipped.** Lint, strict TypeScript, formatting and the production build passed. Final command results and browser limitations are recorded in [TEST_REPORT.md](TEST_REPORT.md). Screenshots are generated under ignored `apps/web/test-results/`; local visual-review captures are under `/tmp/aegis-ui-review/after/`. These are reproducible review artifacts, not production customer data.

## Limits

- Chromium/Linux is the browser under review. No Firefox, WebKit, physical-device or assistive-technology certification is claimed.
- Automated axe and geometric text checks supplement visual and keyboard inspection; they do not establish exhaustive accessibility compliance or detect every possible localized string.
- Browser fixture journeys establish frontend behavior only. Real-backend authentication, database, scanner, AI, email, signed downloads and cloud integrations require their separate acceptance suites.
- Phase 16 container-image release blockers and deferred Phase 17/18 backend/cloud acceptance remain unresolved. This UI follow-up does not clear them or make the product deployment-ready.
