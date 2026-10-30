import uuid
from langchain_core.documents import Document
from langchain_classic.retrievers.multi_vector import MultiVectorRetriever
from langchain_chroma import Chroma
from langchain_core.stores import InMemoryStore
from langchain_ollama import OllamaEmbeddings
from src.config import EMBEDDING_MODEL_NAME
import os
import pickle

# Persistent storage paths
CHROMA_DIR = "./chroma_db"
DOCSTORE_PATH = "./original_documents.pkl"

embeddings = OllamaEmbeddings(
    model=EMBEDDING_MODEL_NAME,
)

vectorstore = Chroma(collection_name="multi_modal_rag", 
embedding_function=embeddings, persist_directory=CHROMA_DIR)

store = InMemoryStore()

id_key = "doc_id"

retriever = MultiVectorRetriever(vectorstore=vectorstore, docstore=store, id_key=id_key, search_kwargs={"k": 2},
) # MultiVectorRetriever searches the vector store, reads those IDs, and fetches the original documents

# Load original documents into the docstore if available
if os.path.exists(DOCSTORE_PATH):
    with open(DOCSTORE_PATH, "rb") as f:
        saved_documents = pickle.load(f)

    store.mset(list(saved_documents.items()))
  
    print("Existing vector store and original documents loaded.")
else:
    print("No saved original documents found. Index your documents first.")

# Adding id's to vector store and documents
def set_ids_on_chunks(originals, summaries):
    "Setting the id for each chunks and storing the embedding in to the vector store and original documents"
    if not originals:
        return
    ids = [str(uuid.uuid4()) for _ in originals]
    summary_docs = [
        Document(
            page_content=summary,
            metadata={id_key: doc_id},
        )
        for doc_id, summary in zip(ids, summaries)
    ]
    
    # Storing into the vector store
    vectorstore.add_documents(summary_docs)

    # storing the original document into the pkl file
    store.mset(list(zip(ids, originals)))

    # Persist the original documents and IDs to disk
    saved_documents = dict(
        zip(ids, originals)
    )

    # Merge with existing originals, if any
    if os.path.exists(DOCSTORE_PATH):
        with open(DOCSTORE_PATH, "rb") as f:
            existing_documents = pickle.load(f)

        existing_documents.update(saved_documents)
        saved_documents = existing_documents

    with open(DOCSTORE_PATH, "wb") as f:
        pickle.dump(saved_documents, f)

    print(f"Added {len(originals)} documents.")





