
# Multimodal RAG-Based Technical Document Intelligence Platform

A multimodal Retrieval-Augmented Generation application that enables
users to upload technical PDF documents and ask questions using
text, tables, images and diagrams.

## Current Implementation

### Backend
- FastAPI REST API
- LangChain-based RAG pipeline
- Multimodal PDF extraction using Unstructured
- Text, table and image summarization
- Qdrant vector database
- Ollama embeddings
- Groq LLM integration
- SQLite document registry
- Input and output guardrails
- Document source metadata and citations

### Frontend
- React
- TypeScript
- Vite

## Architecture

React Frontend
      |
      v
FastAPI Backend
      |
      +---- Document Upload API
      |          |
      |          v
      |     PDF Extraction
      |          |
      |          v
      |     Summarization
      |          |
      |          v
      |     Embeddings
      |          |
      |          v
      |        Qdrant
      |
      +---- Chat API
                 |
                 v
           RAG Retrieval
                 |
                 v
            Groq LLM
                 |
                 v
          Answer + Sources

## Current Phase

Phase 3 - Synchronous Document Ingestion

Implemented:
- PDF upload API
- File type and size validation
- Document registration using SQLite
- Document status tracking
- Text, table and image extraction
- Multimodal summarization
- Qdrant indexing
- Chat API
- Document listing and status APIs

Upcoming:
- Phase 4: Asynchronous ingestion using SQS and a worker
- Phase 5: Docker and Docker Compose
- Phase 6: GitHub Actions CI/CD
- Phase 7: AWS deployment using EC2, ECR, IAM and related services

## Environment Variables

Configure the required variables in your .env file:

GROQ_API_KEY
OPENAI_API_KEY
QDRANT_URL
QDRANT_API_KEY
QDRANT_COLLECTION_NAME
EMBEDDING_MODEL_NAME (optional; defaults to text-embedding-3-small)

Never commit .env files or uploaded documents.

## Installation

Create and activate a Python virtual environment.

Install dependencies:

    pip install -r requirements.txt
    pip install -r requirements-api.txt

## Run the Backend

From the repository root:

    uvicorn api.main:app --reload --host 127.0.0.1 --port 8000

Swagger documentation:

    http://127.0.0.1:8000/docs

## API Endpoints

### Health

GET /api/v1/health/live

GET /api/v1/health/ready

### Documents

POST /api/v1/documents/upload

GET /api/v1/documents

GET /api/v1/documents/{document_id}

### Chat

POST /api/v1/chat

Example request:

    {
        "question": "What is the main topic of the uploaded document?"
    }

## Run Tests

    pytest -q

Document API unit tests mock the ingestion pipeline to avoid
calling external LLM, embedding and vector database services.

## Important Notes

- Current document ingestion is synchronous.
- OpenAI embeddings use `text-embedding-3-small` by default. When switching
  from Ollama embeddings, use a new Qdrant collection and reindex documents;
  existing collections may have an incompatible vector size.
- SQLite is intended for the current single-instance learning setup.
- LocalFileStore requires persistent storage.
- Readiness currently checks the API process, not all external dependencies.
- Production deployment will require authentication, authorization,
  stronger file validation, rate limiting and persistent shared storage.
- Sensitive document content must not be written to application logs.
