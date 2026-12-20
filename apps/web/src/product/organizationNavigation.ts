import { createContext, useCallback, useContext } from 'react';
import {
  parsePath,
  useLocation,
  useNavigate,
  type NavigateFunction,
  type NavigateOptions,
  type To,
} from 'react-router-dom';

export const OrganizationContext = createContext('');

export function withOrganization(to: To, organization: string): To {
  if (!organization) return to;
  if (typeof to === 'string' && /^(?:[a-z][a-z\d+.-]*:|\/\/)/i.test(to))
    return to;
  const path = typeof to === 'string' ? parsePath(to) : to;
  if (path.pathname?.startsWith('/') && !/^\/app(?:\/|$)/.test(path.pathname))
    return to;
  const search = new URLSearchParams(path.search);
  if (!search.has('organization')) search.set('organization', organization);
  return { ...path, search: `?${search}` };
}

export function useOrganization() {
  const organization = useContext(OrganizationContext);
  const { search } = useLocation();
  return organization || new URLSearchParams(search).get('organization') || '';
}

export function useWorkspaceNavigate(): NavigateFunction {
  const navigate = useNavigate();
  const organization = useOrganization();
  return useCallback(
    (to: To | number, options?: NavigateOptions) => {
      if (typeof to === 'number') return navigate(to);
      return navigate(withOrganization(to, organization), options);
    },
    [navigate, organization],
  );
}
