import { Link, type LinkProps } from 'react-router-dom';
import { useOrganization, withOrganization } from './organizationNavigation';

export function WorkspaceLink({ to, ...props }: LinkProps) {
  const organization = useOrganization();
  return <Link to={withOrganization(to, organization)} {...props} />;
}

export function WorkspaceNotFound() {
  return (
    <section className="panel-error">
      <h1>Page not found</h1>
      <p>
        This workspace link is no longer available. Choose a page from the
        navigation or return to your dashboard.
      </p>
      <WorkspaceLink className="button secondary" to="/app/dashboard">
        Go to dashboard
      </WorkspaceLink>
    </section>
  );
}
