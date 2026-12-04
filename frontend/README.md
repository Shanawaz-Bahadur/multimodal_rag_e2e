# DocuMind — React frontend for the Multimodal RAG project

This folder is intended to live at `frontend/` in the root of the existing `multimodal_rag_e2e` repository. It replaces the Streamlit presentation layer with a React + TypeScript single-page application. The RAG implementation remains in Python and will be exposed through FastAPI in the next phase.

## 1. Prerequisites

- Node.js 22.12+ (or Node.js 20.19+).
- npm.
- VS Code or another editor.
- The existing Python RAG repository (the backend does not need to be ready to explore the UI in demo mode).

Vite 8 requires Node.js 20.19+ or 22.12+. Check your installed version:

```powershell
node --version
npm --version
```

## 2. Install and start the frontend

From the root of your existing repository, enter the new frontend directory:

```powershell
cd frontend
npm install
```

Copy the example environment file:

```powershell
Copy-Item .env.example .env.local
```

Keep demo mode enabled initially:

```env
VITE_API_BASE_URL=/api/v1
VITE_DEMO_MODE=true
VITE_MAX_UPLOAD_MB=20
```

Start Vite:

```powershell
npm run dev
```

Open `http://localhost:5173`.

Demo mode provides sample documents and simulated chat/upload responses. It lets you build the frontend before the FastAPI endpoints exist. **Demo mode does not call your RAG pipeline or index real documents.**

## 3. Build and type-check

```powershell
npm run typecheck
npm run build
npm run preview
```

Vite writes the production frontend files to `dist/`.

Commit `package-lock.json` after `npm install`; it pins the exact dependency tree for reproducible local, CI and Docker builds.

## 4. Folder structure

```text
frontend/
├── public/
│   └── favicon.svg
├── src/
│   ├── api/
│   │   └── client.ts             # Typed calls to FastAPI + demo adapter
│   ├── components/
│   │   ├── ChatComposer.tsx      # Prompt input and attachment action
│   │   ├── ChatMessage.tsx       # Markdown answer and source cards
│   │   ├── DocumentsPage.tsx     # Document library
│   │   ├── Sidebar.tsx           # Navigation and knowledge-base summary
│   │   └── StatusBadge.tsx       # Document-processing status
│   ├── pages/                    # Reserved for page-level components as app grows
│   ├── App.tsx                   # Application state and page composition
│   ├── main.tsx                  # React entry point
│   ├── styles.css                # Responsive application styling
│   ├── types.ts                  # Frontend/API contracts
│   └── vite-env.d.ts             # Vite environment typing
├── .env.example
├── .gitignore
├── index.html
├── package.json
├── tsconfig.json
├── tsconfig.app.json
├── tsconfig.node.json
└── vite.config.ts
```

## 5. FastAPI contract expected by this frontend

The frontend uses these endpoints. Implement matching FastAPI routes in the next phase.

| Method | Path | Request | Expected response |
|---|---|---|---|
| `POST` | `/api/v1/chat` | JSON: `{ "question": "..." }` | `{ "answer": "...", "sources": [...] }` |
| `POST` | `/api/v1/documents` | Multipart form field named `file` | `{ "document_id": "...", "filename": "...", "status": "PROCESSING" }` |
| `GET` | `/api/v1/documents` | None | `[...]` or `{ "items": [...] }` |
| `GET` | `/api/v1/documents/{document_id}` | None | One document record |
| `DELETE` | `/api/v1/documents/{document_id}` | None | HTTP `204 No Content` recommended |

A source object can look like:

```json
{
  "source_id": "chunk-123",
  "filename": "technical-guide.pdf",
  "content_type": "text",
  "page_number": 7,
  "snippet": "The extracted source text...",
  "preview_url": null
}
```

A document record can look like:

```json
{
  "document_id": "doc-123",
  "filename": "technical-guide.pdf",
  "status": "COMPLETED",
  "size_bytes": 2450000,
  "created_at": "2026-12-04T08:00:00Z"
}
```

Statuses supported by the UI: `UPLOADED`, `PROCESSING`, `COMPLETED`, `FAILED` (case-insensitive).

## 6. Connect to FastAPI when the backend is ready

Set `.env.local`:

```env
VITE_API_BASE_URL=/api/v1
VITE_DEMO_MODE=false
VITE_MAX_UPLOAD_MB=20
```

Start FastAPI on `http://127.0.0.1:8000`:

```powershell
uvicorn api.main:app --reload --port 8000
```

The included `vite.config.ts` proxies `/api` requests to `http://127.0.0.1:8000` during development. Restart Vite after changing `.env.local`.

## 7. Important implementation notes

- Do not put Groq, Qdrant, AWS or other private credentials in any `VITE_*` variable. Vite embeds these values into browser-visible assets.
- The frontend validates that uploads are PDFs and enforces a configurable client-side size limit. Repeat all file validation on the FastAPI backend; browser validation is not a security boundary.
- The frontend sends uploaded files as `multipart/form-data` with the field name `file`.
- The chat call currently sends only `question`. Conversation IDs, document filters and streaming can be added when the backend contract is defined.
- The document delete button calls the delete endpoint. Implement backend deletion as a coordinated operation across object storage, Qdrant and metadata before enabling it for real data.
- The UI polls the document list every five seconds while a document is `UPLOADED` or `PROCESSING`. For larger deployments, consider Server-Sent Events or WebSockets instead of polling.
- The included Vite proxy is for local development. Production routing will be handled by Nginx in the frontend container or a separate reverse proxy.
- For production, commit the generated lockfile and use `npm ci` in Docker and GitHub Actions.

## 8. Suggested next phase

Create the FastAPI app and implement `/api/v1/health/ready` and `/api/v1/chat` first. Set `VITE_DEMO_MODE=false`, verify that React receives a response from your existing `ask_rag()` function, then implement upload and background ingestion endpoints.
