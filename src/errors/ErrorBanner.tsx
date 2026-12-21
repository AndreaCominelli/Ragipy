import { useEffect, useState } from 'react';
import { AppError, registerGlobalErrorListeners, subscribeToErrors } from './errorHandler';

const AUTO_DISMISS_MS = 6000;

const ErrorBanner = () => {
  const [errors, setErrors] = useState<AppError[]>([]);

  const dismiss = (id: number) => {
    setErrors((current) => current.filter((error) => error.id !== id));
  };

  useEffect(() => {
    const unsubscribe = subscribeToErrors((error) => {
      setErrors((current) => [...current, error]);
      window.setTimeout(() => dismiss(error.id), AUTO_DISMISS_MS);
    });
    const unregister = registerGlobalErrorListeners();
    return () => {
      unsubscribe();
      unregister();
    };
  }, []);

  return (
    <div
      className="pointer-events-none fixed bottom-6 right-6 z-50 flex w-96 max-w-[calc(100vw-3rem)] flex-col gap-3"
      aria-live="assertive"
    >
      {errors.map((error) => (
        <div
          key={error.id}
          role="alert"
          className="pointer-events-auto flex animate-slide-in-right items-start gap-3 border-l-4 border-light bg-error px-4 py-3 text-light shadow-[6px_6px_0_0_#000]"
        >
          <div className="flex-1">
            <p className="text-xs font-semibold uppercase tracking-widest">Errore</p>
            <p className="mt-1 text-base leading-snug">{error.message}</p>
          </div>
          <button
            type="button"
            onClick={() => dismiss(error.id)}
            className="text-xl leading-none hover:opacity-70"
            aria-label="Chiudi notifica di errore"
          >
            ×
          </button>
        </div>
      ))}
    </div>
  );
};

export default ErrorBanner;
