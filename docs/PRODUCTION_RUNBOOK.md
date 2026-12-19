# Hybrid production runbook — Phase 18

Prepared 2026-12-20. **Configuration checkpoint, not a deployed or accepted production service.** Application/security/E2E tests remain deferred at the user's request. Phase 16's container-image release gate remains failing. Nothing in this runbook accepts those findings or authorizes bypassing the gates. No cloud resources, credentials, public login or production data were created in this phase.

## Architecture and scope

The user chose Vercel for the React frontend, Render for API/ordinary worker/PostgreSQL/Redis, AWS for private reports/evidence and an optional separate scanner VM. This explicitly replaces the prompt pack's all-AWS ALB/API/RDS/ElastiCache proposal. Local Compose remains supported.

| Component              | Configuration                                                     | Boundary                                                                                                  |
| ---------------------- | ----------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| Browser entry          | Root `vercel.json`, Vite build, platform HTTPS domain             | Same-origin `/api/*` and bounded SSE; no browser API-origin override                                      |
| API                    | Root `render.yaml`, `aegisforge-api`, Singapore                   | Non-root Docker, configurable `$PORT`, authenticated edge origin, secure host-only cookies/CSRF           |
| Ordinary worker        | `aegisforge-worker`, Singapore                                    | Broker credentials only; no DB, S3 or Docker credentials                                                  |
| PostgreSQL / Key Value | `aegisforge-postgres` / `aegisforge-redis`                        | Same Render workspace/region, external IP allowlists empty, Redis `noeviction`                            |
| Reports / raw evidence | `infra/terraform`, AWS Singapore                                  | Separate private KMS keys/buckets; versioning, TLS, required KMS headers, lifecycle, no public ACL/policy |
| Scanner                | Optional dedicated AWS VM + `infra/scanner/compose.yml`           | Separate VPC/daemon, no inbound ports, no API/DB connectivity, per-job gateway egress enforcement         |
| Operations             | Render/Vercel private consoles; optional EC2 CloudWatch resources | Public metrics/internal routes denied; private cloud Prometheus collection is not configured yet          |

Approved Render workspace: **Programmer.Space** (`tea-d33bpqumcj7s73a8f4kg`). Vercel account team inspected: `akshat-nayals-projects` (`team_HQgNiADjBsDCeA8Pnt9RV9iV`). No AegisForge Render service/Vercel project existed during read-only inspection. Project/service IDs and actual domains must come from creation results; none are invented here. Proposed paid plans are API `1c-2g`, worker `0.5c-512mb`, PostgreSQL `0.5c-1g` with 10 GB disk, Key Value `256mb`. Review current prices before creating them. AWS storage/KMS/Secrets Manager incur charges; the VM defaults off.

Render's regional private network does **not** reproduce Compose's per-service segmented networks. The broker-only worker receives no database credentials, but network reachability inside that workspace remains a residual risk. Keep unrelated/untrusted services outside the production workspace/environment boundary. Do not attach the scanner to it.

## Before any release

1. Clear the Phase 16 container-image gate, complete the abuse acceptance work, and run all deferred Phase 17/18 unit, integration, security and browser suites. Existing `quality.yml` and `security.yml` remain mandatory, including image SBOM/audits. Do not classify earlier results as results for this commit.
2. Review the exact commit, Terraform plan, IAM policies, paid resource estimate, chosen region and cloud account. Configure GitHub branch protection and the `production` environment with required reviewers and main-only deployment restrictions. This repository cannot enforce missing GitHub account-level reviewer settings.
3. Authorize paid provisioning separately. Push the reviewed Blueprint commit before Render sync; local YAML is not available to the cloud Blueprint. Keep Render auto-deploy off and Vercel `git.deploymentEnabled: false`. A Blueprint's initial creation can start a deploy; do not sync it before prerequisites/gates are ready.
4. Supply secrets directly through platform secret controls or workload identity, never chat, source control, Terraform variables/state, shell command arguments or screenshots. Do not run `env`, render resolved Compose config, or dump provider error bodies into CI logs.
5. Complete an isolated restore drill and real cloud session/IP-origin smoke checks before acceptance. No such drill or smoke check has run yet.

## AWS setup and state

Use Terraform **1.17.3**, AWS provider **6.75.0**, and the committed provider lockfile. Tool installers use versioned official archives and SHA256 verification. `fmt`, `init -backend=false` and `validate` are local configuration checks, not a plan, IAM authorization check or deployment.

Use an existing restricted S3 Terraform-state bucket with versioning, encryption and native lockfile support. The state backend is deliberately not bootstrapped by this module. Its ignored backend file contains `bucket`, `key`, `region`, `encrypt = true`, `use_lockfile = true` and the backend KMS key ID. Authenticate AWS using an approved short-lived CLI/SSO role; never put credentials in the backend file.

```sh
terraform -chdir=infra/terraform init -backend-config=/secure/aegis.tfbackend
terraform -chdir=infra/terraform plan -out=/secure/aegis.tfplan
# After reviewing that exact plan and approving costs/account/region:
terraform -chdir=infra/terraform apply /secure/aegis.tfplan
```

Do not upload plans/state as public CI artifacts. Buckets, storage KMS keys, scanner secret container and log group have `prevent_destroy`; buckets also prohibit force deletion. Do not remove these protections or delete volumes to make a deployment work. Terraform creates no secret values or IAM access keys. Its report and retention policies require explicit attachment to separately controlled identities; policy creation alone does not grant application access.

Set `AEGIS_REPORT_BUCKET` and `AEGIS_REPORT_KMS_KEY_ID` from Terraform outputs. Use the full key ARN, matching the bucket policy's exact-key requirement. The ordinary API identity gets the reports policy only. The scanner instance role can write/tag evidence but cannot read/delete it or access reports. A separate maintenance identity gets the retention policy; it is not an API/scanner runtime grant.

## Render and Vercel setup

Provision the reviewed `render.yaml` in Programmer.Space after gates/approval. Choose the actual Vercel project/domain first so Render `AEGIS_APP_ORIGIN` can be the canonical HTTPS origin with no trailing slash. Vercel project root must be the **repository root**; Vite reads the root Nginx CSP source during build.

Render service secrets prompted by `sync: false` must be supplied in the Dashboard. Required values include the edge credential, report bucket/key ARN, report signing key, notification Fernet key, dedicated AWS report identity and real SMTP settings. Fernet keys must be generated with the established Fernet tooling, not arbitrary random strings. Never reuse scanner dispatch, target-secret and artifact keys. An unconfigured SMTP transport does not demonstrate successful verification/reset/invite delivery. Verify STARTTLS and sender ownership with the real mail provider before onboarding users.

The cloud entry point maps Render `DATABASE_URL` to SQLAlchemy `postgresql+asyncpg` without logging it, preserves URL-escaped credentials, maps `REDIS_URL`, and validates `$PORT`. For production platform PostgreSQL URLs it requires TLS (`ssl=require`). Render internal Postgres uses self-signed certificates and does not support `verify-full`; this encrypts transport but does not establish public-CA hostname verification. This limitation requires operator acceptance/private-network review before sensitive workloads. External broker connections from the scanner must use `rediss://` with certificate verification; never open Redis to `0.0.0.0/0`.

Configure these Vercel production environment variables through its protected settings:

- `AEGIS_API_ORIGIN`: actual `https://<service>.onrender.com` origin, no trailing slash/path/query; server-side only.
- `AEGIS_EDGE_SECRET`: the same independently generated, at least 32-character credential as Render `AEGIS_EDGE_PROXY_SECRET`; server-side only.
- `VITE_API_BASE_URL`: empty; browser requests use the Vercel origin.
- `VITE_SITE_URL`: the actual canonical Vercel HTTPS production origin. `VITE_SECURITY_CONTACT` may contain the approved public security email.

The build validator refuses invalid backend origins, short/missing edge credentials, missing/non-platform frontend origins, nonempty browser API overrides and secret-shaped `VITE_` variables. Vercel request-time transforms replace caller-supplied `x-aegis-edge-secret`. No edge credential belongs in client code or response headers. The API checks it in constant time before authentication/abuse admission; direct callers get 404 except safe health probes. Once authenticated, exactly one canonical `x-vercel-forwarded-for` address supplies client identity. Arbitrary/duplicate/chained values fail closed. Default/local mode continues to ignore forwarded headers from untrusted peers. Uvicorn proxy-header trust remains explicitly disabled. Do not add `0.0.0.0/0` to trusted proxies to compensate for a failed cloud test.

The Vercel profile applies the existing strict script CSP/security headers, blocks `/metrics` and `/internal`, forwards health/API with no-store responses and falls back to the SPA while preserving static assets. Cookie/Origin/CSRF protections and closed CORS remain server enforced. The existing SSE implementation reconnects after bounded connections; verify it through the real edge because platform routing/header and idle-timeout behavior has not been exercised here.

## Migrate, deploy and rollback

The API's Render pre-deploy command is `python -m aegis_api.deploy migrate`. It validates config, obtains a PostgreSQL advisory lock (60-second wait budget), runs `alembic upgrade head` with a 300-second process budget and releases the lock. Failure exits nonzero, preventing the new release from serving. API/worker startup never runs DDL. Migration SQL/provider error bodies are withheld from release logs; diagnose in a restricted staging session with redacted logging. Use this wrapper for every release migration, not a concurrent manual Alembic command.

Keep one API/coordinator instance initially. Render deployment overlap/draining and Celery redelivery require real-stack verification before increasing instance count. Use backward-compatible expand/contract migrations; an application rollback never automatically downgrades the database. Take/verify a database recovery point before a schema change.

The manually dispatched `release.yml`:

1. Requires a full exact current-main SHA with successful push runs of `quality.yml`, `security.yml` and `deployment-profile.yml`. Missing, stale, cancelled or failed runs block it. Repository variable `AEGIS_RELEASE_ENABLED` must explicitly be `true`; leave it unset now.
2. Requires the protected `production` environment approval, then rechecks SHA/gates after approval.
3. Runs Render semantic Blueprint validation in the approved workspace and deploys API then ordinary worker using `--commit`, waiting for each. Pre-deploy migrations must succeed.
4. Deploys Vercel from that checked-out commit, then probes canonical readiness and private-route denial. Provider command output stays out of CI logs. No cloud resource creation or Terraform apply is hidden in this workflow.

Configure environment secrets `RENDER_API_KEY` and `VERCEL_TOKEN`; variables `RENDER_API_SERVICE_ID`, `RENDER_WORKER_SERVICE_ID`, `VERCEL_PROJECT_ID`, `AEGIS_PUBLIC_ORIGIN`. Restrict each token to the intended team/workspace. The Vercel CLI is pinned to **69.5.1** and Render CLI to **2.45.0**. IDs must be reviewed against creation results before enabling the workflow. No GitHub environment settings, workflow execution or token setup was performed here.

If any step fails, treat the release as **incomplete**. Keep scanning stopped, inspect private provider consoles, and restore the last compatible Render API/worker commit and Vercel deployment together. Use the provider's rollback to the recorded known-good deployment; do not rebuild an unreviewed branch head. Roll back Vercel with `vercel rollback <recorded-deployment-id>` under approved credentials. Check canonical readiness, login/refresh/CSRF, organization denials, report downloads, SSE and internal-route 404s again. If the old code cannot read the new schema, keep service in maintenance and use the approved recovery plan instead of automatic `alembic downgrade`.

## Scanner activation and incident handling

The Blueprint starts with emergency stop **on**, active scans **off**, scanner provider **none**, and AI provider **none**. It does not fabricate results. Production target credential storage still refuses the local-only secret provider; authenticated-target scans remain unsupported until a production adapter is implemented and reviewed.

To prepare the optional scanner VM, set `enable_scanner_vm=true`, an explicitly reviewed stable AMI ID and the exact broker destination `/32` in an ignored tfvars file. The AMI must already include a maintained rootless Docker daemon, cgroup v2 CPU/memory/pid delegation, SSM and the CloudWatch agent; Terraform deliberately does not execute curl installers or start scan jobs. Ingress is empty; management uses SSM. Encrypted EBS and IMDSv2 are required. The two-hop metadata setting supports the trusted worker's instance role, increasing the importance of per-job metadata denial. Only ports 80/443 and the reviewed broker `/32`:6379 have SG egress; nonstandard target ports are unsupported without a reviewed change.

Populate the scanner Secrets Manager envelope out of band with exactly `AEGIS_REDIS_URL`, `AEGIS_ZAP_DISPATCH_KEY`, `AEGIS_ZAP_SECRET_KEY`, `AEGIS_ZAP_ARTIFACT_KEY`. Use TLS and verified certificates for the external broker. Add only the VM's static public `/32` to Render Key Value's external allowlist, then verify connectivity. The default Blueprint leaves all external access closed. Review DNS/IP changes before updating either rule. Redis is still shared transport; a dedicated broker or private tunnel is a hardening path before broader use.

Publish/review a digest-pinned scanner image and preload that image plus the existing digest-pinned ZAP image on the dedicated daemon (runtime pulls are disabled). Supply only nonsecret socket/image/bucket/ARN settings to the standalone profile. It retrieves the secret envelope at runtime with its instance role. The worker and reaper alone mount that **dedicated rootless** socket; no API/web container or ZAP job receives it. A socket-compromised worker controls this daemon and can access its instance role: treat the entire VM as the scanner trust boundary. Do not share its daemon with application/infrastructure workloads.

```sh
# Run only on the dedicated scanner host, after cloud/scanner acceptance.
docker compose -p aegisforge -f infra/scanner/compose.yml config --quiet
docker compose -p aegisforge -f infra/scanner/compose.yml up -d
```

Per-job ZAP stays on its internal job network behind the scope/DNS-validating gateway. Keep target ownership current and require one-use explicit active-scan authorization. The network-free reaper cleans abandoned jobs. Test worker kill, lease expiry, reaper cleanup, CPU delegation, egress/metadata denial and no-DB reachability before enabling the API scanner provider. Match the dispatch key on API/VM; set API artifact storage/bucket to S3 for retention bookkeeping. Do not treat a worker heartbeat or completed dispatch as a passing scan.

To stop scanning: set emergency stop on and active scans off, cancel running scans through authorized endpoints, drain the scanner worker, then stop the dedicated profile **without `down -v`**. Verify running containers/leases disappear and scans retain cancelled/partial/failed state. For failed workers inspect sanitized job/request IDs, broker readiness/queues, slot/lease expiry, daemon resources and the reaper; never print execution envelopes or manually delete locks to force duplicate work.

## Backups, restore and retention

RPO **24 hours** and RTO **4 hours** are initial academic-demo targets, not measured guarantees. Production data sensitivity, actual Render plan backup retention and a timed drill may require tighter controls. PostgreSQL is the source of truth; Redis persistence is not a database backup. Paid Render Postgres provides PITR/logical export capability; confirm the selected plan's current retention and recoverability in the Dashboard before storing user data. Do not delete a database and expect its provider backups to survive.

Before releases obtain an on-demand logical export and retain an encrypted restricted copy in an independently managed backup location; this module's 30-day report bucket is **not** a database backup archive. Do not copy plaintext dumps into this repository or CI artifacts. Keep required application encryption/signing keys recoverable in an access-controlled secret backup; a DB export alone cannot recover encrypted notification/evidence payloads.

For a restore drill: stop/coordinator-isolate writes and scanning, record the target recovery timestamp/commit/migration head, restore Render PITR or a verified logical export to a **new isolated database**, create an isolated broker, and keep outbound mail/webhooks/AI/scanning disabled. Run migration-head/schema checks, tenant/session/key-revocation denial cases and evidence/report hash checks using restricted access. Exercise login with a disposable drill account, not copied production tokens. Compare counts/constraints and record elapsed time/data-loss window against targets. Only after approval repoint production secrets and restart API/worker; revoke old sessions/keys as the incident requires. Preserve original data/backups for investigation and securely dispose of drill data under retention policy. This drill has not run.

S3 keeps versions: restricted evidence expires after 7 days, redacted evidence/reports after 30; noncurrent versions expire after another 7 days. Lifecycle execution is asynchronous, so these are policies, not precise deletion SLAs. Incomplete multipart uploads abort after one day. KMS key destruction can make backups unreadable; keep key recovery separate from object restoration.

Run `python -m aegis_api.maintenance` under a separate normalized application configuration and maintenance identity on a restricted host/scheduled operator job. Scheduling is an outstanding operator setup step, not an installed cloud cron. The artifact purger checks canonical organization/scan/object keys, deletes every exact-key version/delete marker with bounded requests, and records a purge receipt only after an empty final listing. Access-denied/truncated/budget failures produce no false receipt and must be retried/investigated. Ordinary report expiry creates a delete marker; report noncurrent versions are removed by lifecycle, **not immediately purged**. Expired app authorization and signed URLs do not certify physical version deletion. Restoring an expired evidence version requires an approved retention/legal basis and isolated hash/provenance checks; never silently resurrect it into a clean scan.

## Secrets, observability and responsibilities

Rotate the edge credential with the API's `AEGIS_EDGE_PROXY_PREVIOUS_SECRET`: install old+new on API, set the new Vercel request-time secret and redeploy, verify canonical access and direct-origin denial, then remove the previous secret. Rotate AWS/report identities in their secret controls with a verified overlap, then revoke the old key. Fernet payload key changes require a planned re-encryption/key-retention strategy; simply replacing a key breaks existing ciphertext. Rotate scanner dispatch keys only after draining in-flight jobs; never expose them in logs or job arguments. Revoke compromised sessions/API keys through audited administration.

`/metrics` and internal abuse endpoints are denied through Vercel and the public API listener. The cloud profile does not enable the private listener or expose Prometheus/Grafana publicly. An authenticated, region-private collector and approved internal CIDRs must be designed/configured before claiming cloud metrics coverage. Existing local observability Compose configuration remains available. CloudWatch provisions an optional EC2 dashboard/status/CPU alarms and a 14-day log group; no log agent configuration/subscription is installed by this module. Empty `alarm_topic_arn` means no notification action. Confirm real alert delivery/log redaction after agent and SNS setup; a dashboard resource alone is not monitoring acceptance.

| Risk / outstanding decision                                                                      | Owner                      | Release treatment                                                                      |
| ------------------------------------------------------------------------------------------------ | -------------------------- | -------------------------------------------------------------------------------------- |
| Phase 16 image findings and deferred Phase 16–18 verification                                    | Akshat / maintainer        | Blocking; no acceptance or exception granted                                           |
| Paid resources, account/region, secrets, reviewer settings and actual domains                    | Akshat / operator          | Required before provisioning/release                                                   |
| Render network reachability/internal Postgres certificate model; external Redis TLS `/32` bridge | Operator/security reviewer | Review/accept for demo before activation; not equivalent to private AWS RDS networking |
| Scoped Render AWS credential rotation/workload identity and maintenance scheduling               | Operator                   | Configure and verify before production data                                            |
| Scanner daemon/IMDS trust, AMI patching, gateway/cleanup exercises                               | Scanner operator           | Scanning stays disabled until verified                                                 |
| Production target-secret adapter, cloud metrics/log agents/notification delivery                 | Maintainer/operator        | Unsupported/unconfigured; do not advertise as working                                  |
| PITR retention, independent encrypted exports, key backup and measured restore                   | Data owner/operator        | Required before acceptance; targets remain unmeasured                                  |

Incident primary: **Akshat (repository maintainer)**. Backup/on-call/security contact channels are **unassigned**; operator must register real private escalation contacts before production acceptance. Do not substitute fabricated addresses. Preserve sanitized audit IDs/timestamps, isolate affected services, revoke compromised credentials and assess evidence/tenant impact before restoring traffic.

Platform references used for configuration: [Render Blueprint spec](https://render.com/docs/blueprint-spec), [private networking](https://render.com/docs/private-network), [Postgres connections](https://render.com/docs/postgresql-creating-connecting), [Postgres backups](https://render.com/docs/postgresql-backups), [Vercel routing configuration](https://vercel.com/docs/project-configuration/vercel-json#routes), [request headers](https://vercel.com/docs/headers/request-headers). These references support configuration choices, not claims of live verification.
