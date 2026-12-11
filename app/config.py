import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
EMBED_MODEL = os.getenv("EMBED_MODEL", "openai/text-embedding-3-small")
CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "documents"
CHUNK_SIZE = 512
CHUNK_OVERLAP = 50
ALLOWED_EXTENSIONS = {".pdf", ".docx"}
MAX_UPLOAD_MB = 20
CHAT_MODEL = os.getenv("CHAT_MODEL", "openai/gpt-4o-mini")
TOP_K = 4
MIN_SCORE = 0.25      # cosine similarity; chunks below this count as "not relevant"
MAX_HISTORY = 5       # last 5 messages per session
CRM_BASE_URL = os.getenv("CRM_BASE_URL", "http://127.0.0.1:8001")
CRM_TIMEOUT = (2, 3)   # (connect seconds, read seconds)