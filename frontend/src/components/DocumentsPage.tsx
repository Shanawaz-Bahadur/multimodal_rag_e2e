import { AlertCircle, FileText, RefreshCw, Trash2, UploadCloud } from 'lucide-react';
import type { DocumentRecord } from '../types';
import { StatusBadge } from './StatusBadge';

interface DocumentsPageProps {
  documents: DocumentRecord[];
  isLoading: boolean;
  onUploadClick: () => void;
  onRefresh: () => void;
  onDelete: (documentId: string) => void;
  deletingId?: string | null;
}

function formatSize(bytes?: number): string {
  if (bytes === undefined) return '—';
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function DocumentsPage({
  documents,
  isLoading,
  onUploadClick,
  onRefresh,
  onDelete,
  deletingId,
}: DocumentsPageProps) {
  return (
    <section className="documents-page">
      <div className="page-title-row">
        <div>
          <div className="eyebrow">KNOWLEDGE BASE</div>
          <h1>Document library</h1>
          <p className="page-description">Manage the technical documents used by your RAG assistant.</p>
        </div>
        <div className="page-actions">
          <button className="secondary-button" onClick={onRefresh} disabled={isLoading}>
            <RefreshCw size={15} className={isLoading ? 'spin' : ''} /> Refresh
          </button>
          <button className="primary-button" onClick={onUploadClick}>
            <UploadCloud size={16} /> Upload PDF
          </button>
        </div>
      </div>

      <div className="document-summary-grid">
        <div className="summary-card">
          <span className="summary-icon teal"><FileText size={18} /></span>
          <div><strong>{documents.length}</strong><span>Total documents</span></div>
        </div>
        <div className="summary-card">
          <span className="summary-icon green"><RefreshCw size={18} /></span>
          <div><strong>{documents.filter((doc) => doc.status === 'COMPLETED').length}</strong><span>Ready to query</span></div>
        </div>
        <div className="summary-card">
          <span className="summary-icon amber"><AlertCircle size={18} /></span>
          <div><strong>{documents.filter((doc) => doc.status === 'PROCESSING' || doc.status === 'UPLOADED').length}</strong><span>In progress</span></div>
        </div>
      </div>

      <div className="table-card">
        <div className="table-card-heading">
          <div>
            <h2>Uploaded files</h2>
            <p>PDF documents indexed by your knowledge assistant</p>
          </div>
          <span className="file-count">{documents.length} files</span>
        </div>

        {documents.length === 0 ? (
          <div className="empty-documents">
            <div className="empty-icon"><FileText size={25} /></div>
            <h3>No documents yet</h3>
            <p>Upload a technical PDF to start building your knowledge base.</p>
            <button className="primary-button" onClick={onUploadClick}><UploadCloud size={16} /> Upload your first PDF</button>
          </div>
        ) : (
          <div className="document-table-wrap">
            <table className="document-table">
              <thead>
                <tr>
                  <th>DOCUMENT</th>
                  <th>SIZE</th>
                  <th>ADDED</th>
                  <th>STATUS</th>
                  <th aria-label="Actions" />
                </tr>
              </thead>
              <tbody>
                {documents.map((document) => (
                  <tr key={document.document_id}>
                    <td>
                      <div className="document-name-cell">
                        <span className="pdf-icon"><FileText size={17} /></span>
                        <div><strong>{document.filename}</strong><span>{document.document_id}</span></div>
                      </div>
                    </td>
                    <td>{formatSize(document.size_bytes)}</td>
                    <td>{document.created_at ? new Date(document.created_at).toLocaleDateString() : '—'}</td>
                    <td><StatusBadge status={document.status} /></td>
                    <td>
                      <button
                        className="icon-button danger-subtle"
                        aria-label={`Delete ${document.filename}`}
                        title="Delete document"
                        disabled={deletingId === document.document_id}
                        onClick={() => onDelete(document.document_id)}
                      >
                        <Trash2 size={15} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </section>
  );
}
