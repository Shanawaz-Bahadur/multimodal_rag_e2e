import { ArrowUp, Paperclip, Sparkles } from 'lucide-react';
import { useRef, useState, type FormEvent, type KeyboardEvent } from 'react';

interface ChatComposerProps {
  disabled?: boolean;
  onSend: (message: string) => void;
  onUploadClick: () => void;
}

export function ChatComposer({ disabled = false, onSend, onUploadClick }: ChatComposerProps) {
  const [value, setValue] = useState('');
  const inputRef = useRef<HTMLTextAreaElement>(null);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const message = value.trim();
    if (!message || disabled) return;
    onSend(message);
    setValue('');
    if (inputRef.current) inputRef.current.style.height = 'auto';
  }

  function onKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      inputRef.current?.form?.requestSubmit();
    }
  }

  function resizeInput() {
    const element = inputRef.current;
    if (!element) return;
    element.style.height = 'auto';
    element.style.height = `${Math.min(element.scrollHeight, 150)}px`;
  }

  return (
    <div className="composer-shell">
      <form className="composer" onSubmit={submit}>
        <textarea
          ref={inputRef}
          value={value}
          onChange={(event) => {
            setValue(event.target.value);
            resizeInput();
          }}
          onKeyDown={onKeyDown}
          placeholder="Ask anything about your technical documents..."
          rows={1}
          disabled={disabled}
          aria-label="Ask a question about your documents"
        />
        <div className="composer-toolbar">
          <div className="composer-tools">
            <button type="button" className="composer-tool" onClick={onUploadClick} disabled={disabled}>
              <Paperclip size={15} />
              <span>Attach PDF</span>
            </button>
            <span className="composer-hint"><Sparkles size={13} /> Answers grounded in your documents</span>
          </div>
          <button
            className="send-button"
            type="submit"
            disabled={disabled || !value.trim()}
            aria-label="Send message"
          >
            <ArrowUp size={18} />
          </button>
        </div>
      </form>
      <div className="composer-disclaimer">AI-generated responses may contain errors. Verify important information against the cited sources.</div>
    </div>
  );
}
