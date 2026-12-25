import { Component, type ReactNode } from 'react';

interface State {
  error: Error | null;
}

/** Last line of defence: show what broke and offer a reload instead of a blank page. Your files are on disk; nothing is lost. */
export class ErrorBoundary extends Component<{ children: ReactNode }, State> {
  state: State = { error: null };
  static getDerivedStateFromError(error: Error): State {
    return { error };
  }
  componentDidCatch(error: Error, info: { componentStack?: string }) {
    console.error('Inkwell UI error', error, info.componentStack);
  }
  render() {
    if (!this.state.error) return this.props.children;
    return (
      <div className="flex h-full flex-col items-center justify-center gap-3 p-8 text-center">
        <div className="text-lg font-semibold">Something went wrong in the interface</div>
        <p className="max-w-md text-sm text-text-muted">Your project files are safe on disk — this is only a display error. Reloading usually fixes it; if it keeps happening, tell me which page you were on.</p>
        <pre className="max-w-2xl overflow-auto rounded bg-surface-2 p-3 text-left text-xs text-danger">{this.state.error.message}</pre>
        <div className="flex gap-2">
          <button className="btn-secondary" onClick={() => this.setState({ error: null })}>
            Try again
          </button>
          <button className="btn-primary" onClick={() => location.reload()}>
            Reload
          </button>
        </div>
      </div>
    );
  }
}
