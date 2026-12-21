import { AxiosError, isAxiosError } from 'axios';

export interface AppError {
  id: number;
  message: string;
}

type Listener = (error: AppError) => void;

const listeners = new Set<Listener>();
const reportedErrors = new WeakSet<object>();
let nextId = 1;

const DEFAULT_MESSAGE = 'Si è verificato un errore inatteso.';

const extractServerDetail = (data: unknown): string | undefined => {
  if (typeof data === 'string' && data.trim()) return data;
  if (data && typeof data === 'object') {
    const { detail, message } = data as { detail?: unknown; message?: unknown };
    if (typeof detail === 'string') return detail;
    // FastAPI restituisce errori di validazione come array di oggetti { msg }
    if (Array.isArray(detail)) {
      return detail
        .map((item) => (item && typeof item === 'object' ? (item as { msg?: string }).msg : item))
        .filter(Boolean)
        .join(', ');
    }
    if (typeof message === 'string') return message;
  }
  return undefined;
};

const axiosErrorToMessage = (error: AxiosError): string => {
  if (error.response) {
    const detail = extractServerDetail(error.response.data);
    return `Errore del server (${error.response.status}): ${detail ?? error.response.statusText ?? DEFAULT_MESSAGE}`;
  }
  if (error.code === AxiosError.ECONNABORTED) return 'La richiesta al server è scaduta.';
  if (error.request) return 'Impossibile contattare il server: verifica che il servizio sia attivo e che abiliti CORS per questa origine.';
  return error.message || DEFAULT_MESSAGE;
};

export const toErrorMessage = (error: unknown): string => {
  if (isAxiosError(error)) return axiosErrorToMessage(error);
  if (error instanceof Error) return error.message || DEFAULT_MESSAGE;
  if (typeof error === 'string' && error.trim()) return error;
  return DEFAULT_MESSAGE;
};

/**
 * Handler centralizzato: ogni errore dell'applicazione (client o server)
 * deve passare da qui per essere mostrato all'utente nel banner.
 */
export const handleError = (error: unknown): void => {
  if (error && typeof error === 'object') {
    // Evita di mostrare due volte lo stesso errore (es. interceptor + unhandledrejection)
    if (reportedErrors.has(error)) return;
    reportedErrors.add(error);
  }
  const appError: AppError = { id: nextId, message: toErrorMessage(error) };
  nextId += 1;
  listeners.forEach((listener) => listener(appError));
};

export const subscribeToErrors = (listener: Listener): (() => void) => {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
};

/** Convoglia verso l'handler anche gli errori non gestiti del browser. */
export const registerGlobalErrorListeners = (): (() => void) => {
  const onError = (event: ErrorEvent) => handleError(event.error ?? event.message);
  const onRejection = (event: PromiseRejectionEvent) => handleError(event.reason);
  window.addEventListener('error', onError);
  window.addEventListener('unhandledrejection', onRejection);
  return () => {
    window.removeEventListener('error', onError);
    window.removeEventListener('unhandledrejection', onRejection);
  };
};
