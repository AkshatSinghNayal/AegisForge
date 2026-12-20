import { Component, type ReactNode } from 'react';
import { Button } from '@/ui';

type Props = { children: ReactNode; onReload?: () => void };

export class PanelBoundary extends Component<Props, { failed: boolean }> {
  override state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  override render() {
    if (!this.state.failed) return this.props.children;
    return (
      <section className="panel-error" aria-label="Panel unavailable">
        <h2>Panel unavailable</h2>
        <p role="alert">
          This panel could not be loaded. Reload the page to try again.
        </p>
        <Button
          variant="secondary"
          onClick={this.props.onReload ?? (() => window.location.reload())}
        >
          Reload page
        </Button>
      </section>
    );
  }
}
