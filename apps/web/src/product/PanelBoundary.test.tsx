import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { PanelBoundary } from './PanelBoundary';

function Broken(): never {
  throw new Error('SECRET_CANARY');
}

describe('workspace panel failures', () => {
  it('keeps navigation visible, withholds error text and provides a real reload action', async () => {
    const log = vi.spyOn(console, 'error').mockImplementation(() => undefined);
    const reload = vi.fn();
    try {
      render(
        <>
          <nav aria-label="Workspace">
            <a href="/app/dashboard">Dashboard</a>
          </nav>
          <PanelBoundary onReload={reload}>
            <Broken />
          </PanelBoundary>
        </>,
      );
      expect(
        screen.getByRole('navigation', { name: 'Workspace' }),
      ).toBeVisible();
      expect(screen.getByRole('alert')).not.toHaveTextContent('SECRET_CANARY');
      await userEvent.click(
        screen.getByRole('button', { name: 'Reload page' }),
      );
      expect(reload).toHaveBeenCalledOnce();
    } finally {
      log.mockRestore();
    }
  });

  it('renders a healthy panel after navigation remounts the boundary', () => {
    const log = vi.spyOn(console, 'error').mockImplementation(() => undefined);
    try {
      const view = render(
        <PanelBoundary key="broken">
          <Broken />
        </PanelBoundary>,
      );
      expect(screen.getByRole('alert')).toBeVisible();
      view.rerender(
        <PanelBoundary key="healthy">
          <h1>Healthy panel</h1>
        </PanelBoundary>,
      );
      expect(
        screen.getByRole('heading', { name: 'Healthy panel' }),
      ).toBeVisible();
      expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    } finally {
      log.mockRestore();
    }
  });
});
