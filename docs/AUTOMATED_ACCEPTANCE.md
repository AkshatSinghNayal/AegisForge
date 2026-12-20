# Automated local acceptance follow-up — 2026-12-20

Scope: the user authorized useful work that can be completed without their manual involvement. This follow-up verifies existing Phases 16–18 and the frontend corrections; it does not start Phase 19, deploy, push, scan customer targets or certify production readiness. All application data used by browser tests is explicitly synthetic. See the command/result record in [TEST_REPORT](TEST_REPORT.md).

## Confirmed findings and fixes

| Finding                                                          | Severity                                        | Impact and evidence                                                                                                                                                                                                                  | Fix and regression                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| ---------------------------------------------------------------- | ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Internal scan correlation leaked into a strict response parser   | High (availability)                             | Phase 17 stores server-owned `request_id` in scan trigger metadata. `Trigger` correctly forbids extra public/client fields, so scan creation/detail serialization returned 500. The initial integration run had 22 related failures. | Omit only the server-owned field when constructing the public trigger. Retain the stored UUID, keep the client schema closed and reject client assignment. The new real-database regression verifies HTTP 202, matching response/stored request IDs, readable details and HTTP 422 on forged input.                                                                                                                                                                                               |
| Shared process-wide circuit state contaminated independent tests | Low (test correctness)                          | Initial unit run: 3 failures, 484 passes. Consecutive AI cases inherited prior provider outages and skipped expected transport attempts.                                                                                             | Fresh circuit registry per independent test. An additional regression proves that one production registry still persists across requests, opens deterministically and recovers after its cooldown. Production circuit behavior is unchanged.                                                                                                                                                                                                                                                      |
| Report test expected an obsolete buffered response               | Low (test correctness)                          | One initial integration failure read `.body` after Phase 17 introduced verified snapshot streaming.                                                                                                                                  | Consume the response iterator and verify the retained content hash; preserve tenant, signature, expiry and immutability checks.                                                                                                                                                                                                                                                                                                                                                                   |
| Acceptance harness could use retained application cache/storage  | Medium (test isolation)                         | Existing auth integration fixtures clear auth throttle keys. The old E2E runner pointed at retained database/cache/report storage and used project-wide cleanup.                                                                     | Dedicated tmpfs PostgreSQL/Redis for integration and browser runs, temporary browser report storage, both API and worker bound to the test cache, and all integration-marked tests forced onto the disposable DB. Browser preflight rejects retained mounts and active applications; cleanup names only its five services and never removes volumes. Five runner tests cover invalid key, unsafe storage, active stack, startup failure, browser failure, forced shutdown and successful cleanup. |
| Dependency audits were no longer clean                           | Critical/High reported; reachability unassessed | Initial frozen audits reported 28 JavaScript advisories (including two critical) and 125 Python advisories across six packages. This is advisory-database output, not an exploitability assessment.                                  | Update exact React Router, Zod, Vite/Vitest pins; refresh compatible transitive packages; update the Undici override and add a bounded Minimatch override. Refresh seven Python lock entries including the six flagged packages. Final source audits report zero known advisories, without ignore lists.                                                                                                                                                                                          |
| Previously skipped browser assertions were stale/racy            | Low (test correctness)                          | First real-backend run: 5 passes, 2 failures. Configuration axe analysis raced the initial Projects loading state; scan navigation intentionally now retains organization context.                                                   | Await the exact destination heading before accessibility analysis; a generic heading wait reproduced the old-page race during shutdown verification. Assert scan pathname plus the exact organization query parameter. No accessibility rule was disabled and no screenshot baseline changed.                                                                                                                                                                                                     |

The first complete seven-journey browser run passed its assertions but Docker forced the test API to exit 137 after its stop grace period (OOM was false). The E2E migration shell did not explicitly replace itself with Python. Changed it to `alembic upgrade head && exec python -m aegis_api.serve`, and the runner now verifies API/worker exit 0 before removing containers. A fifth harness test proves forced shutdown fails verification while still cleaning owned containers. This fixes the test launch path; the production image already launches Python directly. The first shutdown-verification rerun reproduced the remaining generic-heading race (six passed, one failed), while both API and worker stopped with exit 0 even on that failure path. The final complete rerun with exact destination-heading waits passed all seven journeys in 3.1 minutes, and both API and worker shut down with exit 0. The runner completed with exit 0 and removed only its five owned containers.

The first integration attempt used a disposable database but the retained Redis service; auth throttle cache fixtures may have cleared `auth:*` keys. This was identified and corrected before further integration/browser runs. Retained database tables and named Docker volumes were not deleted. The original stopped PostgreSQL/Redis services were temporarily started for that attempt and are restored to their original stopped state at handoff.

## Verification boundaries

The browser fixture raises abuse thresholds to 200 auth / 1000 general requests per second to accommodate the shared test proxy; production defaults are unchanged. Separate real-Redis abuse integration tests verify bursts, sliding windows, one-second expiry, allowlists, audit entries and unblock using isolated key prefixes and deliberately small limits. This follow-up did not perform a socket-level HTTP burst/expiry or stop the Redis server during live browser traffic; those must not be inferred from the metrics probes.

The complete local unit and database suites include the previously deferred Phase 17 reliability/metrics and Phase 18 deployment-boundary tests. Promtool validates the local scrape configuration and all seven alert rules syntactically; no alert-firing evaluation or Grafana dashboard rendering was performed. Provider/edge/storage/release tests use controlled doubles: successful local execution does not prove real Vercel/Render header integrity, AWS IAM/KMS/version deletion, SMTP, Gemini, GitHub workflows or a cloud migration/restore. Mock worker completion is labeled demo and must retain a failing security gate.

The source lockfiles are frozen and audited including development tools. The Minimatch 11 override crosses the upstream tools' major range; frontend lint, type/build, components and browser suites are the local compatibility checks. Remove the override once upstream tooling adopts patched supported ranges. No claim is made about every possible external ESLint/plugin configuration. The Python resolver selected stable Pillow 13 and development pypdf 7; PDF generation/hash/access tests exercise the resulting locked versions.

## Container release gate remains failing

Trivy 0.69.3 ran from the official digest-pinned image with a read-only root, dropped capabilities, resource limits and an input image archive; no Docker socket was mounted. The current production API image built successfully. Its scan returned exit 1 with **65 HIGH package/advisory occurrences, 22 unique advisories, 14 occurrences with reported fixes, no CRITICAL occurrences and zero detected secrets**. All findings are in Debian packages; no HIGH/CRITICAL Python-package or Rust-binary findings were reported in this image. This is still a failing gate, not an accepted exception. A reported package fix does not establish that the repository's pinned upstream base has been rebuilt with it.

[Sanitized image evidence](security/automated-acceptance-findings.json) includes package versions, image identity and report/SBOM checksums. The CycloneDX SBOM contains 783 components and is saved locally at `output/security-phase16/acceptance-2026-12-20-api.cdx.json` (ignored generated artifact). Raw reports are under `/tmp/aegis-acceptance-security/reports/` and are not committed. An existing pre-update API image was also scanned as a baseline (155 HIGH/CRITICAL occurrences, zero detected secrets); it is not evidence for current code.

Only the API production image was rescanned in this follow-up. The other eight runtime/infrastructure images were not rescanned, and their historical failing results remain open. The live ZAP suite remains skipped; no scanner-host CPU delegation, daemon privileges or egress controls were changed. Platform/security maintenance owns compatible upstream rebuilds/pins, complete rescans and real scanner acceptance. Operator/Akshat owns cloud deployment/restore and actual provider configuration. No manual risk acceptance or release approval is implied.

Keep the [safe-scanning rules](security/SECURITY_REVIEW.md#safe-scanning-operating-rules): current target authorization, one-use active confirmation, deterministic gates, isolated scanner/egress, encrypted redacted evidence, failure-visible status and cleanup without volume deletion. These remain release prerequisites.

## Changed files

- `README.md`
- `apps/api/src/aegis_api/scans.py`
- `apps/api/tests/conftest.py`
- `apps/api/tests/test_ai.py`
- `apps/api/tests/test_cloud_deployment.py`
- `apps/api/tests/test_phase17.py`
- `apps/api/tests/test_phase17_integration.py`
- `apps/api/tests/test_reporting_access.py`
- `apps/api/tests/test_scans.py`
- `apps/api/uv.lock`
- `apps/web/e2e/configuration.spec.ts`
- `apps/web/e2e/scans.spec.ts`
- `apps/web/package.json`
- `docker-compose.e2e.yml`
- `docker-compose.test.yml`
- `docs/AUTHENTICATION.md`
- `docs/AUTOMATED_ACCEPTANCE.md`
- `docs/DECISIONS.md`
- `docs/PHASE17_OBSERVABILITY.md`
- `docs/PHASE_STATUS.md`
- `docs/TEST_REPORT.md`
- `docs/security/SECURITY_REVIEW.md`
- `docs/security/automated-acceptance-findings.json`
- `pnpm-lock.yaml`
- `pnpm-workspace.yaml`
- `scripts/check_compose.py`
- `scripts/test_auth_e2e.py`
- `scripts/test_compose_runner.py`
