import os 
from dotenv import load_dotenv

load_dotenv()

# Knowledge base for the RAG
DATA_FILE_PATH = os.path.join("data", "multimodal_rag_dataset.pdf")

EMBEDDING_MODEL_NAME = "locusai/all-minilm-l6-v2:latest"
LLM_NAME = "qwen3:1.7b"
MULTIMODAL_LLM_NAME = "moondream:1.8b"

