import type {
  ChatRequest,
  ChatResponse,
  DocumentRecord,
  DocumentStatus,
  UploadResponse,
} from '../types';

// const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '/api/v1').replace(/\/$/, '');
const API_BASE_URL =import.meta.env.VITE_API_BASE_URL || "/api/v1";
const DEMO_MODE = import.meta.env.VITE_DEMO_MODE === 'true';
const MAX_UPLOAD_MB = Number(import.meta.env.VITE_MAX_UPLOAD_MB || 20);


export async function sendChatMessage(
  question: string
) {
  const response = await fetch(
    `${API_BASE_URL}/chat`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        question,
      }),
    }
  );

  if (!response.ok) {
    throw new Error(
      `API request failed: ${response.status}`
    );
  }

  return response.json();
}

const demoDocuments: DocumentRecord[] = [
  {
    document_id: 'demo-doc-001',
    filename: 'multimodal-rag-architecture.pdf',
    status: 'COMPLETED',
    size_bytes: 2_450_000,
    created_at: new Date(Date.now() - 86_400_000).toISOString(),
  },
  {
    document_id: 'demo-doc-002',
    filename: 'technical-troubleshooting-guide.pdf',
    status: 'COMPLETED',
    size_bytes: 4_120_000,
    created_at: new Date(Date.now() - 172_800_000).toISOString(),
  },
];

function delay(ms: number): Promise<void> {
  return new Promise((resolve) => window.setTimeout(resolve, ms));
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  const headers = new Headers(init?.headers);
  if (!(init?.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers,
    });
  } catch {
    throw new Error('Unable to reach the API. Check that the FastAPI backend is running.');
  }

  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const payload = (await response.json()) as { detail?: string; message?: string };
      message = payload.detail || payload.message || message;
    } catch {
      // Use the HTTP status message when the response is not JSON.
    }
    throw new Error(message);
  }

  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}


function normalizeDocument(value: unknown): DocumentRecord {
  const item = value as Partial<DocumentRecord> & { id?: string; name?: string; status?: string };
  return {
    document_id: item.document_id || item.id || 'unknown-document',
    filename: item.filename || item.name || 'Untitled document',
    status: normalizeStatus(item.status || 'UPLOADED'),
    size_bytes: item.size_bytes,
    created_at: item.created_at,
    updated_at: item.updated_at,
    error_message: item.error_message,
  };
}

function normalizeDocuments(payload: unknown): DocumentRecord[] {
  if (Array.isArray(payload)) return payload.map(normalizeDocument);
  if (payload && typeof payload === 'object' && 'items' in payload) {
    const items = (payload as { items?: unknown }).items;
    if (Array.isArray(items)) return items.map(normalizeDocument);
  }
  if (payload && typeof payload === 'object' && 'documents' in payload) {
    const documents = (payload as { documents?: unknown }).documents;
    if (Array.isArray(documents)) return documents.map(normalizeDocument);
  }
  return [];
}

export const api = {
  isDemoMode: DEMO_MODE,

  async askQuestion(payload: ChatRequest): Promise<ChatResponse> {
    if (DEMO_MODE) {
      await delay(900);
      return {
        answer:
          `Based on the indexed technical documents, **${payload.question}**\n\n` +
          'This is a demonstration response from the React frontend. Once the FastAPI backend is connected, this answer will come from your existing multimodal RAG pipeline (Qdrant retrieval, guardrails and your configured LLM).\n\n' +
          'The response contract already supports Markdown, source references and page-level citations.',
        sources: [
          {
            source_id: 'demo-source-001',
            filename: 'multimodal-rag-architecture.pdf',
            content_type: 'text',
            page_number: 4,
            snippet: 'The retrieval pipeline retrieves relevant child chunks and reconstructs the associated parent documents.',
          },
          {
            source_id: 'demo-source-002',
            filename: 'technical-troubleshooting-guide.pdf',
            content_type: 'table',
            page_number: 8,
            snippet: 'Troubleshooting steps and component-level recommendations.',
          },
        ],
      };
    }

    return request<ChatResponse>('/chat', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  async listDocuments(): Promise<DocumentRecord[]> {
    if (DEMO_MODE) {
      await delay(250);
      return [...demoDocuments];
    }
    const payload = await request<unknown>('/documents');
    return normalizeDocuments(payload);
  },

  async uploadDocument(file: File): Promise<UploadResponse> {
    if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) {
      throw new Error('Only PDF documents are supported.');
    }

    if (file.size > MAX_UPLOAD_MB * 1024 * 1024) {
      throw new Error(`The selected file exceeds the ${MAX_UPLOAD_MB} MB upload limit.`);
    }

    if (DEMO_MODE) {
      await delay(800);
      const documentId = `demo-${Date.now()}`;
      const newDocument: DocumentRecord = {
        document_id: documentId,
        filename: file.name,
        status: 'PROCESSING',
        size_bytes: file.size,
        created_at: new Date().toISOString(),
      };
      demoDocuments.unshift(newDocument);
      window.setTimeout(() => {
        const document = demoDocuments.find((item) => item.document_id === documentId);
        if (document) document.status = 'COMPLETED';
      }, 4500);
      return {
        document_id: documentId,
        filename: file.name,
        status: 'PROCESSING',
        message: 'Document accepted for demonstration processing.',
      };
    }

    const formData = new FormData();
    formData.append('file', file);
    return request<UploadResponse>('/documents', {
      method: 'POST',
      body: formData,
    });
  },

  async getDocument(documentId: string): Promise<DocumentRecord> {
    if (DEMO_MODE) {
      await delay(200);
      const document = demoDocuments.find((item) => item.document_id === documentId);
      if (!document) throw new Error('Document not found.');
      return { ...document };
    }
    return request<DocumentRecord>(`/documents/${encodeURIComponent(documentId)}`);
  },

  async deleteDocument(documentId: string): Promise<void> {
    if (DEMO_MODE) {
      await delay(250);
      const index = demoDocuments.findIndex((item) => item.document_id === documentId);
      if (index >= 0) demoDocuments.splice(index, 1);
      return;
    }
    await request<void>(`/documents/${encodeURIComponent(documentId)}`, {
      method: 'DELETE',
    });
  },
};

export function normalizeStatus(status: string): DocumentStatus {
  const normalized = status.toUpperCase();
  if (normalized === 'COMPLETED' || normalized === 'FAILED' || normalized === 'PROCESSING') {
    return normalized;
  }
  return 'UPLOADED';
}
