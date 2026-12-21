import useTypewriter from '../hooks/useTypewriter';

interface ModelResponseProps {
  question: string;
  answer: string;
  isLoading: boolean;
}

const Cursor = () => (
  <span className="ml-0.5 inline-block h-5 w-2.5 translate-y-1 animate-blink bg-primary" aria-hidden="true" />
);

const ModelResponse = ({ question, answer, isLoading }: ModelResponseProps) => {
  const { rendered, isTyping } = useTypewriter(answer);

  return (
    <section
      className="mx-auto w-full max-w-3xl px-6 pb-48 pt-12"
      aria-live="polite"
      aria-busy={isLoading || isTyping}
    >
      <div className="flex animate-fade-up justify-end">
        <p className="max-w-[80%] border border-light/10 bg-[#2A2A2A] px-5 py-3 text-lg text-light">
          {question}
        </p>
      </div>

      <div className="mt-10 flex animate-fade-up gap-4">
        <div className="flex h-9 w-9 shrink-0 items-center justify-center bg-primary font-pixel text-sm font-bold text-secondary">
          R
        </div>
        <div
          data-testid="model-output"
          className={`min-w-0 flex-1 space-y-4 pt-1 text-lg leading-relaxed text-light/90 ${
            // Durante la digitazione il cursore resta sulla stessa riga dell'ultimo paragrafo
            isTyping ? '[&>p:nth-last-child(2)]:inline' : ''
          }`}
        >
          {isLoading ? <span className="text-light/40">Sto consultando i documenti</span> : rendered}
          {(isLoading || isTyping) && <Cursor />}
        </div>
      </div>
    </section>
  );
};

export default ModelResponse;
