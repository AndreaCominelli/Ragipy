import {
  ReactNode, useEffect, useMemo, useState,
} from 'react';

/* ------------------------------------------------------------------ */
/* Rendering Markdown (privato al modulo)                              */
/* Converte il Markdown direttamente in elementi React, senza mai      */
/* iniettare HTML: il contenuto del modello non può eseguire codice.   */
/* ------------------------------------------------------------------ */

// Ordine = priorità: codice inline, link, grassetto, corsivo.
const INLINE_PATTERN = /(`[^`]+`)|\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)|(\*\*|__)(.+?)\4(?![*_])|(\*|_)([^*_\s](?:.*?[^*_\s])?)\6/;

const renderInline = (text: string, keyPrefix: string): ReactNode[] => {
  const nodes: ReactNode[] = [];
  let rest = text;
  let index = 0;

  while (rest) {
    const match = INLINE_PATTERN.exec(rest);
    if (!match) {
      nodes.push(rest);
      break;
    }
    if (match.index > 0) nodes.push(rest.slice(0, match.index));
    const key = `${keyPrefix}-${index}`;
    const [whole, code, linkText, linkUrl, , boldText, , italicText] = match;

    if (code) {
      nodes.push(
        <code key={key} className="bg-black/40 px-1.5 py-0.5 font-mono text-[0.9em] text-primary">
          {code.slice(1, -1)}
        </code>,
      );
    } else if (linkText) {
      nodes.push(
        <a key={key} href={linkUrl} target="_blank" rel="noreferrer" className="text-primary underline underline-offset-4 hover:brightness-125">
          {renderInline(linkText, key)}
        </a>,
      );
    } else if (boldText) {
      nodes.push(<strong key={key} className="font-semibold text-light">{renderInline(boldText, key)}</strong>);
    } else if (italicText) {
      nodes.push(<em key={key}>{renderInline(italicText, key)}</em>);
    }

    rest = rest.slice(match.index + whole.length);
    index += 1;
  }
  return nodes;
};

const HEADING_CLASSES = ['text-2xl', 'text-xl', 'text-lg'];

const renderMarkdown = (markdown: string): ReactNode[] => {
  const lines = markdown.replace(/\r\n/g, '\n').split('\n');
  const blocks: ReactNode[] = [];
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];
    const key = `b${i}`;

    if (/^```/.test(line)) {
      // Blocco di codice (anche non ancora chiuso durante la digitazione)
      const code: string[] = [];
      i += 1;
      while (i < lines.length && !/^```/.test(lines[i])) {
        code.push(lines[i]);
        i += 1;
      }
      i += 1;
      blocks.push(
        <pre key={key} className="scrollbar-thin overflow-x-auto border-l-2 border-primary bg-black/40 p-4 font-mono text-sm text-light/90">
          <code>{code.join('\n')}</code>
        </pre>,
      );
    } else if (/^#{1,6}\s/.test(line)) {
      const level = line.match(/^#+/)?.[0].length ?? 1;
      const size = HEADING_CLASSES[Math.min(level, 3) - 1];
      blocks.push(
        <p key={key} role="heading" aria-level={level} className={`${size} font-semibold text-light`}>
          {renderInline(line.replace(/^#+\s/, ''), key)}
        </p>,
      );
      i += 1;
    } else if (/^\s*[-*+]\s/.test(line) || /^\s*\d+[.)]\s/.test(line)) {
      const ordered = /^\s*\d+[.)]\s/.test(line);
      const itemPattern = ordered ? /^\s*\d+[.)]\s/ : /^\s*[-*+]\s/;
      const items: ReactNode[] = [];
      while (i < lines.length && itemPattern.test(lines[i])) {
        items.push(<li key={`${key}-${i}`}>{renderInline(lines[i].replace(itemPattern, ''), `${key}-${i}`)}</li>);
        i += 1;
      }
      const listClass = `space-y-1 pl-6 marker:text-primary ${ordered ? 'list-decimal' : 'list-[square]'}`;
      blocks.push(ordered
        ? <ol key={key} className={listClass}>{items}</ol>
        : <ul key={key} className={listClass}>{items}</ul>);
    } else if (/^>\s?/.test(line)) {
      const quote: string[] = [];
      while (i < lines.length && /^>\s?/.test(lines[i])) {
        quote.push(lines[i].replace(/^>\s?/, ''));
        i += 1;
      }
      blocks.push(
        <blockquote key={key} className="border-l-2 border-light/30 pl-4 italic text-light/70">
          {renderInline(quote.join(' '), key)}
        </blockquote>,
      );
    } else if (/^(-{3,}|\*{3,})\s*$/.test(line)) {
      blocks.push(<hr key={key} className="border-light/10" />);
      i += 1;
    } else if (!line.trim()) {
      i += 1;
    } else {
      // Paragrafo: righe consecutive non vuote che non iniziano un altro blocco
      const paragraph: string[] = [];
      while (
        i < lines.length
        && lines[i].trim()
        && !/^(```|#{1,6}\s|\s*[-*+]\s|\s*\d+[.)]\s|>)/.test(lines[i])
      ) {
        paragraph.push(lines[i]);
        i += 1;
      }
      blocks.push(<p key={key}>{renderInline(paragraph.join(' '), key)}</p>);
    }
  }
  return blocks;
};

/* ------------------------------------------------------------------ */
/* Hook                                                                */
/* ------------------------------------------------------------------ */

/**
 * Rivela progressivamente il testo simulando la digitazione e lo restituisce
 * già renderizzato come Markdown. La velocità si adatta alla lunghezza così
 * che anche le risposte lunghe vengano completate in pochi secondi.
 */
const useTypewriter = (text: string, msPerTick = 18) => {
  const [visibleLength, setVisibleLength] = useState(0);

  useEffect(() => {
    setVisibleLength(0);
    if (!text) return undefined;
    const charsPerTick = Math.max(1, Math.ceil(text.length / 400));
    const interval = window.setInterval(() => {
      setVisibleLength((current) => {
        const next = Math.min(text.length, current + charsPerTick);
        if (next >= text.length) window.clearInterval(interval);
        return next;
      });
    }, msPerTick);
    return () => window.clearInterval(interval);
  }, [text, msPerTick]);

  const displayed = text.slice(0, visibleLength);
  const rendered = useMemo(() => renderMarkdown(displayed), [displayed]);

  return {
    displayed,
    rendered,
    isTyping: visibleLength < text.length,
  };
};

export default useTypewriter;
