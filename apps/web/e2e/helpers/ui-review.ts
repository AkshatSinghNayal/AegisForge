import type { Page } from '@playwright/test';

// Browser-only synthetic records. Never seeds data or contacts a real scanner.
export const org = '10000000-0000-4000-8000-000000000001';
export const id = '20000000-0000-4000-8000-000000000001';
const timestamp = '2026-12-20T08:00:00Z';
export const project = {
  id,
  name: 'Customer platform — production security review',
  slug: 'customer-platform',
  description:
    'Synthetic browser review record. Scope, evidence and release decisions stay connected.',
  repository_url: 'https://example.invalid/team/customer-platform',
  default_branch: 'main',
  environment: 'staging',
  owner_id: id,
  member_ids: [id],
  status: 'active',
  version: 1,
};
export const policy = {
  id,
  name: 'Authorized baseline',
  version: 1,
  mode: 'baseline',
  max_duration_seconds: 300,
  max_requests: 100,
  max_depth: 3,
  spider: 'traditional',
  active_rule_allowlist: [],
  rate_limit: 2,
  excluded_paths: ['/logout'],
  fail_severity: 'high',
  warn_severity: 'medium',
  allow_private: false,
  internal_test_declaration: '',
  active_warning_acknowledged: false,
};
export const target = {
  id,
  project_id: id,
  display_name: 'Customer API — staging environment',
  kind: 'web_url',
  base_url: 'https://example.invalid/teams/customer-platform/authorized-review',
  environment: 'staging',
  policy_id: id,
  consent_at: timestamp,
  authorization_owner_id: id,
  authorization_declaration:
    'Synthetic authorization for browser fixtures only.',
  inclusion_patterns: ['/**'],
  exclusion_patterns: ['/logout'],
  allowed_methods: ['GET', 'HEAD'],
  rate_limit: 2,
  timeout_seconds: 300,
  status: 'active',
  version: 1,
  verified_at: timestamp,
  has_openapi: false,
  credentials: [],
};
export const scan = {
  id,
  state: 'failed',
  mode: 'baseline',
  target: target.display_name,
  target_id: id,
  project: project.name,
  project_id: id,
  initiator: 'Synthetic reviewer',
  trigger: { source: 'manual', branch: null, commit: null },
  created_at: timestamp,
  started_at: timestamp,
  finished_at: timestamp,
  deadline_at: timestamp,
  completeness: 'partial',
  enrichment_status: 'unavailable',
  report_status: 'not_requested',
  is_demo: true,
  effective_gate: 'incomplete',
  gate_reason: 'Synthetic incomplete execution cannot produce a passing gate.',
  failure_code: 'scanner_unavailable',
};
const finding = {
  id,
  target_id: id,
  title:
    'Synthetic evidence observation with a long descriptive title for layout review',
  severity: 'high',
  confidence: 'medium',
  status: 'new',
  route: '/teams/customer-platform/search',
  cwe: 79,
  owasp: ['OWASP_2021_A03'],
  first_seen_at: timestamp,
  last_seen_at: timestamp,
  version: 1,
};
const normalized = {
  rule: '10001',
  method: 'GET',
  parameter: 'q',
  location: 'query',
  wasc: 8,
  references: [],
  request: 'GET /search\nAuthorization: [REDACTED]\n[Body withheld]',
  response: 'Content-Type: [REDACTED]\n[Body withheld]',
  sources: {},
  redaction: { bodies: 'withheld' },
};
const metric = (label: string, value: number | null, unit = 'count') => ({
  label,
  value,
  unit,
});
export const publicRoutes = [
  '/',
  '/platform',
  '/pricing',
  '/features/web-scanning',
  '/features/api-scanning',
  '/features/ai-analysis',
  '/features/ci-cd',
  '/features/reports',
  '/docs',
  '/docs/getting-started',
  '/docs/architecture',
  '/docs/authorization',
  '/docs/policies',
  '/docs/integrations',
  '/security',
  '/privacy',
  '/terms',
];
export const authRoutes = [
  'sign-in',
  'sign-up',
  'forgot-password',
  'reset-password',
  'verify-email',
  'accept-invite',
].map((action) => `/auth/${action}`);
export const workspaceRoutes = [
  'getting-started',
  'dashboard',
  'projects',
  'projects/new',
  `projects/${id}`,
  `projects/${id}/settings`,
  'targets',
  'targets/new',
  `targets/${id}`,
  'policies',
  'policies/new',
  `policies/${id}`,
  'scans',
  'scans/new',
  `scans/${id}`,
  'findings',
  `findings?finding=${id}`,
  'gates',
  'reports',
  'integrations',
  'api-keys',
  'team',
  'audit-log',
  'admin',
  'settings',
].map(
  (path) => `/app/${path}${path.includes('?') ? '&' : '?'}organization=${org}`,
);

export async function installReviewFixtures(page: Page, role = 'owner') {
  const unexpected: string[] = [];
  await page.route('**/health/ready', (route) =>
    route.fulfill({ json: { status: 'ready' } }),
  );
  await page.route('**/api/v1/**', async (route) => {
    const path = new URL(route.request().url()).pathname;
    const method = route.request().method();
    if (
      method !== 'GET' &&
      !(method === 'POST' && path.endsWith('/auth/refresh'))
    ) {
      unexpected.push(`${method} ${path}`);
      await route.fulfill({
        status: 501,
        json: {
          error: { message: 'Unexpected mutation in read-only UI review.' },
        },
      });
      return;
    }
    let body: unknown;
    if (path.endsWith('/health/ready')) body = { status: 'ready' };
    else if (path.endsWith('/auth/csrf'))
      body = { csrf_token: 'browser-review-only' };
    else if (path.endsWith('/auth/refresh'))
      body = {
        access_token: 'browser-review-only',
        expires_in: 600,
        token_type: 'Bearer',
      };
    else if (path.endsWith('/auth/me'))
      body = {
        id,
        email: 'reviewer@example.invalid',
        display_name: 'Alexandra — synthetic accessibility reviewer',
        email_verified: true,
        organizations: [
          {
            id: '90000000-0000-4000-8000-000000000001',
            name: 'Other synthetic organization',
            role,
          },
          {
            id: org,
            name: 'Customer Experience & Platform Engineering Organization',
            role,
          },
        ],
      };
    else if (path.endsWith('/onboarding'))
      body = {
        create_project: true,
        register_target: true,
        run_safe_baseline: false,
        configure_ci: false,
      };
    else if (path.endsWith('/configuration-identity')) body = { member_id: id };
    else if (path.endsWith('/members'))
      body = [
        {
          id,
          email: 'reviewer@example.invalid',
          display_name: 'Alexandra — synthetic accessibility reviewer',
          role,
          status: 'active',
        },
      ];
    else if (/\/resources\//.test(path))
      body = [{ id, project_id: id, label: project.name }];
    else if (/\/projects$/.test(path)) body = [project];
    else if (path.endsWith(`/projects/${id}`))
      body = {
        project,
        open_findings: 3,
        targets: [target],
        recent_scans: [scan],
      };
    else if (/\/targets$/.test(path)) body = [target];
    else if (path.endsWith(`/targets/${id}`)) body = target;
    else if (/\/policies$/.test(path)) body = [policy];
    else if (path.endsWith(`/policies/${id}`)) body = policy;
    else if (path.endsWith('/analytics/dashboard'))
      body = {
        generated_at: timestamp,
        date_from: '2026-11-20T08:00:00Z',
        date_to: timestamp,
        timezone: 'UTC',
        excluded_scans: 2,
        metrics: [
          metric('Completed scans', 8),
          metric('Open findings', 3),
          metric('New high / critical', 1),
          metric('Targets recently scanned', 1),
          metric('Policy pass rate', 75, '%'),
          metric('Mean time to resolution', null, 'hours'),
        ],
        severity: [
          { label: 'High', value: 1 },
          { label: 'Medium', value: 2 },
        ],
        categories: [{ label: 'CWE-79', value: 3 }],
        owasp: [],
        exclusions: [],
        lifecycle: [],
        duration: [],
        completion: [],
        risk_total: 1,
        risk: [
          {
            project_id: id,
            target_id: id,
            project: project.name,
            target: target.display_name,
            open_findings: 3,
            high_critical: 1,
          },
        ],
        activity: [],
        actions: [metric('Failed or timed-out scans', 2)],
        action_items: [],
      };
    else if (path.endsWith('/scans')) body = [scan];
    else if (path.endsWith(`/scans/${id}`)) body = scan;
    else if (path.endsWith(`/scans/${id}/events`)) {
      await route.fulfill({
        contentType: 'text/event-stream',
        body: 'event: end\ndata: {}\n\n',
      });
      return;
    } else if (path.endsWith('/findings'))
      body = { items: [finding], total: 1, page: 1, page_size: 25 };
    else if (path.endsWith(`/findings/${id}`))
      body = {
        finding,
        fingerprint: 'a'.repeat(64),
        fingerprint_version: 'zap-fingerprint-v1',
        normalized,
        occurrences: [
          {
            id,
            scan_id: id,
            artifact_id: id,
            normalizer: 'zap-normalizer-v1',
            evidence_reference: `occurrence:${id}#/normalized`,
            observed_at: timestamp,
            normalized,
          },
        ],
        history: [],
        analysis_status: [],
        policy_impact: [],
      };
    else if (path.includes('/analyses')) body = [];
    else if (path.endsWith('/gate-policies'))
      body = { active_id: null, versions: [] };
    else if (path.endsWith('/policy-evaluations')) body = [];
    else if (path.includes('/workspace/'))
      body = {
        items: [
          {
            id,
            label:
              'Synthetic retained record — customer platform production review',
            status: 'failed',
            created_at: timestamp,
            expires_at: null,
            scan_id: id,
          },
        ],
        total: 1,
        page: 1,
        page_size: 50,
      };
    else if (/\/(github|notifications)\//.test(path)) body = [];
    else if (path.endsWith('/admin/controls'))
      body = {
        disabled_policy_ids: [],
        scans_enabled: true,
        active_scans_enabled: false,
        concurrency: 3,
        target_concurrency: 1,
        daily_quota: 100,
        report_retention_days: 30,
        raw_retention_days: 7,
        allow_networks: [],
        deny_networks: [],
      };
    else if (path.endsWith('/admin/system'))
      body = {
        api: 'ready',
        database: 'ready',
        redis: 'ready',
        worker: 'unavailable',
        scanner: 'configured_unverified',
        storage: 'directory_present',
        ai_provider: 'disabled',
        emergency_stop: true,
        active_scans_enabled: false,
      };
    else if (path.endsWith('/admin/jobs'))
      body = [
        {
          id,
          kind: 'report',
          state: 'failed',
          retry: 'regenerate_report',
          created_at: timestamp,
        },
      ];
    else if (path.endsWith('/admin/audit'))
      body = [
        {
          id,
          organization_id: org,
          source_ip: null,
          actor_id: id,
          action: 'administration.updated',
          resource_type: 'organization',
          resource_id: id,
          request_id: id,
          timestamp,
          result: 'success',
          changed_fields: ['active_scans_enabled'],
        },
      ];
    else {
      unexpected.push(path);
      await route.fulfill({
        status: 501,
        json: {
          error: {
            code: 'fixture_missing',
            message: `Missing browser review fixture: ${path}`,
          },
        },
      });
      return;
    }
    await route.fulfill({ json: body });
  });
  return unexpected;
}
