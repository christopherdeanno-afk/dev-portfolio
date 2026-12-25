import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

/** Safe Markdown rendering for chat messages and previews. Raw HTML is never rendered. */
export function Markdown({ text, className }: { text: string; className?: string }) {
  return (
    <div className={`md select-text ${className ?? ''}`}>
      <ReactMarkdown remarkPlugins={[remarkGfm]} skipHtml>
        {text}
      </ReactMarkdown>
    </div>
  );
}
