import { Bot, FileImage, FileText, Table2, UserRound } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import type { ChatMessage as ChatMessageType, SourceReference } from '../types';

function SourceIcon({ type }: { type: string }) {
  if (type === 'image') return <FileImage size={14} />;
  if (type === 'table') return <Table2 size={14} />;
  return <FileText size={14} />;
}

function SourceCard({ source, index }: { source: SourceReference; index: number }) {
  const label = source.page_number ? `Page ${source.page_number}` : source.content_type;

  return (
    <div className="source-card">
      <div className="source-card-icon"><SourceIcon type={source.content_type} /></div>
      <div className="source-card-body">
        <div className="source-card-title">[{index + 1}] {source.filename}</div>
        <div className="source-card-meta">{source.content_type} · {label}</div>
        {source.snippet && <p>{source.snippet}</p>}
        {source.preview_url && source.content_type === 'image' && (
          <a href={source.preview_url} target="_blank" rel="noreferrer" className="source-preview-link">
            View extracted image
          </a>
        )}
      </div>
    </div>
  );
}

interface ChatMessageProps {
  message: ChatMessageType;
}

export function ChatMessage({ message }: ChatMessageProps) {
  const isAssistant = message.role === 'assistant';

  return (
    <article className={`message-row ${isAssistant ? 'assistant-message' : 'user-message'}`}>
      <div className={`message-avatar ${isAssistant ? 'assistant-avatar' : 'user-avatar'}`}>
        {isAssistant ? <Bot size={17} /> : <UserRound size={17} />}
      </div>
      <div className="message-content-wrap">
        <div className="message-heading">
          <strong>{isAssistant ? 'DocuMind Assistant' : 'You'}</strong>
          <time>{new Date(message.createdAt).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</time>
        </div>
        <div className="message-content">
          {isAssistant ? (
            <ReactMarkdown>{message.content}</ReactMarkdown>
          ) : (
            <p>{message.content}</p>
          )}
        </div>

        {isAssistant && Boolean(message.sources?.length) && (
          <div className="sources-section">
            <div className="sources-title">Sources · {message.sources?.length}</div>
            <div className="sources-grid">
              {message.sources?.map((source, index) => (
                <SourceCard key={source.source_id || `${source.filename}-${index}`} source={source} index={index} />
              ))}
            </div>
          </div>
        )}
      </div>
    </article>
  );
}
