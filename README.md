# FastAPI Phase 2

Copy `api/`, `tests/`, and `requirements-api.txt` into the root of your
existing repository. Keep your existing `requirements.txt`.

Install in the same Python virtual environment:
    pip install -r requirements.txt
    pip install -r requirements-api.txt

Ensure your existing `.env` has the variables required by `src/config.py`:
GROQ_API_KEY, QDRANT_URL, QDRANT_API_KEY, QDRANT_COLLECTION_NAME,
and EMBEDDING_MODEL_NAME. Never commit `.env`.

Run from repository root:
    uvicorn api.main:app --reload --host 127.0.0.1 --port 8000

Open http://127.0.0.1:8000/docs

POST /api/v1/chat JSON:
    {"question": "What is the main topic of the indexed document?"}

The chat endpoint queries documents already indexed in Qdrant. It does NOT
upload or index new PDFs; document ingestion is a later phase.

Run API-only tests:
    pytest -q

The health tests do not call Groq or Qdrant. The readiness endpoint currently
checks the API process only, not external dependency availability.

Repository-specific notes:
- `ask_rag()` is synchronous, so the route is deliberately a normal `def`;
  FastAPI executes synchronous routes in its threadpool.
- The current vector store uses OllamaEmbeddings. In Docker, localhost inside
  a container refers to that container, not your Windows host. We will handle
  embedding connectivity in the Docker phase.
- Review current pipeline logging: it logs retrieved multimodal context and
  user prompts. Remove sensitive content logging before production.
- The API returns generic client errors and keeps tracebacks in server logs.
