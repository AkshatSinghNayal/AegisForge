import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, useLocation } from 'react-router-dom';
import { describe, expect, it } from 'vitest';
import {
  OrganizationContext,
  useWorkspaceNavigate,
  withOrganization,
} from './organizationNavigation';
import { WorkspaceLink } from './WorkspaceLink';

describe('workspace organization navigation', () => {
  it('keeps filters and fragments while carrying organization context', () => {
    expect(
      withOrganization(
        '/app/findings?finding=observation#evidence',
        'selected',
      ),
    ).toEqual({
      pathname: '/app/findings',
      search: '?finding=observation&organization=selected',
      hash: '#evidence',
    });
    expect(withOrganization('?page=2', 'selected')).toEqual({
      search: '?page=2&organization=selected',
    });
    expect(
      withOrganization('/app/projects?organization=explicit', 'selected'),
    ).toEqual({ pathname: '/app/projects', search: '?organization=explicit' });
  });
  it('does not rewrite public, external, or unscoped links', () => {
    for (const path of [
      '/docs',
      '/auth/sign-in',
      'https://example.invalid/app',
      '//example.invalid/app',
      'mailto:help@example.invalid',
    ])
      expect(withOrganization(path, 'selected')).toBe(path);
    expect(withOrganization('/app/projects', '')).toBe('/app/projects');
  });
  it('preserves the selected context through links and imperative navigation', async () => {
    const user = userEvent.setup();
    function Screen() {
      const navigate = useWorkspaceNavigate();
      const location = useLocation();
      return (
        <>
          <WorkspaceLink to="/app/projects/new">Create project</WorkspaceLink>
          <button onClick={() => void navigate('/app/targets')}>Targets</button>
          <output>
            {location.pathname}
            {location.search}
          </output>
        </>
      );
    }
    render(
      <MemoryRouter initialEntries={['/app/projects?organization=old']}>
        <OrganizationContext.Provider value="selected">
          <Screen />
        </OrganizationContext.Provider>
      </MemoryRouter>,
    );
    await user.click(screen.getByRole('link', { name: 'Create project' }));
    expect(screen.getByRole('status')).toHaveTextContent(
      '/app/projects/new?organization=selected',
    );
    await user.click(screen.getByRole('button', { name: 'Targets' }));
    expect(screen.getByRole('status')).toHaveTextContent(
      '/app/targets?organization=selected',
    );
  });
});
