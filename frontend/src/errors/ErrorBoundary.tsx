import { Component, ErrorInfo, ReactNode } from 'react';
import { handleError } from './errorHandler';

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
}

/** Intercetta gli errori di rendering e li inoltra all'handler centralizzato. */
class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo): void {
    handleError(error);
    // eslint-disable-next-line no-console
    console.error(error, info.componentStack);
  }

  render(): ReactNode {
    const { hasError } = this.state;
    const { children } = this.props;
    if (hasError) {
      return (
        <div className="flex h-full items-center justify-center p-8 text-center text-light">
          Qualcosa è andato storto. Ricarica la pagina per riprovare.
        </div>
      );
    }
    return children;
  }
}

export default ErrorBoundary;
