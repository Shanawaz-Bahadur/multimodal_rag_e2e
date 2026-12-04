import {
  AlertTriangle,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  CircleHelp,
  FilePlus2,
  LoaderCircle,
  MessageSquareText,
  UploadCloud,
  X,
} from 'lucide-react';
import { useCallback, useEffect, useMemo, useRef, useState, type ChangeEvent } from 'react';
import { api } from './api/client';
import { ChatComposer } from './components/ChatComposer';
import { ChatMessage } from './components/ChatMessage';
import { DocumentsPage } from './components/DocumentsPage';
import { Sidebar } from './components/Sidebar';
import type { ChatMessage as ChatMessageType, DocumentRecord, Page } from './types';
import './styles.css';

const welcomeMessage: ChatMessageType = {
  id: 'welcome-message',
  role: 'assistant',
  content:
    "Hello! I'm your technical document assistant. I can help you understand architecture diagrams, troubleshoot technical issues, and find information across your uploaded PDFs.\n\n**To get started:** upload a PDF to your knowledge base, then ask a question about its contents.",
  createdAt: new Date().toISOString(),
};

function createId(): string {
  return typeof crypto !== 'undefined' && 'randomUUID' in crypto
    ? crypto.randomUUID()
    : `${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

function App() {
  const [activePage, setActivePage] = useState<Page>('chat');
  const [messages, setMessages] = useState<ChatMessageType[]>([welcomeMessage]);
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [isLoadingDocuments, setIsLoadingDocuments] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const chatEndRef = useRef<HTMLDivElement>(null);

  const completedDocuments = useMemo(
    () => documents.filter((document) => document.status === 'COMPLETED'),
    [documents],
  );

  const loadDocuments = useCallback(async (showLoader = true) => {
    if (showLoader) setIsLoadingDocuments(true);
    try {
      const result = await api.listDocuments();
      setDocuments(result);
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : 'Unable to load documents.');
    } finally {
      if (showLoader) setIsLoadingDocuments(false);
    }
  }, []);

  useEffect(() => {
    void loadDocuments();
  }, [loadDocuments]);

  useEffect(() => {
    const hasPendingDocuments = documents.some(
      (document) => document.status === 'PROCESSING' || document.status === 'UPLOADED',
    );
    if (!hasPendingDocuments) return undefined;

    const intervalId = window.setInterval(() => {
      void loadDocuments(false);
    }, 5000);

    return () => window.clearInterval(intervalId);
  }, [documents, loadDocuments]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }, [messages, isSending]);

  const handleNewChat = () => {
    setMessages([{ ...welcomeMessage, id: createId(), createdAt: new Date().toISOString() }]);
    setError(null);
    setNotice(null);
    setActivePage('chat');
  };

  const handleSend = async (question: string) => {
    const userMessage: ChatMessageType = {
      id: createId(),
      role: 'user',
      content: question,
      createdAt: new Date().toISOString(),
    };

    setMessages((previous) => [...previous, userMessage]);
    setIsSending(true);
    setError(null);

    try {
      const result = await api.askQuestion({
        question,
      });

      const assistantMessage: ChatMessageType = {
        id: createId(),
        role: 'assistant',
        content: result.answer,
        sources: result.sources,
        createdAt: new Date().toISOString(),
      };
      setMessages((previous) => [...previous, assistantMessage]);
    } catch (sendError) {
      setError(sendError instanceof Error ? sendError.message : 'Unable to get an answer.');
    } finally {
      setIsSending(false);
    }
  };

  const handleFileSelection = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!file) return;

    setIsUploading(true);
    setError(null);
    setNotice(null);

    try {
      const result = await api.uploadDocument(file);
      setNotice(`${result.filename || file.name} was accepted for processing.`);
      await loadDocuments(false);
      setActivePage('documents');
    } catch (uploadError) {
      setError(uploadError instanceof Error ? uploadError.message : 'Unable to upload the document.');
    } finally {
      setIsUploading(false);
    }
  };

  const handleDeleteDocument = async (documentId: string) => {
    const document = documents.find((item) => item.document_id === documentId);
    if (!document) return;
    const confirmed = window.confirm(
      `Delete ${document.filename}? This action should also remove its S3 assets and Qdrant vectors when the backend deletion workflow is implemented.`,
    );
    if (!confirmed) return;

    setDeletingId(documentId);
    setError(null);
    try {
      await api.deleteDocument(documentId);
      setDocuments((previous) => previous.filter((item) => item.document_id !== documentId));
      setNotice(`${document.filename} was deleted.`);
    } catch (deleteError) {
      setError(deleteError instanceof Error ? deleteError.message : 'Unable to delete the document.');
    } finally {
      setDeletingId(null);
    }
  };

  const openFilePicker = () => fileInputRef.current?.click();

  return (
    <div className="app-shell">
      <Sidebar
        activePage={activePage}
        documents={documents}
        onNavigate={(page) => {
          setActivePage(page);
          setError(null);
        }}
        onNewChat={handleNewChat}
        onUploadClick={openFilePicker}
      />

      <main className="main-panel">
        <header className="topbar">
          <div className="breadcrumb">
            <span>Workspace</span>
            <ArrowRight size={13} />
            <strong>{activePage === 'chat' ? 'AI Assistant' : 'Document library'}</strong>
          </div>
          <div className="topbar-right">
            {api.isDemoMode ? (
              <span className="environment-badge demo-badge"><span /> Demo mode</span>
            ) : (
              <span className="environment-badge api-badge"><span /> API mode</span>
            )}
            <button className="help-button" title="About this workspace" onClick={() => setNotice('DocuMind is a multimodal RAG frontend. Connect the FastAPI backend to use your indexed documents.') }>
              <CircleHelp size={17} />
            </button>
            <div className="topbar-avatar">SB</div>
          </div>
        </header>

        {(error || notice) && (
          <div className={`feedback-banner ${error ? 'feedback-error' : 'feedback-success'}`} role="status">
            {error ? <AlertTriangle size={16} /> : <CheckCircle2 size={16} />}
            <span>{error || notice}</span>
            <button className="feedback-close" aria-label="Dismiss message" onClick={() => { setError(null); setNotice(null); }}>
              <X size={15} />
            </button>
          </div>
        )}

        <input
          ref={fileInputRef}
          type="file"
          accept="application/pdf,.pdf"
          className="visually-hidden"
          onChange={handleFileSelection}
        />

        {activePage === 'chat' ? (
          <section className="chat-page">
            <div className="chat-heading">
              <div>
                <div className="eyebrow"><span className="eyebrow-line" /> MULTIMODAL DOCUMENT INTELLIGENCE</div>
                <h1>Ask your documents<span>.</span></h1>
                <p>Explore technical knowledge across text, tables, diagrams and images.</p>
              </div>
              <button className="secondary-button upload-top-button" onClick={openFilePicker} disabled={isUploading}>
                {isUploading ? <LoaderCircle size={16} className="spin" /> : <UploadCloud size={16} />}
                {isUploading ? 'Uploading...' : 'Upload PDF'}
              </button>
            </div>

            <div className="chat-content-scroll">
              {messages.length === 1 && (
                <div className="suggestion-area">
                  <div className="welcome-icon"><BookOpen size={23} /></div>
                  <h2>Your documents, understood.</h2>
                  <p>Ask questions, investigate technical issues and trace answers back to their source.</p>
                  <div className="suggestion-grid">
                    <button onClick={() => void handleSend('Summarize the key architecture and components in my documents.')}>
                      <span className="suggestion-icon lavender"><MessageSquareText size={16} /></span>
                      <span><strong>Understand architecture</strong><small>Summarize key components and their interactions</small></span>
                    </button>
                    <button onClick={() => void handleSend('Find the troubleshooting steps and explain them in order.')}>
                      <span className="suggestion-icon mint"><BookOpen size={16} /></span>
                      <span><strong>Troubleshoot an issue</strong><small>Find procedures and explain them step by step</small></span>
                    </button>
                    <button onClick={() => void handleSend('Identify important tables, diagrams and their meaning.')}>
                      <span className="suggestion-icon peach"><FilePlus2 size={16} /></span>
                      <span><strong>Explore visual content</strong><small>Understand tables, diagrams and images</small></span>
                    </button>
                  </div>
                  {documents.length === 0 && (
                    <button className="inline-upload-prompt" onClick={openFilePicker}>
                      <UploadCloud size={16} /> Upload your first technical PDF <ArrowRight size={15} />
                    </button>
                  )}
                </div>
              )}

              <div className="messages-list">
                {messages.map((message) => <ChatMessage key={message.id} message={message} />)}
                {isSending && (
                  <div className="message-row assistant-message">
                    <div className="message-avatar assistant-avatar"><LoaderCircle size={17} className="spin" /></div>
                    <div className="message-content-wrap typing-wrap">
                      <div className="message-heading"><strong>DocuMind Assistant</strong><span>Searching your knowledge base</span></div>
                      <div className="typing-indicator"><span /><span /><span /></div>
                    </div>
                  </div>
                )}
                <div ref={chatEndRef} />
              </div>
            </div>

            <div className="chat-bottom">
              <div className="active-documents-line">
                <span className="active-documents-dot" />
                {completedDocuments.length} indexed document{completedDocuments.length === 1 ? '' : 's'} available
              </div>
              <ChatComposer disabled={isSending || isUploading} onSend={(question) => void handleSend(question)} onUploadClick={openFilePicker} />
            </div>
          </section>
        ) : (
          <DocumentsPage
            documents={documents}
            isLoading={isLoadingDocuments}
            onUploadClick={openFilePicker}
            onRefresh={() => void loadDocuments()}
            onDelete={(id) => void handleDeleteDocument(id)}
            deletingId={deletingId}
          />
        )}

        <div className="mode-note">
          {api.isDemoMode ? 'Demo responses are simulated. Set VITE_DEMO_MODE=false to connect FastAPI.' : 'Connected to your configured API endpoint.'}
        </div>
      </main>

      {isUploading && (
        <div className="upload-toast">
          <LoaderCircle size={17} className="spin" />
          <div><strong>Uploading document</strong><span>Preparing your PDF for ingestion...</span></div>
        </div>
      )}
    </div>
  );
}

export default App;
