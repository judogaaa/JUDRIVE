import { Component, type ReactNode } from 'react'
import { useI18n } from '../i18n/useI18n'

class Boundary extends Component<{ fallback: ReactNode; children: ReactNode }, { failed: boolean }> {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  componentDidCatch(error: unknown) {
    // Keep the details in the console; the user gets a recoverable screen.
    console.error('JUDRIVE render error', error)
  }

  render() {
    return this.state.failed ? this.props.fallback : this.props.children
  }
}

export function AppErrorBoundary({ children }: { children: ReactNode }) {
  const { t } = useI18n()
  return (
    <Boundary
      fallback={
        <main className="app-fatal">
          <p className="eyebrow">JUDRIVE</p>
          <h1>{t('error.unknown')}</h1>
          <p>{t('error.network')}</p>
          <button type="button" className="btn btn--primary" onClick={() => window.location.reload()}>
            {t('history.retry')}
          </button>
        </main>
      }
    >
      {children}
    </Boundary>
  )
}
