# Building Qdrant Vector Store

import uuid
from langchain_ollama import OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore
from src.config import (
    EMBEDDING_MODEL_NAME,
    QDRANT_COLLECTION_NAME,
    QDRANT_URL,
    QDRANT_API_KEY,
)
from langchain_core.documents import Document
from langchain_core.stores import InMemoryStore
from langchain_classic.retrievers.multi_vector import MultiVectorRetriever
from logger import get_logger
from pathlib import Path
from langchain_classic.storage import LocalFileStore, create_kv_docstore
import os
from google import genai
from langchain_core.embeddings import Embeddings
from src.config import (
    GEMINI_API_KEY,
    GEMINI_EMBEDDING_MODEL,
)

logger = get_logger(__name__)

# embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL_NAME)


id_key = "doc_id"

# store = InMemoryStore()

PARENT_DOCS_PATH = Path(__file__).resolve().parents[1] / "parent_docs"
store = create_kv_docstore(LocalFileStore(PARENT_DOCS_PATH))

# Initialize only once
vectorstore = None

class GeminiEmbeddings(Embeddings):

    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not configured")

        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model = GEMINI_EMBEDDING_MODEL

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        response = self.client.models.embed_content(
            model=self.model,
            contents=texts,
        )

        return [
            embedding.values
            for embedding in response.embeddings
        ]

    def embed_query(self, text: str) -> list[float]:
        response = self.client.models.embed_content(
            model=self.model,
            contents=text,
        )

        return response.embeddings[0].values

embeddings = GeminiEmbeddings()

def add_to_retriever(original_docs, summaries, content_type, document_id=None):
    logger.info(
        "Adding Summaries into the Qdrant DB and original_docs into InMemoryStore for context_type: %s",
        content_type,
    )
    global vectorstore

    if not original_docs:
        return

    if len(original_docs) != len(summaries):
        raise ValueError("Length mismatch")

    ids = [str(uuid.uuid4()) for _ in original_docs]

    # Create child summary documents
    summary_docs = [
        Document(
            page_content=summaries[i],
            metadata={
                id_key: ids[i],
                "content_type": content_type,
                "document_id": document_id
                or original_docs[i].metadata.get("document_id"),
                "filename": original_docs[i].metadata.get("filename", "Unknown"),
                "page_number": original_docs[i].metadata.get("page_number"),
            },
        )
        for i in range(len(summaries))
    ]

    for original in original_docs:
        original.metadata["document_id"] = document_id or original.metadata.get(
            "document_id"
        )
        original.metadata["content_type"] = content_type

    # Initialize Qdrant only once
    if vectorstore is None:

        vectorstore = QdrantVectorStore.from_documents(
            documents=summary_docs,
            embedding=embeddings,
            url=QDRANT_URL,
            api_key=QDRANT_API_KEY,
            collection_name=QDRANT_COLLECTION_NAME,
        )

    else:

        # Add new summaries to the existing collection
        vectorstore.add_documents(summary_docs)

    # Store parent documents
    store.mset(list(zip(ids, original_docs)))

    logger.info(
        "✅Successfuly Added vectorstore and docstore having no. of docs %d for %s documents",
        len(summary_docs),
        content_type,
    )


def get_retriever():
    logger.info("Initializing MultiVectorRetriever")
    global vectorstore

    if vectorstore is None:
        vectorstore = QdrantVectorStore.from_existing_collection(
            embedding=embeddings,
            url=QDRANT_URL,
            api_key=QDRANT_API_KEY,
            collection_name=QDRANT_COLLECTION_NAME,
        )

    retriever = MultiVectorRetriever(
        vectorstore=vectorstore,
        docstore=store,
        id_key=id_key,
        search_kwargs={"k": 3},
    )
    logger.info("✅ MultiVectorRetriever Initiazed Successfully")
    return retriever
