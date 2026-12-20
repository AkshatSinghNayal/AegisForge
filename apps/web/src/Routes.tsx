import { lazy } from 'react';
import {
  Navigate,
  Route,
  Routes,
  useLocation,
  useParams,
} from 'react-router-dom';
import { App } from '@/App';
import { Wordmark } from '@/ui';
const Auth = lazy(() => import('@/product/Auth'));
const Workspace = lazy(() => import('@/product/Workspace'));
const UiLab = import.meta.env.DEV ? lazy(() => import('@/dev/UiLab')) : null;
const MotionLab = import.meta.env.DEV
  ? lazy(() => import('@/dev/MotionLab'))
  : null;
const MarketingLayout = lazy(() => import('@/marketing/Shared'));
const Home = lazy(() => import('@/marketing/Home'));
const Pages = lazy(() => import('@/marketing/Pages'));
const Docs = lazy(() => import('@/marketing/Docs'));
const Legal = lazy(() => import('@/marketing/Legal'));
function AdminAlias() {
  const { section } = useParams();
  const { search } = useLocation();
  const path =
    section === 'users'
      ? 'team'
      : section === 'policies'
        ? 'policies'
        : 'admin';
  return <Navigate replace to={`/app/${path}${search}`} />;
}
export function RootRoutes() {
  return (
    <Routes>
      {[
        'sign-in',
        'sign-up',
        'forgot-password',
        'reset-password',
        'verify-email',
        'accept-invite',
      ].map((action) => (
        <Route
          key={action}
          path={`/auth/${action}`}
          element={<Auth key={action} />}
        />
      ))}
      <Route path="/admin/:section" element={<AdminAlias />} />
      <Route path="/app/*" element={<Workspace />} />
      <Route path="/status" element={<App />} />
      <Route element={<MarketingLayout />}>
        <Route path="/" element={<Home />} />
        {[
          '/platform',
          '/pricing',
          '/features/web-scanning',
          '/features/api-scanning',
          '/features/ai-analysis',
          '/features/ci-cd',
          '/features/reports',
        ].map((path) => (
          <Route key={path} path={path} element={<Pages />} />
        ))}
        <Route path="/docs" element={<Docs />} />
        <Route path="/docs/:slug" element={<Docs />} />
        {['security', 'privacy', 'terms'].map((slug) => (
          <Route key={slug} path={`/${slug}`} element={<Legal />} />
        ))}
      </Route>
      {UiLab && <Route path="/dev/ui" element={<UiLab />} />}
      {MotionLab && <Route path="/dev/motion" element={<MotionLab />} />}
      <Route
        path="*"
        element={
          <main className="page-state">
            <Wordmark />
            <p className="eyebrow">404 / PAGE NOT FOUND</p>
            <h1>Page not found</h1>
            <p className="muted">
              This link may have changed. Head back home or open your workspace
              to continue.
            </p>
            <a className="button secondary" href="/">
              AegisForge home
            </a>
          </main>
        }
      />
    </Routes>
  );
}
