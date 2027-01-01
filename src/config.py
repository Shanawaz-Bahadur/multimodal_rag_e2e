import os 
from dotenv import load_dotenv

load_dotenv()

EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME")

# Knowledge base for the RAG
DATA_FILE_PATH = os.path.join("data", "multimodal_rag_dataset.pdf")

EMBEDDING_MODEL_NAME = EMBEDDING_MODEL_NAME
LLM_NAME = "qwen3:1.7b"
MULTIMODAL_LLM_NAME = "moondream:1.8b"

# Groq Credential
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GUARD_MODEL_NAME = "openai/gpt-oss-safeguard-20b"

# Qdrant Details
QDRANT_API_KEY=os.getenv("QDRANT_API_KEY")
QDRANT_URL=os.getenv("QDRANT_URL")
QDRANT_COLLECTION_NAME=os.getenv("QDRANT_COLLECTION_NAME")

# Summmarize Model name 
TEXT_SUMMARIZER_MODEL_NAME=os.getenv("TEXT_SUMMARIZER_MODEL_NAME")
VISION_MODEL_NAME=os.getenv('VISION_MODEL_NAME')

# Embedding Provider
EMBEDDING_PROVIDER = os.getenv("EMBEDDING_PROVIDER", "google")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_EMBEDDING_MODEL = os.getenv(
    "GEMINI_EMBEDDING_MODEL",
    "gemini-embedding-2"
)

EMBEDDING_DIMENSION = 3072



