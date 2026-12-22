import { FormEvent, KeyboardEvent, useState } from 'react';
// eslint-disable-next-line import/no-extraneous-dependencies
import dayjs from 'dayjs';
import { ArrowIcon } from './icons';
import type { Message } from './types';

interface QueryFormProps {
  docked: boolean;
  disabled: boolean;
  onSubmit: (query: Message) => void;
}

const QueryForm = ({ docked, disabled, onSubmit }: QueryFormProps) => {
  const [query, setQuery] = useState('');

  const submit = () => {
    const trimmed = query.trim();
    if (!trimmed || disabled) return;
    onSubmit({
      role: 'user',
      content: trimmed,
      timestamp: dayjs().toISOString(),
    });
    setQuery('');
  };

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    submit();
  };

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    // Invio inoltra la domanda, Shift+Invio va a capo
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      submit();
    }
  };

  // Da centrato nel Main a "agganciato" in basso, rimpicciolito e centrato orizzontalmente.
  const position = docked
    ? 'top-[calc(100%-1.5rem)] -translate-y-full scale-[0.85]'
    : 'top-1/2 -translate-y-1/2 scale-100';

  return (
    <div
      className={`absolute left-1/2 z-10 w-[min(52rem,calc(100%-3rem))] -translate-x-1/2 origin-bottom transition-all duration-700 ease-[cubic-bezier(0.65,0,0.35,1)] ${position}`}
    >
      <div
        className={`overflow-hidden text-center transition-all duration-500 ${
          docked ? 'max-h-0 opacity-0' : 'mb-10 max-h-40 opacity-100'
        }`}
      >
        <h2 className="mt-4 text-4xl font-medium tracking-tight text-light md:text-5xl">
          Cosa vuoi sapere dai tuoi documenti?
        </h2>
      </div>

      <form
        onSubmit={handleSubmit}
        className="group flex items-end gap-2 border border-light/10 bg-[#2A2A2A] shadow-[0_20px_60px_-15px_rgba(0,0,0,0.8)] transition-colors focus-within:border-primary/70"
      >
        <textarea
          id="query"
          aria-label="Domanda"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Chiedi a RagiPy"
          rows={docked ? 1 : 2}
          className={`${docked ? 'overflow-y-hidden' : 'overflow-auto'} scrollbar-thin ${docked ? 'max-h-12' : 'max-h-48'} flex-1 resize-none bg-transparent ${docked ? 'p-2' : 'p-4'} text-lg text-light placeholder:text-light/40 focus:outline-none`}
        />
        <button
          type="submit"
          disabled={disabled || !query.trim()}
          className="flex h-12 items-center gap-2 bg-primary px-6 font-semibold uppercase tracking-wider text-secondary transition-all hover:brightness-110 active:translate-y-px disabled:cursor-not-allowed disabled:bg-light/10 disabled:text-light/30"
        >
          Chiedi
          <ArrowIcon className="h-4 w-4" />
        </button>
      </form>
      <p
        className={`mt-3 text-center text-xs text-light/30 transition-opacity duration-500 ${
          docked ? 'opacity-0' : 'opacity-100'
        }`}
      >
        Invio per chiedere · Shift + Invio per andare a capo
      </p>
    </div>
  );
};

export default QueryForm;
