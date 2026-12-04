import {
  Bot,
  FileText,
  FolderOpen,
  MessageSquareText,
  Plus,
  Sparkles,
  UploadCloud,
} from 'lucide-react';
import type { DocumentRecord, Page } from '../types';

interface SidebarProps {
  activePage: Page;
  documents: DocumentRecord[];
  onNavigate: (page: Page) => void;
  onNewChat: () => void;
  onUploadClick: () => void;
}

export function Sidebar({
  activePage,
  documents,
  onNavigate,
  onNewChat,
  onUploadClick,
}: SidebarProps) {
  const completedCount = documents.filter((document) => document.status === 'COMPLETED').length;

  return (
    <aside className="sidebar">
      <div className="brand-lockup">
        <div className="brand-mark"><Bot size={22} strokeWidth={2.2} /></div>
        <div>
          <div className="brand-name">DocuMind</div>
          <div className="brand-caption">Technical intelligence</div>
        </div>
      </div>

      <button className="new-chat-button" onClick={onNewChat}>
        <Plus size={17} />
        <span>New conversation</span>
        <kbd>⌘ K</kbd>
      </button>

      <div className="sidebar-section-label">WORKSPACE</div>
      <nav className="side-nav" aria-label="Main navigation">
        <button
          className={`nav-item ${activePage === 'chat' ? 'active' : ''}`}
          onClick={() => onNavigate('chat')}
        >
          <MessageSquareText size={17} />
          <span>AI Assistant</span>
        </button>
        <button
          className={`nav-item ${activePage === 'documents' ? 'active' : ''}`}
          onClick={() => onNavigate('documents')}
        >
          <FolderOpen size={17} />
          <span>Document library</span>
          <span className="nav-count">{documents.length}</span>
        </button>
      </nav>

      <div className="sidebar-divider" />
      <div className="sidebar-section-heading">
        <span className="sidebar-section-label">YOUR KNOWLEDGE BASE</span>
        <button className="icon-button subtle" aria-label="Upload a document" onClick={onUploadClick}>
          <Plus size={15} />
        </button>
      </div>

      <div className="sidebar-documents">
        {documents.slice(0, 4).map((document) => (
          <button
            className="sidebar-document"
            key={document.document_id}
            onClick={() => onNavigate('documents')}
            title={document.filename}
          >
            <FileText size={15} />
            <span>{document.filename}</span>
          </button>
        ))}
        {documents.length === 0 && (
          <div className="sidebar-empty">Your uploaded documents will appear here.</div>
        )}
        {documents.length > 4 && (
          <button className="view-all-link" onClick={() => onNavigate('documents')}>
            View all {documents.length} documents
          </button>
        )}
      </div>

      <div className="sidebar-spacer" />

      <div className="knowledge-card">
        <div className="knowledge-card-icon"><Sparkles size={16} /></div>
        <div className="knowledge-card-title">Knowledge base</div>
        <div className="knowledge-card-copy">
          {completedCount} document{completedCount === 1 ? '' : 's'} ready for retrieval
        </div>
        <div className="knowledge-progress">
          <span style={{ width: `${documents.length ? (completedCount / documents.length) * 100 : 0}%` }} />
        </div>
      </div>

      <button className="sidebar-upload-link" onClick={onUploadClick}>
        <UploadCloud size={16} /> Upload a PDF
      </button>
      <div className="sidebar-footer">
        <div className="avatar">SB</div>
        <div className="user-meta">
          <strong>Workspace</strong>
          <span>Local development</span>
        </div>
        <span className="online-dot" title="Frontend running" />
      </div>
    </aside>
  );
}
