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

logger = get_logger(__name__)

embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL_NAME)

id_key = "doc_id"

# store = InMemoryStore()

PARENT_DOCS_PATH = Path(__file__).resolve().parents[1] / "parent_docs"
store = create_kv_docstore(LocalFileStore(PARENT_DOCS_PATH))

# Initialize only once
vectorstore = None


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
    print(f"Added {len(summary_docs)} {content_type} documents.")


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


# import uuid
# from langchain_core.documents import Document
# from langchain_classic.retrievers.multi_vector import MultiVectorRetriever
# from langchain_chroma import Chroma
# from langchain_core.stores import InMemoryStore
# from langchain_ollama import OllamaEmbeddings
# from src.config import EMBEDDING_MODEL_NAME, QDRANT_COLLECTION_NAME, QDRANT_URL, QDRANT_API_KEY
# import os
# import pickle
# from logger import get_logger
# from langchain_qdrant import QdrantVectorStore

# # Persistent storage paths
# # CHROMA_DIR = "./chroma_db"
# DOCSTORE_PATH = "./original_documents.pkl"

# logger = get_logger(__name__)

# embeddings = OllamaEmbeddings(
#     model=EMBEDDING_MODEL_NAME
# )

# # vectorstore = Chroma(collection_name="multi_modal_rag", embedding_function=embeddings, persist_directory=CHROMA_DIR)

# store = InMemoryStore()

# id_key = "doc_id"

# # build_vector_store
# def build_vector_store(chunks):
#     """Embed every chunk and upload it into a Qdrant Cloud collection."""
#     logger.info(
#         "Embedding %d chunk(s) and uploading to Qdrant collection '%s'...",
#         len(chunks),
#         QDRANT_COLLECTION_NAME,
#     )
#     # embeddings_model = EMBEDDING_MODEL_NAME
#     vector_store = QdrantVectorStore.from_documents(
#         chunks,
#         embedding=embeddings,
#         url=QDRANT_URL,
#         api_key=QDRANT_API_KEY,
#         collection_name=QDRANT_COLLECTION_NAME,
#     )
#     logger.info("Uploaded to Qdrant collection '%s'", QDRANT_COLLECTION_NAME)
#     return vector_store

# def get_retriever(vector_store):
#     retriever = MultiVectorRetriever(vectorstore=vector_store, docstore=store, id_key=id_key, search_kwargs={"k": 2},
#     ) # MultiVectorRetriever searches the vector store, reads those IDs, and fetches the original documents
#     return retriever

# # Load original documents into the docstore if available
# if os.path.exists(DOCSTORE_PATH):
#     with open(DOCSTORE_PATH, "rb") as f:
#         saved_documents = pickle.load(f)

#     store.mset(list(saved_documents.items()))

#     print("Existing vector store and original documents loaded.")
# else:
#     print("No saved original documents found. Index your documents first.")

# # Adding id's to vector store and documents
# def set_ids_on_chunks(originals, summaries):
#     "Setting the id for each chunks and storing the embedding in to the vector store and original documents"
#     if not originals:
#         return
#     ids = [str(uuid.uuid4()) for _ in originals]
#     summary_docs = [
#         Document(
#             page_content=summary,
#             metadata={id_key: doc_id},
#         )
#         for doc_id, summary in zip(ids, summaries)
#     ]

#     # Storing into the vector store
#     vector_store.add_documents(summary_docs)

#     # storing the original document into the pkl file
#     store.mset(list(zip(ids, originals)))

#     # Persist the original documents and IDs to disk
#     saved_documents = dict(
#         zip(ids, originals)
#     )

#     # Merge with existing originals, if any
#     if os.path.exists(DOCSTORE_PATH):
#         with open(DOCSTORE_PATH, "rb") as f:
#             existing_documents = pickle.load(f)

#         existing_documents.update(saved_documents)
#         saved_documents = existing_documents

#     with open(DOCSTORE_PATH, "wb") as f:
#         pickle.dump(saved_documents, f)

#     print(f"Added {len(originals)} documents.")
