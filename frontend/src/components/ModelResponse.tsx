import { useMemo } from 'react';
import type { ReactNode } from 'react';
import useTypewriter from '../hooks/useTypewriter';
import type { Message, Source } from './types';

interface ModelResponseProps {
  messages: Message[];
  isLoading: boolean;
}

interface IUserMessage {
  content: string;
}

interface IAssistantMessage {
  isTyping: boolean;
  content: string | undefined;
  rendered: ReactNode[] | undefined;
  sources?: Source[];
}

const convertSrcToStr = (src: Source) => `${src.file} - page ${src.page}`;

const mergeSources = (sources: Source[]) => {
  const keys = sources.map((source) => convertSrcToStr(source));
  return Array.from(new Set(keys));
};

const Cursor = () => (
  <span className="ml-0.5 inline-block h-5 w-2.5 translate-y-1 animate-blink bg-primary" aria-hidden="true" />
);

const UserMessage = ({ content }: IUserMessage) => (
  <div className="my-4 flex animate-fade-up justify-end">
    <p className="max-w-[80%] border border-light/10 bg-[#2A2A2A] px-5 py-3 text-lg text-light">
      {content}
    </p>
  </div>
);

const AssistantMessage = ({
  isTyping, rendered, content, sources,
}: IAssistantMessage) => {
  if (content && rendered) return <div />;
  return (
    <div className="my-4 flex animate-fade-up gap-4">
      <div className="flex h-9 w-9 shrink-0 items-center justify-center bg-primary font-pixel text-sm font-bold text-secondary">
        R
      </div>
      <div>
        <ul className="flex gap-2 overflow-x-scroll mb-4">
          {sources && mergeSources(sources).map((source, i) => (
            <li
              // eslint-disable-next-line react/no-array-index-key
              key={i}
              className="items-center rounded-full border border-light/10 bg-[#2A2A2A] px-3 py-1 text-sm font-medium text-light/90"
            >
              {source}
            </li>
          ))}
        </ul>
        <div
          data-testid="model-output"
          className={`min-w-0 flex-1 space-y-4 pt-1 text-lg leading-relaxed text-light/90 ${
            isTyping ? '[&>p:nth-last-child(2)]:inline' : ''
          }`}
        >
          {rendered || content}
          {isTyping && <Cursor />}
        </div>
      </div>
    </div>
  );
};

const ModelResponse = ({ messages, isLoading }: ModelResponseProps) => {
  const assistantOutputs: Message[] = messages.filter((msg) => msg.role === 'assistant');
  const lastAssistantOutput: Message = assistantOutputs[assistantOutputs.length - 1];

  const lastAssistantOutputContent = useMemo(() => (
    lastAssistantOutput ? lastAssistantOutput.content : ''
  ), [lastAssistantOutput]);

  const lastAssistantOutputTimestamp = useMemo(() => (
    lastAssistantOutput ? lastAssistantOutput.timestamp : ''
  ), [lastAssistantOutput]);

  const { rendered, isTyping } = useTypewriter(lastAssistantOutputContent);

  return (
    <section
      className="mx-auto w-full max-w-3xl px-6 pb-48 pt-12"
      aria-live="polite"
      aria-busy={isLoading || isTyping}
    >
      <div className="w-full">
        {
          messages.map((msg: Message) => {
            const isLast = lastAssistantOutputTimestamp === msg.timestamp;
            const assistantMessage = isLast ? (
              <AssistantMessage
                key={msg.timestamp}
                isTyping={isTyping}
                rendered={rendered}
                content={undefined}
                sources={msg.sources}
              />
            ) : (
              <AssistantMessage
                key={msg.timestamp}
                isTyping={false}
                rendered={undefined}
                content={msg.content}
                sources={msg.sources}
              />
            );
            return msg.role === 'user' ? <UserMessage key={msg.timestamp} content={msg.content} /> : assistantMessage;
          })
        }
      </div>
      <div>
        { isLoading && <span className="text-light/40">Sto consultando i documenti</span>}
        { isLoading && <Cursor /> }
      </div>
    </section>
  );
};

export default ModelResponse;
