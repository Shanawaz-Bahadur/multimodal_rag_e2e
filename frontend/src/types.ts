export type Page = 'chat' | 'documents';
export type MessageRole = 'user' | 'assistant';
export type DocumentStatus = 'UPLOADED' | 'PROCESSING' | 'COMPLETED' | 'FAILED';

export interface SourceReference {
  source_id: string;
  filename: string;
  content_type: 'text' | 'table' | 'image' | string;
  page_number?: number | string | null;
  snippet?: string | null;
  preview_url?: string | null;
}

export interface ChatRequest {
  question: string;
  conversation_id?: string;
  document_ids?: string[];
}

export interface ChatResponse {
  answer: string;
  sources: SourceReference[];
  request_id?: string;
}

export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  sources?: SourceReference[];
  createdAt: string;
}

export interface DocumentRecord {
  document_id: string;
  filename: string;
  status: DocumentStatus;
  size_bytes?: number;
  created_at?: string;
  updated_at?: string;
  error_message?: string | null;
}

export interface UploadResponse {
  document_id: string;
  filename?: string;
  status: DocumentStatus;
  message?: string;
}

export interface ApiError {
  detail?: string;
  message?: string;
}
