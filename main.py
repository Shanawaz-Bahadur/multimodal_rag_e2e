from src.pipeline import ask_rag
from logger import get_logger

if __name__ == "__main__":
    # build_vector_store() # Important: Run the indexing calls only for documents that haven't already been indexed. If you run them every time, you'll add duplicate summaries and embeddings.

    ask_rag("Explain me the flow of Multimodal RAG Referene Architecture?")