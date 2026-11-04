import os 
from dotenv import load_dotenv

load_dotenv()

EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME")

# Knowledge base for the RAG
DATA_FILE_PATH = os.path.join("data", "multimodal_rag_dataset.pdf")

EMBEDDING_MODEL_NAME = EMBEDDING_MODEL_NAME
LLM_NAME = "qwen3:1.7b"
MULTIMODAL_LLM_NAME = "moondream:1.8b"

