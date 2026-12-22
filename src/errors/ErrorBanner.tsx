import { useEffect, useState } from 'react';
import { AppError, registerGlobalErrorListeners, subscribeToErrors } from './errorHandler';

const AUTO_DISMISS_MS = 5000;

const wait = (ms: number) => new Promise((resolve) => { setTimeout(resolve, ms); });

const ErrorBanner = () => {
  const [errors, setErrors] = useState<AppError[]>([]);
  const [show, setShow] = useState(false);

  const dismiss = (id: number) => {
    setErrors((current) => current.filter((error) => error.id !== id));
  };

  useEffect(() => {
    const unsubscribe = subscribeToErrors(async (error) => {
      setErrors((current) => [...current, error]);
      setShow(true);
      await wait(AUTO_DISMISS_MS);
      setShow(false);

      await wait(1000);
      dismiss(error.id);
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
          className={`pointer-events-auto flex ${show ? 'animate-slide-in-right' : 'animate-slide-out-left'} items-start gap-3 border-l-4 border-black bg-error px-4 py-3 text-black shadow-[6px_6px_0_0_#000]`}
        >
          <div className="flex-1">
            <p className="text-sm font-semibold uppercase tracking-widest">Errore</p>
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
